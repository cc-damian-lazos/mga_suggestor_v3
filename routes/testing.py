from flask import Blueprint, render_template, jsonify

from llm.db import mongo_db, mongo_vectore_store
from llm.functions import get_mga_data_from_files, create_documents_from_mga_data


blp = Blueprint('testing', __name__)


@blp.route('/testing', methods=['GET', 'POST'])
def testing_page():
    testing_value = 'progressive_0'
    collection = mongo_db.get_collection('testing')
    collection.insert_one({'name': testing_value})
    return render_template('testing.html', response=testing_value)

@blp.route('/testing-add-documents', methods=['GET', 'POST'])
def testing_add_documents():
    mgas_data = get_mga_data_from_files() 
    
    documents = create_documents_from_mga_data(mgas_data)
    
    mongo_vectore_store.add_documents(documents=documents)
    
    return jsonify({'response': 'Json guidelines files successfully vectorized and stored.'})

@blp.route('/testing-get-document')
def testing_get_document():
    retriever = mongo_vectore_store.as_retriever(
        search_kwargs={
            "k": 1,
            "filter": {"metadata.mga": "amwins"}
        })
    query = "La mga AmWins puede cotizar en Texas?"
    documents = mongo_vectore_store.similarity_search(query, k=1, filter={'metadata.mga': 'amwins'})
    # documents = retriever.invoke(query)
    print(documents)
    return render_template('testing.html', response=documents)