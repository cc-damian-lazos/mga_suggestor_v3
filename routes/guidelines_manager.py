from flask import Blueprint, request, jsonify, render_template

from llm.db import (
    mgas_db,
    companies_db,
    guidelines_db
)
from llm.functions import (
    str_id,
    to_object_id,
    parse_json_field
)
from llm.templates.rates_list import rates

blp = Blueprint('guidelines_manager', __name__)


@blp.route('/guidelines_manager', methods=['GET'])
def guidelines_manager_view():
    return render_template('guidelines_manager.html', rates=rates)

# ------------------ MGAS CRUD ------------------
@blp.route('/guidelines_manager/mgas', methods=['GET'])
def list_mgas():
    mgas = [str_id(mga) for mga in mgas_db.find()]
    return jsonify(mgas)


@blp.route('/guidelines_manager/mgas', methods=['POST'])
def create_mga():
    data = request.get_json(force=True)
    name = (data.get('name') or "").strip()
    if not name:
        return jsonify({'error': 'name requerido'}), 400
    try:
        details = parse_json_field(data.get('details'), default={})
    except ValueError as e:
        return jsonify({'error': str(e)}), 400

    companies = []
    for _id in (data.get('insurers', []) or []):
        company_id = to_object_id(_id)
        if company_id is None:
            continue
        company = companies_db.find_one({'_id': company_id})
        if company:
            companies.append(
                {'company_id': str(company['_id']), 'company_name': company['name']})

    document = {
        'name': name,
        'details': details,
        'insurers': companies
    }

    document_inserted = mgas_db.insert_one(document)
    mga_id = str(document_inserted.inserted_id)
    # Reverse link en companies
    for company in companies:
        companies_db.update_one(
            {'_id': to_object_id(company['company_id'])},
            {'$addToSet': {'mgas': {'mga_id': mga_id, 'mga_name': name}}}
        )
    document['_id'] = mga_id
    return jsonify(document), 201


@blp.route('/guidelines_manager/mgas/<mga_id>', methods=['PUT'])
def update_mga(mga_id):
    mga_id = to_object_id(mga_id)
    if not mga_id:
        return jsonify({'error': 'id inválido'}), 400
    mga = mgas_db.find_one({'_id': mga_id})
    if not mga:
        return jsonify({'error': 'MGA no encontrada'}), 404
    data = request.get_json(force=True)
    new_name = (data.get('name', mga['name']) or "").strip()
    raw_details = data.get('details', mga.get('details', {}))
    if isinstance(raw_details, str):
        try:
            raw_details = parse_json_field(raw_details, default={})
        except ValueError as e:
            return jsonify({'error': str(e)}), 400
    new_company_ids = set(data.get('insurers', [company['company_id'] for company in mga.get('insurers', [])]))
    old_company_ids = set(company['company_id'] for company in mga.get('insurers', []))
    add_ids = new_company_ids - old_company_ids
    remove_ids = old_company_ids - new_company_ids
    
    # Construir nueva lista insurers
    new_insurers = []
    for company_id in new_company_ids:
        company = companies_db.find_one({'_id': to_object_id(company_id)})
        if company:
            new_insurers.append(
                {'company_id': str(company['_id']), 'company_name': company['name']})
    mgas_db.update_one(
        {'_id': mga_id},
        {'$set': {'name': new_name, 'details': raw_details, 'insurers': new_insurers}}
    )
    
    # Reverse updates
    for company_id in add_ids:
        companies_db.update_one(
            {'_id': to_object_id(company_id)},
            {'$addToSet': {'mgas': {'mga_id': mga_id, 'mga_name': new_name}}}
        )
    for company_id in remove_ids:
        companies_db.update_one(
            {'_id': to_object_id(company_id)},
            {'$pull': {'mgas': {'mga_id': mga_id}}}
        )
    # Propagar cambio de nombre
    if new_name != mga['name']:
        try:
            companies_db.update_many(
                {'mgas.mga_id': mga_id},
                {'$set': {'mgas.$[elem].mga_name': new_name}},
                array_filters=[{'elem.mga_id': mga_id}]
            )
        except Exception:
            # Fallback manual si arrayFilters no disponible
            for company in companies_db.find({'mgas.mga_id': mga_id}):
                updated = False
                for rel in company.get('mgas', []):
                    if rel.get('mga_id') == mga_id:
                        rel['mga_name'] = new_name
                        updated = True
                if updated:
                    companies_db.update_one({'_id': company['_id']}, {
                                            '$set': {'mgas': company['mgas']}})
        guidelines_db.update_many(
            {'mga_id': mga_id}, {'$set': {'mga_name': new_name}})
    return jsonify({'status': 'ok'})


