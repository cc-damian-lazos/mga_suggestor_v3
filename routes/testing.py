from difflib import get_close_matches, SequenceMatcher

from flask import Blueprint, jsonify, render_template



blp = Blueprint('testing', __name__)


@blp.route('/testing', methods=['GET', 'POST'])
def testing_page():
    pass

@blp.route('/testing/<companie>', methods=['POST', 'GET'])
def testing_companie_name(companie):
    user_input = companie.lower()
    insurer_names = [
        "canal", "northland", "progressive", "qualitas", "iat specialty",
        "national indemnity", "empire underwriters", "a-one", "nico", "amtrust"
    ]
    
    match = get_close_matches(user_input, insurer_names, 3, 0.2)
    print(f'USER IPUT: {user_input}')
    print(f'MATCH FOUND: {match}')
    return render_template('testing.html', response=match)
    
    