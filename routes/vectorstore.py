from flask import Blueprint, render_template, jsonify

from llm.db import chroma_db
from llm.functions import get_mga_data_from_files, create_documents_from_mga_data


blp = Blueprint('vectorstore', __name__)

@blp.route('/vectorstore', methods=['GET'])
def vectorize_json_files():
    mgas_data = get_mga_data_from_files() 
    
    documents = create_documents_from_mga_data(mgas_data)
    
    chroma_db.add_documents(documents=documents)
    
    return jsonify({'response': 'Json guidelines files successfully vectorized and stored.'})