import os
import json
from typing import List
from pathlib import Path

from langchain.schema import Document

def funcion_para_borrar_despues(json_data):
    '''
    Esta funcion a lo mejor la borro por que ya no manejaré de esta forma los procesos
    pero lo que hace basicamente es crear objetos Documento sobre un apartado deseado y 
    especifico del objeto json de la mga que se esté pasando como atributo. Devuelve una 
    lista de estos documentos para que despues sea vectorizado en la base de datos.
    '''
    documents = []
    for insurance_company in json_data['aseguradoras']:
        document = Document(page_content= str(insurance_company['guidelines']) , metadata={
            'mga': json_data['mga'],
            'file_name': 'amwins.json',
            'aseguradora': insurance_company['nombre'],
            'propiedad': 'guidelines'
        })
        documents.append(document)
        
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
        mga_name = mga_data['mga']
        document = Document(
            page_content=str(mga_data),
            metadata={'mga': str(mga_name).lower()}
        )
        documents.append(document)
    return documents