from pprint import pprint
from difflib import get_close_matches, SequenceMatcher

from flask import Blueprint, jsonify, render_template

from llm.embedding import embedding_function
from llm.functions import vectorize_query, embed_document_fields # guideline_document_to_string
from llm.db import guidelines_db, mgas_db, companies_db, vector_search_db
from llm.pipelines import PipelineVectorSearch


blp = Blueprint('testing', __name__)


@blp.route('/testing/store_embeddings', methods=['PUT', 'GET'])
def testing_store_embeddings():
    # ## CODIGO PARA GUARDAR DOCUMENTOS EN VERSION EMBEDDING VECTOR DENTRO DE LOS MISMOS DOCUMENTOS
    # guidelines = guidelines_db.find({}, {'mga_id': 0, 'company_id': 0})
    # for guideline in guidelines:
    #     guideline_stringified = guideline_document_to_string(guideline)
    #     # guideline_vector = vectorize_query(guideline_stringified)
    #     guideline_vector = embedding_function.embed_documents([f"passage: {guideline_stringified}"])[0]
    #     guidelines_db.update_one({'_id': guideline['_id']}, {'$set':{'embedding': guideline_vector}})
    #     print('Guidelines vectorizados y guardados exitosamente')
    
    guidelines = mgas_db.find({}, {'mga_id': 0, 'company_id': 0})
    for guideline in guidelines:
        embedded_fields = embed_document_fields(guideline)
        mgas_db.update_one({'_id': guideline['_id']}, {"$set": embedded_fields})
        print(embedded_fields)
    return jsonify({'status': 200})

@blp.route('/testing/vector_search', methods=['GET'])
def testing_vector_search():
    testing_data = {
        'state': 'Arizona',
        'businessExperience': '1',
        'operationRadius': '300',
        'commodities': ['dry van'],
        'drivers': [{'cdl_state': 'TX', 'date_of_birth': '1980-08-29', 'years_of_experience': 5}],
        'coverages': [{'name': 'Cargo', 'limit': 1000000}, {'name': 'General Liability', 'limit': 1000000}],
        'vehicles': [{'type': 'Tractor', 'year': 2015, 'value': 35000, 'deductible': 1000, 'gross_weight': 85000}, {'type': 'Box Truck', 'year': 2015, 'value': 35000, 'deductible': 1000, 'gross_weight': 85000}],
        'additional_comments': 'El driver tambien es el dueño de la compañia'
    }
    
    pipeline = PipelineVectorSearch(
        state=testing_data['state'],
        businessExperience=testing_data['businessExperience'],
        operationRadius=testing_data['operationRadius'],
        commodities=testing_data['commodities'],
        drivers='test',
        coverages=testing_data['coverages'],
        vehicles=testing_data['vehicles'],
        additional_comments='test'
    )
    
    response_1 = pipeline.query_state()
    print(f'ESTOS LOS IDS DE LAS COMPAÑIAS QUE PUEDEN TRABAJAR ESE ESTADO: {response_1}')
    response_2 = pipeline.query_businessExperience()
    print(f'ESTOS LOS IDS DE LAS COMPAÑIAS QUE PUEDEN TRABAJAR ESA EXPERIENCIA: {response_2}')
    
    # for guideline in response:
    #     # print(f'ESTE ES EL SCORE: {guideline['score']}\nESTA ES LA MGA/COMPANY: {guideline['mga_name']}/{[guideline['company_name']]}\ESTOS SON LOS VEHICLES: {guideline['details']['guidelines']['vehicles']}')
    #     # print(f'ESTE ES EL SCORE: {guideline['score']}\nESTA ES LA MGA/COMPANY: {guideline['mga_name']}/{[guideline['company_name']]}\nESTAS SON LAS COVERTURAS: {guideline['details']['coverages']}')
    #     # print(f'ESTE ES EL SCORE: {guideline['score']}\nESTA ES LA MGA/COMPANY: {guideline['mga_name']}/{[guideline['company_name']]}\nESTAS SON LAS COMMODITIES: {guideline['details']['guidelines']['commodities']}')
    #     # print(f'ESTE ES EL SCORE: {guideline['score']}\nESTA ES LA MGA/COMPANY: {guideline['mga_name']}/{[guideline['company_name']]}\nESTOS SON LOS TERMINOS DE EXPERIENCIA DE NEGOCIO: {guideline['details']['guidelines']['operationRadius']}')
    #     # print(f'ESTE ES EL SCORE: {guideline['score']}\nESTA ES LA MGA/COMPANY: {guideline['mga_name']}/{[guideline['company_name']]}\nESTOS SON LOS TERMINOS DE EXPERIENCIA DE NEGOCIO: {guideline['details']['guidelines']['businessExperience']}')
    #     # print(f'ESTE ES EL SCORE: {guideline['score']}\nESTA ES LA MGA/COMPANY: {guideline['mga_name']}/{[guideline['company_name']]}\nESTOS SON LOS ESTADOS DE ACCESO: {guideline['details']['accessStates']}')
    #     # print(f'ESTE ES EL SCORE: {guideline['score']}\nESTA ES LA MGA/COMPANY: {guideline['mga_name']}/{[guideline['company_name']]}\nESTOS SON LOS COMMODITIES: {guideline['details']['guidelines']['commodities']}')
    #     # print(f'ESTE ES EL SCORE: {guideline['score']}\nESTA ES LA MGA/COMPANY: {guideline['mga_name']}/{[guideline['company_name']]}\nESTOS SON LOS DRIVERS: {guideline['details']['guidelines']['drivers']}')
    return jsonify({'status': 200})


@blp.route('/test/delete_embedding')
def delete_embedding():
    guidelines_db.update_many({}, {"$unset": {"embedding": ""}})
    return jsonify({'status': 200})
