from flask import Flask
from dotenv import load_dotenv

from routes.testing import blp as TestingBlueprint
from routes.chat_ai import blp as ChatToAIBlueprint
from routes.vectorstore import blp as VectorstoreBlueprint


load_dotenv()

def create_app():
    app = Flask(__name__)
    
    app.register_blueprint(TestingBlueprint)
    app.register_blueprint(ChatToAIBlueprint)
    app.register_blueprint(VectorstoreBlueprint)
    
    return app