@blp.route('/guidelines_manager/mgas/<mga_id>', methods=['DELETE'])
def delete_mga(mga_id):
    mga_id = to_object_id(mga_id)
    if not mga_id:
        return jsonify({'error': 'id inválido'}), 400
    mgas_db.delete_one({'_id': mga_id})
    companies_db.update_many({}, {'$pull': {'mgas': {'mga_id': mga_id}}})
    guidelines_db.delete_many({'mga_id': mga_id})
    return jsonify({'status': 'deleted'})

# ------------------ COMPANIES CRUD ------------------
@blp.route('/guidelines_manager/companies', methods=['GET'])
def list_companies():
    companies = [str_id(company) for company in companies_db.find()]
    return jsonify(companies)


@blp.route('/guidelines_manager/companies', methods=['POST'])
def create_company():
    data = request.get_json(force=True)
    name = (data.get('name') or "").strip()
    rating = (data.get('rating') or "").strip()
    
    if not name:
        return jsonify({'error': 'name requerido'}), 400
    if rating not in rates:
        return jsonify({'error': 'rating inválido'}), 400
    
    mga_ids = data.get('mgas', []) or []
    mgas_to_update = []
    for mga_id in mga_ids:
        mga_document = mgas_db.find_one({'_id': to_object_id(mga_id)})
        if mga_document:
            mgas_to_update.append({'mga_id': str(mga_document['_id']), 'mga_name': mga_document['name']})
    company_document = {'name': name, 'rating': rating, 'mgas': mgas_to_update}
    response = companies_db.insert_one(company_document)
    company_id = str(response.inserted_id)
    
    # Reverse: añadir insurers en cada MGA
    for mga in mgas_to_update:
        mgas_db.update_one(
            {'_id': to_object_id(mga['mga_id'])},
            {'$addToSet': {'insurers': {'company_id': company_id, 'company_name': name}}}
        )
    company_document['_id'] = company_id
    return jsonify(company_document), 201


@blp.route('/guidelines_manager/companies/<company_id>', methods=['PUT', 'PATCH'])
def update_company(company_id):
    company_id = to_object_id(company_id)
    
    if not company_id:
        return jsonify({'error': 'id inválido'}), 400
    
    company_document = companies_db.find_one({'_id': company_id})
    
    if not company_document:
        return jsonify({'error': 'Company no encontrada'}), 404
    
    data = request.get_json(force=True)
    new_name = (data.get('name', company_document['name']) or "").strip()
    new_rating = (data.get('rating', company_document.get('rating', "")) or "").strip()
    
    if new_rating and new_rating not in rates:
        return jsonify({'error': 'rating inválido'}), 400
    
    new_mga_ids = set(data.get('mgas', [company['mga_id'] for company in company_document.get('mgas', [])]))
    old_mga_ids = set(company['mga_id'] for company in company_document.get('mgas', []))
    add_ids = new_mga_ids - old_mga_ids
    remove_ids = old_mga_ids - new_mga_ids
    
    new_mgas_to_add = []
    for _id in new_mga_ids:
        mga_document = mgas_db.find_one({'_id': to_object_id(_id)})
        if mga_document:
            new_mgas_to_add.append(
                {'mga_id': str(mga_document['_id']), 'mga_name': mga_document['name']})
    companies_db.update_one(
        {'_id': company_id},
        {'$set': {'name': new_name, 'rating': new_rating, 'mgas': new_mgas_to_add}}
    )
    
    # Reverse add
    for _id in add_ids:
        mgas_db.update_one(
            {'_id': to_object_id(_id)},
            {'$addToSet': {'insurers': {'company_id': company_id, 'company_name': new_name}}}
        )
        
    # Reverse remove
    for _id in remove_ids:
        mgas_db.update_one(
            {'_id': to_object_id(_id)},
            {'$pull': {'insurers': {'company_id': company_id}}}
        )
        
    # Propagar cambio de nombre
    if new_name != company_document['name']:
        try:
            mgas_db.update_many(
                {'insurers.company_id': company_id},
                {'$set': {'insurers.$[e].company_name': new_name}},
                array_filters=[{'e.company_id': company_id}]
            )
        except Exception:
            for mga in mgas_db.find({'insurers.company_id': company_id}):
                changed = False
                for company in mga.get('insurers', []):
                    if company.get('company_id') == company_id:
                        company['company_name'] = new_name
                        changed = True
                if changed:
                    mgas_db.update_one({'_id': mga['_id']}, {
                                       '$set': {'insurers': mga['insurers']}})
        guidelines_db.update_many({'company_id': company_id}, {
                                  '$set': {'company_name': new_name}})
    return jsonify({'status': 'ok'})


