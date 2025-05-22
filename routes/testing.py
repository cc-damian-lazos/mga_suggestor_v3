from flask import Blueprint, render_template

blp = Blueprint('testing', __name__)

@blp.route('/testing', methods=['GET', 'POST'])
def testing_page():
    return render_template('testing.html')