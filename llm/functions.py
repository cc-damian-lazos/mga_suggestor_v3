import os
import json
from typing import List
from pathlib import Path
from difflib import get_close_matches

from langchain.chains import LLMChain
from langgraph.graph.message import add_messages
from langchain.schema import Document, HumanMessage, AIMessage

from llm.model import model
from llm.db import chroma_db
from llm.templates.mga_names_list import mga_names_list
from llm.prompts import mga_question_prompt, mga_name_extraction_prompt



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

def find_mga_name_on_message(user_message, mga_names_list, cutoff=0.6):
    mga_names = [mga_name.lower() for mga_name in mga_names_list]
    match = get_close_matches(user_message.lower(), mga_names, n=1, cutoff=cutoff)
    print(f'MATCHES ENCONTRADOS: {match}')
    return match[0] if match else ''


def node_extract_mga_name(state):
    user_message = state['question']
    
    mga_name = find_mga_name_on_message(
        user_message=user_message, 
        mga_names_list=mga_names_list, 
        cutoff=0.4
        )
    
    if mga_name:
        state['mga'] = mga_name
        print(f'ESTE ES EL MGA NAME (ENCONTRADO SIN MODELO): {state['mga']}')
        return state
    else:
        mga_name_chain = mga_name_extraction_prompt | model #().with_config({'verbose': True})
        mga_name = mga_name_chain.invoke({'context': mga_names_list, 'question': user_message})
        state['mga'] = mga_name
        print(f'ESTE ES EL MGA NAME (ENCONTRADO CON MODELO): {state['mga']}')
        return state

def node_retrieve_context(state):
    mga_name = state['mga']
    relevant_vectors = chroma_db._collection.get(where={"mga": mga_name})
    texts = relevant_vectors['documents']
    context = '\n\n'.join(texts)
    state['context'] = context
    print(f'ESTE ES EL CONTEXT: {state['context']}')
    return state
    
def node_generate_response(state):
    user_message = state['question']
    context = state['context']
    chat_history = state.get('messages', [])
    
    chain = mga_question_prompt | model #().with_config({'verbose': True})
    response = chain.invoke({
        'context': context, 
        'question': user_message, 
        'chat_history': chat_history
        })
    response_text = response if isinstance(response, str) else response['text']
    chat_history.append(AIMessage(content=response_text))
    state['response'] = response_text
    return state