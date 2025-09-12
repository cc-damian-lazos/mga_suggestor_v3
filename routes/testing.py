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
    
    guidelines = guidelines_db.find({}, {'mga_id': 0, 'company_id': 0})
    for guideline in guidelines:
        embedded_fields = embed_document_fields(guideline)
        guidelines_db.update_one({'_id': guideline['_id']}, {"$set": embedded_fields})
        print(embedded_fields)
    return jsonify({'status': 200})

@blp.route('/testing/vector_search', methods=['GET'])
def testing_vector_search():
    testing_data = {
        'state': 'TX',
        'years_of_experience': '1',
        'miles': '500',
        'commodities': ['General Freight'],
        'drivers': [{'cdl_state': 'TX', 'date_of_birth': '1980-08-29', 'years_of_experience': 5}],
        'coverages': [{'name': 'Auto Liability', 'limit': 1000000}],
        'vehicles': [{'type': 'Tractor', 'year': 2015, 'value': 35000, 'deductible': 1000, 'gross_weight': 85000}],
        'additional_comments': 'El driver tambien es el dueño de la compañia'
    }
    
    query_vector = embedding_function.embed_query(f'passage: {testing_data['state']}')

    pipeline = PipelineVectorSearch(
        query_vector=query_vector,
        path="embedding_accessStates",
        state=testing_data['state'],
        years_of_experience='test',
        miles='test',
        commodities='test',
        drivers='test',
        coverages='test',
        vehicles='test',
        additional_comments='test'
        
    )
    
    response = pipeline.query_state()


    # query_vector = embedding_function.embed_query(f'passage: {template}')
#     pipeline = [
#     {
#         "$vectorSearch": {
#             "queryVector": query_vector,
#             "path": "embedding_accessStates",
#             "numCandidates": 5000,
#             "limit": 20,
#             "index": "guidelines_index"
#         }
#     },
#     {
#         "$addFields": {
#             "score": { "$meta": "vectorSearchScore" }
#         }
#     },
#     {
#         "$match": {
#             "$or": [
#                 { "details.accessStates": { "$elemMatch": { "name": { "$regex": "Illinois|Todos", "$options": "i" } } } },
#                 { "details.accessStates": { "$regex": "Illinois|Todos", "$options": "i" } }
#             ]
#         }
#     }
# ]
    

    
    for guideline in response:
        print(f'ESTA ES LA MGA/COMPANY: {guideline['mga_name']}/{[guideline['company_name']]}\nESTOS SON LOS ESTADOS DE ACCESO: {guideline['details']['accessStates']}')
        # print(f'ESTE ES EL SCORE: {guideline['score']}\nESTA ES LA MGA/COMPANY: {guideline['mga_name']}/{[guideline['company_name']]}\nESTOS SON LOS COMMODITIES: {guideline['details']['guidelines']['commodities']}')
        # print(f'ESTE ES EL SCORE: {guideline['score']}\nESTA ES LA MGA/COMPANY: {guideline['mga_name']}/{[guideline['company_name']]}\nESTOS SON LOS DRIVERS: {guideline['details']['guidelines']['drivers']}')
    return jsonify({'status': 200})


@blp.route('/test/delete_embedding')
def delete_embedding():
    guidelines_db.update_many({}, {"$unset": {"embedding": ""}})
    return jsonify({'status': 200})