@blp.route('/guidelines_manager/companies/<company_id>', methods=['DELETE'])
def delete_company(company_id):
    company_id = to_object_id(company_id)
    
    if not company_id:
        return jsonify({'error': 'id inválido'}), 400
    
    companies_db.delete_one({'_id': company_id})
    
    mgas_db.update_many({}, {'$pull': {'insurers': {'company_id': company_id}}})
    
    guidelines_db.delete_many({'company_id': company_id})
    
    return jsonify({'status': 'deleted'})


# ------------------ GUIDELINES CRUD ------------------
@blp.route('/guidelines_manager/guidelines', methods=['GET'])
def list_guidelines():
    guidelines = [str_id(guideline) for guideline in guidelines_db.find()]
    return jsonify(guidelines)


@blp.route('/guidelines_manager/guidelines', methods=['POST'])
def create_guideline():
    data = request.get_json(force=True)
    mga_id = data.get('mga_id')
    company_id = data.get('company_id')
    if not (mga_id and company_id):
        return jsonify({'error': 'mga_id y company_id requeridos'}), 400
    
    mga = mgas_db.find_one({'_id': to_object_id(mga_id)})
    company = companies_db.find_one({'_id': to_object_id(company_id)})
    
    if not mga or not company:
        return jsonify({'error': 'MGA o Company inválidos'}), 400
    
    raw_details = data.get('details')
    
    if isinstance(raw_details, str):
        try:
            raw_details = parse_json_field(raw_details, default={})
        except ValueError as e:
            return jsonify({'error': str(e)}), 400
        
    document = {
        'mga_id': mga_id,
        'mga_name': mga['name'],
        'company_id': company_id,
        'company_name': company['name'],
        'details': raw_details
    }
    response = guidelines_db.insert_one(document)
    document['_id'] = str(response.inserted_id)
    return jsonify(document), 201


@blp.route('/guidelines_manager/guidelines/<guideline_id>', methods=['PUT', 'PATCH'])
def update_guideline(guideline_id):
    guidelines_id = to_object_id(guideline_id)
    
    if not guidelines_id:
        return jsonify({'error': 'id inválido'}), 400
    
    guidelines = guidelines_db.find_one({'_id': guidelines_id})
    
    if not guidelines:
        return jsonify({'error': 'Guideline no encontrada'}), 404
    
    data = request.get_json(force=True)
    
    updates = {}
    if 'mga_id' in data and data['mga_id'] != guidelines['mga_id']:
        mga = mgas_db.find_one({'_id': to_object_id(data['mga_id'])})
        
        if not mga:
            return jsonify({'error': 'mga_id inválido'}), 400
        
        updates['mga_id'] = data['mga_id']
        updates['mga_name'] = mga['name']
        
    if 'company_id' in data and data['company_id'] != guidelines['company_id']:
        company = companies_db.find_one({'_id': to_object_id(data['company_id'])})
        
        if not company:
            return jsonify({'error': 'company_id inválido'}), 400
        
        updates['company_id'] = data['company_id']
        updates['company_name'] = company['name']
        
    if 'details' in data:
        det = data['details']
        if isinstance(det, str):
            try:
                det = parse_json_field(det, default={})
            except ValueError as e:
                return jsonify({'error': str(e)}), 400
            
        updates['details'] = det
        
    if updates:
        guidelines_db.update_one({'_id': guidelines_id}, {'$set': updates})
        
    return jsonify({'status': 'ok'})


@blp.route('/guidelines_manager/guidelines/<guideline_id>', methods=['DELETE'])
def delete_guideline(guideline_id):
    guideline_id = to_object_id(guideline_id)
    if not guideline_id:
        return jsonify({'error': 'id inválido'}), 400
    guidelines_db.delete_one({'_id': guideline_id})
    return jsonify({'status': 200})
