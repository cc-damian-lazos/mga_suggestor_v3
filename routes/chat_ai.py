from langchain.schema import HumanMessage
from flask import Blueprint, render_template, jsonify, request

from llm.graph import graph


blp = Blueprint('chat_ai', __name__)

@blp.route('/chat-window', methods=['GET'])
def chat_window():
    return render_template('index.html')

@blp.route('/chat', methods=['POST'])
def chat_to_llm():
    user_message = request.json['user_message']
    chat_history = graph.chat_history
    chat_history.append(HumanMessage(content=user_message))
    state = {
        'question': user_message,
        'messages': chat_history
    }
    graph_response = graph.graph_for_market_suggestions(state)    
    return jsonify({'response': graph_response['response']})
