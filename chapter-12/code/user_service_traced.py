"""
Traced User Service — extends the user_service from Chapter 11 with Jaeger tracing.

Requirements:
    pip install flask flask-sqlalchemy werkzeug jaeger-client flask-opentracing

A Jaeger all-in-one instance must be running (default: localhost:6831).
Start one with Docker:
    docker run -d --name jaeger -p 6831:6831/udp -p 16686:16686 jaegertracing/all-in-one:latest
"""

import uuid
import datetime
from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from jaeger_client import Config
from flask_opentracing import FlaskTracer

app = Flask(__name__)
app.config['SECRET_KEY'] = 'du373r3uie3yf3@U#^$*EU9373^#'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///user_service.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)


class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(25), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    email = db.Column(db.String(255), nullable=False, unique=True)


class Token(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey(User.id))
    auth_token = db.Column(db.String(64), nullable=False, unique=True)
    token_timestamp = db.Column(
        db.DateTime, nullable=False, default=datetime.datetime.now()
    )


with app.app_context():
    db.create_all()


def init_tracer():
    config = Config(
        config={'sampler': {'type': 'const', 'param': 1}},
        service_name='user_service',
    )
    return config.initialize_tracer()


flask_tracer = FlaskTracer(init_tracer, True, app)


def check_required_fields(req_fields, input_list):
    return all(field in req_fields for field in input_list)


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


if __name__ == '__main__':
    app.run(debug=True, port=5000)
