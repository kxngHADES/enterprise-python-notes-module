"""
Traced To-do Manager Service — extends the todo_service from Chapter 11 with Jaeger tracing.

Requirements:
    pip install flask flask-sqlalchemy requests jaeger-client flask-opentracing opentracing-instrumentation

A Jaeger all-in-one instance must be running (default: localhost:6831).
The user_service_traced.py must also be running on port 5000.
"""

import requests
from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from jaeger_client import Config
from flask_opentracing import FlaskTracer
from opentracing_instrumentation.client_hooks import install_all_patches

app = Flask(__name__)
app.config['SECRET_KEY'] = 'du373r3uie3yf3@U#^$*EU9373^#'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///todo_service.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['USER_SERVICE_ENDPOINT'] = 'http://localhost:5000'

db = SQLAlchemy(app)


class List(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, nullable=False)
    list_name = db.Column(db.String(25), nullable=False)
    db.UniqueConstraint('user_id', 'list_name', name='list_name_uiq')


class Item(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    list_id = db.Column(db.Integer, db.ForeignKey(List.id))
    item_name = db.Column(db.String(50), nullable=False)
    db.UniqueConstraint('list_id', 'item_name', name='item_list_uiq')


with app.app_context():
    db.create_all()


def init_tracer():
    config = Config(
        config={
            'enabled': True,
            'sampler': {'type': 'const', 'param': 1},
            'logging': True,
        },
        service_name='todo-service',
        validate=True,
    )
    return config.initialize_tracer()


install_all_patches()
flask_tracer = FlaskTracer(init_tracer, True, app)


def check_required_fields(req_fields, input_list):
    return all(field in req_fields for field in input_list)


def validate_user(auth_token):
    endpoint = app.config['USER_SERVICE_ENDPOINT'] + '/auth/validate'
    resp = requests.post(endpoint, json={"auth_token": auth_token})
    if resp.status_code == 200:
        return resp.json()['user_id']
    return None


@app.route('/list/new', methods=['POST'])
def new_list():
    required_fields = ['auth_token', 'list_name']
    response = {}
    list_data = request.get_json()

    if not check_required_fields(required_fields, list_data.keys()):
        response['message'] = 'The required parameters are not provided'
        return jsonify(response), 400

    user_id = validate_user(list_data['auth_token'])
    if user_id is None:
        response['message'] = "Unable to login user. Please check the auth token"
        return jsonify(response), 400

    new_list = List(user_id=user_id, list_name=list_data['list_name'])
    db.session.add(new_list)
    try:
        db.session.commit()
    except Exception:
        response['message'] = "Unable to create a new todo-list"
        return jsonify(response), 500

    response['message'] = "List created"
    return jsonify(response), 200


@app.route('/list/add_item', methods=['POST'])
def add_item():
    required_fields = ['auth_token', 'list_name', 'items']
    response = {}
    item_data = request.get_json()

    if not check_required_fields(required_fields, item_data.keys()):
        response['message'] = 'The required parameters are not provided'
        return jsonify(response), 400

    user_id = validate_user(item_data['auth_token'])
    if user_id is None:
        response['message'] = "Unable to login user. Please check the auth token"
        return jsonify(response), 400

    todo_list = List.query.filter_by(
        user_id=user_id, list_name=item_data['list_name']
    ).first()
    if todo_list is None:
        response['message'] = "List not found"
        return jsonify(response), 404

    for item_name in item_data['items']:
        db.session.add(Item(list_id=todo_list.id, item_name=item_name))

    try:
        db.session.commit()
    except Exception:
        response['message'] = "Unable to add items to the list"
        return jsonify(response), 500

    response['message'] = "Items added"
    return jsonify(response), 200


@app.route('/list/view', methods=['POST'])
def view_list():
    required_fields = ['auth_token', 'list_name']
    response = {}
    view_data = request.get_json()

    if not check_required_fields(required_fields, view_data.keys()):
        response['message'] = 'The required parameters are not provided'
        return jsonify(response), 400

    user_id = validate_user(view_data['auth_token'])
    if user_id is None:
        response['message'] = "Unable to login user. Please check the auth token"
        return jsonify(response), 400

    todo_list = List.query.filter_by(
        user_id=user_id, list_name=view_data['list_name']
    ).first()
    if todo_list is None:
        response['message'] = "List not found"
        return jsonify(response), 404

    items = Item.query.filter_by(list_id=todo_list.id).all()
    response['list_name'] = todo_list.list_name
    response['items'] = [item.item_name for item in items]
    return jsonify(response), 200


if __name__ == '__main__':
    app.run(debug=True, port=5001)
