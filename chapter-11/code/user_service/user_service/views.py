import uuid
import datetime
from flask import request, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from user_service import app, db
from user_service.models import User, Token


def check_required_fields(req_fields, input_list):
    if all(field in req_fields for field in input_list):
        return True
    return False


@app.route('/ping', methods=['GET'])
def ping():
    return "PONG"


@app.route('/auth/register', methods=['POST'])
def user_registration():
    required_fields = ['username', 'email', 'password']
    response = {}
    user_data = request.get_json()

    if not check_required_fields(required_fields, user_data.keys()):
        response['message'] = "Required fields are missing"
        return jsonify(response), 400

    username = user_data['username']
    password = generate_password_hash(user_data['password'])
    email = user_data['email']
    user = User(username=username, password=password, email=email)

    db.session.add(user)
    try:
        db.session.commit()
    except Exception:
        response['message'] = 'Unable to register the user'
        return jsonify(response), 400

    response['message'] = "User registration successful"
    return jsonify(response), 200


@app.route('/auth/login', methods=['POST'])
def user_login():
    required_fields = ['username', 'password']
    response = {}
    login_data = request.get_json()

    if not check_required_fields(required_fields, login_data.keys()):
        response['message'] = "Required fields are missing"
        return jsonify(response), 400

    username = login_data['username']
    password = login_data['password']
    user = User.query.filter_by(username=username).first()

    if user is None or not check_password_hash(user.password, password):
        response['message'] = "Invalid credentials"
        return jsonify(response), 401

    auth_token = str(uuid.uuid4())
    token = Token(user_id=user.id, auth_token=auth_token)
    db.session.add(token)
    db.session.commit()

    response['message'] = "Login successful"
    response['auth_token'] = auth_token
    return jsonify(response), 200


@app.route('/auth/validate', methods=['POST'])
def validate_token():
    required_fields = ['auth_token']
    response = {}
    token_data = request.get_json()

    if not check_required_fields(required_fields, token_data.keys()):
        response['message'] = "Required fields are missing"
        return jsonify(response), 400

    auth_token = token_data['auth_token']
    token = Token.query.filter_by(auth_token=auth_token).first()

    if token is None:
        response['message'] = "Invalid token"
        return jsonify(response), 401

    now = datetime.datetime.now()
    token_age = now - token.token_timestamp
    if token_age > datetime.timedelta(minutes=60):
        db.session.delete(token)
        db.session.commit()
        response['message'] = "Token expired"
        return jsonify(response), 401

    response['message'] = "Token is valid"
    response['user_id'] = token.user_id
    return jsonify(response), 200
