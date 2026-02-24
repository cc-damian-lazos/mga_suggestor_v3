import os
import json
from typing import List
from pathlib import Path
from bson import ObjectId
from difflib import get_close_matches

from flask import jsonify
from pymongo.operations import SearchIndexModel

from langchain.schema import Document
from llm.embedding import embedding_function




def get_mga_data_from_files():
    """
    Load and return all MGA guideline data from JSON files in the 'llm/guidelines' directory.

    This function scans the 'llm/guidelines' folder for any files matching '*.json',
    reads each file, parses its JSON content, and aggregates the resulting dictionaries
    into a list.

    Returns:
        List[dict]: A list of dictionaries, each representing the parsed JSON content
                    of one MGA guideline file.

    Raises:
        FileNotFoundError: If the 'llm/guidelines' directory does not exist.
        json.JSONDecodeError: If any of the files contains invalid JSON.
    """
    json_data_rute = 'llm/guidelines'
    mga_data = []
    paths = Path(json_data_rute)
    for json_file in paths.glob('*.json'):
        file_name = json_file.name
        with open(os.path.join(json_data_rute, file_name), 'r', encoding='utf-8') as f:
            data = json.load(f)
        mga_data.append(data)
    return mga_data
    
def create_documents_from_mga_data(mgas_data: List[dict]) -> List[Document]:
    """
    Transform a list of MGA data dicts into LangChain Document objects.

    Each dictionary in `mgas_data` is serialized to a string and wrapped in a
    `langchain.schema.Document`, with the MGA name added to the metadata. This
    is useful for downstream tasks such as vectorization or semantic search.

    Parameters:
        mgas_data (List[dict]):
            A list of dictionaries, each representing the parsed JSON content
            of one MGA guideline file. Each dict must include a `'mga'` key
            for the MGA name.

    Returns:
        List[Document]:
            A list of `langchain.schema.Document` instances, where each document’s
            `page_content` is the stringified MGA dict and its metadata contains
            the `'mga'` name.
    """
    documents = []
    for mga_data in mgas_data:
        mga_name = mga_data['mga']['name']
        document = Document(
            page_content=str(mga_data),
            metadata={'mga': str(mga_name).lower()}
        )
        documents.append(document)
    return documents

def find_mga_name_on_message(user_message, mga_names_list, cutoff=0.6):
    mga_names = [mga_name.lower() for mga_name in mga_names_list]
    match = get_close_matches(user_message.lower(), mga_names, n=1, cutoff=cutoff)
    print(f'MATCHES ENCONTRADOS: {match}')
    return match[0] if match else ''

def to_object_id(val):
    if isinstance(val, ObjectId):
        return val
    try:
        return ObjectId(val)
    except Exception:
        return None

def parse_json_field(raw, default=None):
    if isinstance(raw, dict):
        return raw
    if raw is None or raw == "":
        return default if default is not None else {}
    try:
        return json.loads(raw)
    except Exception:
        raise ValueError("JSON inválido")

def str_id(doc):
    doc['_id'] = str(doc['_id'])
    return doc

# def stringify_section(guideline_data, guideline_label):
#     guidelines_parts = []
#     if isinstance(guideline_data, list):
#         for item in guideline_data:
#             if isinstance(item, dict):
#                 guidelines_parts.append(item.get('name', 'Unknown'))
#             elif isinstance(item, str):
#                 guidelines_parts.append(item)
#             else:
#                 guidelines_parts.append('Unknown')
#     elif isinstance(guideline_data, str):
#         guidelines_parts.append(guideline_data)
#     else:
#         guidelines_parts.append('No data available')
#     return f'{guideline_label}: {', '.join(guidelines_parts)}'

# def guideline_document_to_string(document):
#     document_parts = []

#     document_parts.append(f'MGA name: {document.get('mga_name', '')}')
#     document_parts.append(f'Company name: {document.get('company_name', '')}')

#     details = document.get('details', {})
#     access_states = details.get('accessStates', [])
#     coverages = details.get('coverages', [])
#     guidelines = details.get('guidelines', {})

#     document_parts.append(stringify_section(access_states, 'States of access'))
#     document_parts.append(stringify_section(coverages, 'Coverages available'))

#     if guidelines and isinstance(guidelines, dict):
#         document_parts.append(stringify_section(guidelines.get('businessExperience'), 'Business experience guidelines'))
#         document_parts.append(stringify_section(guidelines.get('commodities'), 'Commodities guidelines'))
#         document_parts.append(stringify_section(guidelines.get('operationRadius'), 'Operation Radius guidelines'))
#         document_parts.append(stringify_section(guidelines.get('vehicles'), 'Vehicles guidelines'))
#         document_parts.append(stringify_section(guidelines.get('drivers'), 'Drivers guidelines'))
#         document_parts.append(stringify_section(guidelines.get('operationTypes'), 'Operation types guidelines'))
#         document_parts.append(stringify_section(guidelines.get('bor'), 'BOR guidelines'))
#         document_parts.append(stringify_section(guidelines.get('additionalAuthorities'), 'Additional authorities guidelines'))
#         document_parts.append(stringify_section(guidelines.get('others'), 'Others guidelines'))
#     else:
#         document_parts.append('Error: No guidelines available')

