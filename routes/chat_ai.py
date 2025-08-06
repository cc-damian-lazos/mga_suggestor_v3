from langchain.schema import HumanMessage
from langchain_ollama.llms import OllamaLLM
from flask import Blueprint, render_template, jsonify, request

from llm.agent import agent
from llm.agent_tools import tool_for_questions_support


blp = Blueprint('chat_ai', __name__)


@blp.route('/chat-window', methods=['GET'])
def chat_window():
    return render_template('index.html')


@blp.route('/chat', methods=['POST'])
def chat_to_llm():
    user_message = request.json['user_message']
    
    state = {
        'messages': [{'role': 'user', 'content': user_message}]
    }
    
    agent_invoke = agent.invoke(state)
    
    ai_messages = agent_invoke['messages']
    ai_message = ai_messages[-1]
    response = ai_message.content
    
    return jsonify({'response': response})
