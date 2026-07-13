import requests
from flask import request, jsonify
from todo_service import app, db
from todo_service.config import USER_SERVICE_ENDPOINT
from todo_service.models import List, Item


def check_required_fields(req_fields, input_list):
    if all(field in req_fields for field in input_list):
        return True
    return False


def validate_user(auth_token):
    endpoint = USER_SERVICE_ENDPOINT + '/auth/validate'
    resp = requests.post(endpoint, json={"auth_token": auth_token})
    if resp.status_code == 200:
        user = resp.json()
        return user['user_id']
    return None


@app.route('/list/new', methods=['POST'])
def new_list():
    required_fields = ['auth_token', 'list_name']
    response = {}
    list_data = request.get_json()

    if not check_required_fields(required_fields, list_data.keys()):
        response['message'] = 'The required parameters are not provided'
        return jsonify(response), 400

    auth_token = list_data['auth_token']
    user_id = validate_user(auth_token)

    if user_id is None:
        response['message'] = "Unable to login user. Please check the auth token"
        return jsonify(response), 400

    list_name = list_data['list_name']
    new_list = List(user_id=user_id, list_name=list_name)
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

    auth_token = item_data['auth_token']
    user_id = validate_user(auth_token)

    if user_id is None:
        response['message'] = "Unable to login user. Please check the auth token"
        return jsonify(response), 400

    list_name = item_data['list_name']
    todo_list = List.query.filter_by(
        user_id=user_id, list_name=list_name
    ).first()

    if todo_list is None:
        response['message'] = "List not found"
        return jsonify(response), 404

    items = item_data['items']
    for item_name in items:
        item = Item(list_id=todo_list.id, item_name=item_name)
        db.session.add(item)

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

    auth_token = view_data['auth_token']
    user_id = validate_user(auth_token)

    if user_id is None:
        response['message'] = "Unable to login user. Please check the auth token"
        return jsonify(response), 400

    list_name = view_data['list_name']
    todo_list = List.query.filter_by(
        user_id=user_id, list_name=list_name
    ).first()

    if todo_list is None:
        response['message'] = "List not found"
        return jsonify(response), 404

    items = Item.query.filter_by(list_id=todo_list.id).all()
    response['list_name'] = todo_list.list_name
    response['items'] = [item.item_name for item in items]
    return jsonify(response), 200
