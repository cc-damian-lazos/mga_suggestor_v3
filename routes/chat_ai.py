import os
import json
from typing import List

from langchain_chroma import Chroma
from langchain.schema import Document
from langchain.prompts import PromptTemplate
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.document_loaders import JSONLoader
from flask import Blueprint, render_template, jsonify, request
from langchain.chains import LLMChain

from llm.models import model

blp = Blueprint('chat_ai', __name__)

@blp.route('/chat-window', methods=['GET'])
def chat_window():
    return render_template('index.html')

@blp.route('/chat', methods=['POST'])
def chat_to_llm():
    user_message = request.json['user_message']
    
    
    with open(os.path.join('llm', 'guidelines', 'amwins.json'), 'r', encoding='utf-8') as f:
        json_data = json.load(f)
    
    documents = []
    for insurance_company in json_data['aseguradoras']:
        document = Document(page_content= str(insurance_company['guidelines']) , metadata={
            'mga': json_data['mga'],
            'file_name': 'amwins.json',
            'aseguradora': insurance_company['nombre'],
            'propiedad': 'guidelines'
        })
        documents.append(document)
        
    embedding_function = HuggingFaceEmbeddings(model_name='sentence-transformers/all-MiniLM-L6-v2')
    
    chroma_db = Chroma(
        collection_name='guidelines_amwins',
        embedding_function=embedding_function,
        persist_directory='llm/db/guidelines.db'
    )
    
    chroma_db.add_documents(documents)
    
    relevant_vectors = chroma_db._collection.get(
        where={"aseguradora": "Northland (GEICO Texas Mutual Insurance Company)"}
    )
    
    texts = relevant_vectors['documents']
    metadatas = relevant_vectors['metadatas']
    context = '\n\n'.join(texts)
    prompt = PromptTemplate(
        input_variables=['context', 'question'],
        template=(
            "Usa solo esta informacion: {context}\nY con ella responde a la pregunta: {question}"
        )
    )
    
    chain = LLMChain(llm=model, prompt=prompt)
    response = chain.run({'context': context, 'question': user_message})
    
    
    
    
    
    print(response)
        

        
        

        
        
        
        
        

        
        
    return jsonify({'response': response})