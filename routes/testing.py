from flask import Blueprint


blp = Blueprint('testing', __name__)


@blp.route('/testing', methods=['GET', 'POST'])
def testing_page():
    pass