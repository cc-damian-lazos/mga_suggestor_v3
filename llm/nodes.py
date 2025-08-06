from llm.model import model
from llm.db import chroma_db
from llm.templates.mga_names_list import mga_names_list
from llm.prompts import mga_question_prompt, mga_name_extraction_prompt, retrieve_mga_guidelines_prompt


def node_extract_mga_name(state):
    user_message = state['question']
    
    prompt = mga_name_extraction_prompt.format(
        context = mga_names_list,
        question = user_message
    )
    print(f'ESTE ES EL PROMPT PARA EL NOMBRE DE LA MGA: {prompt}')
    mga_name = model.invoke(prompt)
    
    state['mga'] = mga_name.content
    print(f'ESTE ES EL MGA NAME: {state['mga']}')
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
    
    prompt = mga_question_prompt.format(
        context = context,
        question = user_message,
        chat_history = chat_history
    )
    response = model.invoke(prompt)
    
    chat_history.append(response)
    state['response'] = response.content
    return state

def node_retrieving_guidelines(state):
    user_message = state['question']
    context = state['context']
    chat_history = state.get('messages', [])

    prompt = retrieve_mga_guidelines_prompt.format(
        context = context,
        question = user_message,
        chat_history = chat_history
    )
    response = model.invoke(prompt)
    
    chat_history.append(response)
    state['response'] = response.content
    return state 


def node_testing_one(state):
    '''
    ELIMINAR ESTA FUNCION DE PRUEBA
    
    Esta funcion genera un chiste aleatorio.
    '''
    response = model.invoke('Cuentame un chiste de fantasmas')
    state['response'] = response.content
    return state