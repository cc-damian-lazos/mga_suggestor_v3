from flask import Blueprint, request, render_template, jsonify

from llm.agent import agent

blp = Blueprint('suggest_mga', __name__)

@blp.route('/show_form', methods=['GET'])
def show_form():
    return render_template('client_form.html')

@blp.route('/submit_client_data', methods=['POST'])
def submit_client_data():
    try:
        data = request.json
        print(f'ESTA ES LA DATA: {data}')
        
        if not data.get('state'):
            return jsonify({'error': 'State es requerido'}), 400
        if not data.get('businessExperience'):
            return jsonify({'error': 'Years of Experience es requerido'}), 400
                
        # client_data = {
        #     'state': data['state'],
        #     'businessExperience': int(data['businessExperience']) if data['years_of_experience'] else 0,
        #     'commodities': data['commodities'],
        #     'operationRadius': data['operationRadius'],
        #     'drivers': data['drivers'],
        #     'coverages': data['coverages'],
        #     'vehicles': data['vehicles'],
        #     'additional_comments': data.get('additional_comments', ''),
        # }
        
        # user_message = f"""
        # Sugiere con que MGA's y compañias aseguradoras poder cotizar a este cliente
        # de acuerdo a las siguientes caracteristicas:
        
        # {client_data}
        # """
        
        state = {
        'messages': [{'role': 'user', 'content': str(data)}]
        }
                
        agent_invoke = agent.invoke(state)
        ai_messages = agent_invoke['messages']
        ai_message = ai_messages[-1]
        response = ai_message.content
        return jsonify({'response': response})
        
    except Exception as e:
        print(f'ERROR: {str(e)}')
        return jsonify({'error': str(e)}), 500