#     return '\n'.join(document_parts)

def process_mongo_atlas_vector_index(collection, index_name, model_dimensions=1024):
    current_index = collection.list_search_indexes()
        
    if index_name in [index_name['name'] for index_name in current_index]:
        print(f'{index_name} index already exist')
        pass
    else:
        if index_name == 'guidelines_index':
            definition = {
                "fields": [
                    {
                        "type": "vector",
                        "path": "embedding_mga_name",
                        "numDimensions": model_dimensions,
                        "similarity": "cosine"
                    },
                    {
                        "type": "vector",
                        "path": "embedding_company_name",
                        "numDimensions": model_dimensions,
                        "similarity": "cosine"
                    },
                    {
                        "type": "vector",
                        "path": "embedding_accessStates",
                        "numDimensions": model_dimensions,
                        "similarity": "cosine"
                    },
                    {
                        "type": "vector",
                        "path": "embedding_coverages",
                        "numDimensions": model_dimensions,
                        "similarity": "cosine"
                    },
                    {
                        "type": "vector",
                        "path": "embedding_businessExperience",
                        "numDimensions": model_dimensions,
                        "similarity": "cosine"
                    },
                    {
                        "type": "vector",
                        "path": "embedding_commodities",
                        "numDimensions": model_dimensions,
                        "similarity": "cosine"
                    },
                    {
                        "type": "vector",
                        "path": "embedding_operationRadius",
                        "numDimensions": model_dimensions,
                        "similarity": "cosine"
                    },
                    {
                        "type": "vector",
                        "path": "embedding_vehicles",
                        "numDimensions": model_dimensions,
                        "similarity": "cosine"
                    },
                    {
                        "type": "vector",
                        "path": "embedding_drivers",
                        "numDimensions": model_dimensions,
                        "similarity": "cosine"
                    },
                    {
                        "type": "vector",
                        "path": "embedding_operationTypes",
                        "numDimensions": model_dimensions,
                        "similarity": "cosine"
                    },
                    {
                        "type": "vector",
                        "path": "embedding_bor",
                        "numDimensions": model_dimensions,
                        "similarity": "cosine"
                    },
                    {
                        "type": "vector",
                        "path": "embedding_additionalAuthorities",
                        "numDimensions": model_dimensions,
                        "similarity": "cosine"
                    },
                    {
                        "type": "vector",
                        "path": "embedding_others",
                        "numDimensions": model_dimensions,
                        "similarity": "cosine"
                    },
                ]
            }
        elif index_name == 'mga_index':
            definition = {
                "fields": [
                    {
                        "type": "vector",
                        "path": "embedding_accessStates",
                        "numDimensions": model_dimensions,
                        "similarity": "cosine"
                    },
                    {
                        "type": "vector",
                        "path": "embedding_additionalCoverages",
                        "numDimensions": model_dimensions,
                        "similarity": "cosine"
                    },
                    {
                        "type": "vector",
                        "path": "embedding_generals",
                        "numDimensions": model_dimensions,
                        "similarity": "cosine"
                    },
                    {
                        "type": "vector",
                        "path": "embedding_quotingOptions",
                        "numDimensions": model_dimensions,
                        "similarity": "cosine"
                    },
                    {
                        "type": "vector",
                        "path": "embedding_quotingRequirements",
                        "numDimensions": model_dimensions,
                        "similarity": "cosine"
                    },
                ]
            }
        
        vector_search_index = SearchIndexModel(
            definition=definition,
            name=index_name,
            type="vectorSearch"
        )
        
        collection.create_search_index(model=vector_search_index)
        print(f'{index_name} index has been Successfuly created')

def embed_document_fields(document):
    embedded_fields = {}

    mga_name = document.get('mga_name', '')
    company_name = document.get('company_name', '')

    if mga_name:
        embedded_fields['embedding_mga_name'] = embedding_function.embed_query(f'passage: {mga_name}')
    if company_name:
        embedded_fields['embedding_company_name'] = embedding_function.embed_query(f'passage: {company_name}')

    details = document.get('details', {})
    
    for key, value in details.items():

        if isinstance(value, list):
            parts = []
            for element in value:
                if isinstance(element, dict):
                    parts.append(element.get('name', str(element)))
                elif isinstance(element, str):
                    parts.append(element)
                else:
                    parts.append(str(element))

            if parts:
                text = " ".join(parts)
                embedded_fields[f'embedding_{key}'] = embedding_function.embed_query(f'passage: {text}')
                    
                    
        elif isinstance(value, dict): 
            for guideline_key, guideline_value in value.items():
                if guideline_value == []:
                    guideline_vector = embedding_function.embed_query(f'passage: No hay guidelines especificados para este campo')
                    embedded_fields[f'embedding_{guideline_key}'] = guideline_vector
                elif guideline_value:
                    guidelines_stringified = ' '.join(guideline_value) 
                    guideline_vector = embedding_function.embed_query(f'passage: {guidelines_stringified}')
                    embedded_fields[f'embedding_{guideline_key}'] = guideline_vector

    return embedded_fields               
                            
def vectorize_query(query):
    vector = embedding_function.embed_query(query)
    return vector