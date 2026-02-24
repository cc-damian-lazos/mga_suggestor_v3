from flask import Flask
from dotenv import load_dotenv

from llm.db import guidelines_db, mgas_db
from routes.testing import blp as TestingBlueprint
from routes.prompts import blp as PromptsBlueprint
from routes.chat_ai import blp as ChatToAIBlueprint
from routes.suggest_mga import blp as SuggestMGABlueprint
from routes.vectorstore import blp as VectorstoreBlueprint
from llm.functions import process_mongo_atlas_vector_index
from routes.guidelines_manager import blp as GuidelinesManagerBlueprint



load_dotenv()

def create_app():
    app = Flask(__name__)
    
    app.register_blueprint(TestingBlueprint)
    app.register_blueprint(PromptsBlueprint)
    app.register_blueprint(ChatToAIBlueprint)
    app.register_blueprint(SuggestMGABlueprint)
    app.register_blueprint(VectorstoreBlueprint)
    app.register_blueprint(GuidelinesManagerBlueprint)
    
    process_mongo_atlas_vector_index(guidelines_db, 'guidelines_index')
    process_mongo_atlas_vector_index(mgas_db, 'mga_index')
    
    return app