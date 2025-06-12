import os
import json
from typing import List
from pathlib import Path

from langchain_chroma import Chroma
from langchain.chains import LLMChain
from langchain.schema import Document
from langchain_huggingface import HuggingFaceEmbeddings
from langchain.prompts import PromptTemplate, load_prompt
from langchain_community.document_loaders import JSONLoader
from flask import Blueprint, render_template, jsonify, request
from langchain_community.memory.kg import ConversationKGMemory
from langchain_core.runnables import RunnableLambda, RunnablePassthrough

from llm.model import model
from llm.db import chroma_db
from llm.classes.ModelMemory import ModelMemory
from llm.prompts.mga_names_list import mga_names_list
from llm.classes.PromptProvider import PromptProvider
from llm.functions import get_mga_data_from_files, create_documents_from_mga_data

blp = Blueprint('chat_ai', __name__)
model_memory = ModelMemory()
prompt_provider = PromptProvider()
memory = model_memory.summary_memory()
prompt_mga_questions = prompt_provider.get_prompt('mga_questions_v2.json').template
prompt_mga_name_extraction = prompt_provider.get_prompt('mga_name_extraction.json').template

@blp.route('/chat-window', methods=['GET'])
def chat_window():
    return render_template('index.html')

@blp.route('/chat', methods=['POST'])
def chat_to_llm():
    user_message = request.json['user_message']
        
    prompt_mga_name = PromptTemplate(
        input_variables=['context', 'question'],
        template=(prompt_mga_name_extraction)
        )
    
    mga_name_chain = LLMChain(llm=model, prompt=prompt_mga_name, verbose=True)
    mga_name = mga_name_chain.run({'context': mga_names_list, 'question': user_message})
    print(f'MGA RECONOCIDA: {mga_name}')
    
    relevant_vectors = chroma_db._collection.get(where={"mga": mga_name})
    
    texts = relevant_vectors['documents']
    context = '\n\n'.join(texts)
    
    print(f'PREGUNTA DEL USUARIO: {user_message}')
    print(f'VECTORES RELEVANTES: {texts}')
    print(f'CONTEXTO ENTREGADO A LA AI: {context}')

    prompt = PromptTemplate(
        input_variables=['context', 'question', 'chat_history'],
        template=(prompt_mga_questions)
    )
    
    chat_history = memory.chat_memory.messages
    
    chain = LLMChain(llm=model, prompt=prompt, memory=memory, verbose=True)
    response = chain.invoke({'context': context, 'question': user_message, 'chat_history':chat_history})
    print(f'chat_history: {chat_history}')
    print(f'MENSAJES EN MEMORIA BUFFER: {memory}')
    print(f'RESPUESTA DEL CHAIN: {response}')
    
    return jsonify({'response': response['text']})