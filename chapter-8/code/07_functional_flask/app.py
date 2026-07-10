"""
Simple Flask application — BugZot bug tracker API.

BEFORE: No tests for the API endpoints.
"""
from flask import Flask, jsonify, request
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///bugzot.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)


class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)

    def to_dict(self):
        return {"id": self.id, "username": self.username, "email": self.email}


class Bug(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    severity = db.Column(db.String(20), nullable=False)
    status = db.Column(db.String(20), default='open')
    reporter = db.Column(db.String(80), nullable=False)

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "severity": self.severity,
            "status": self.status,
            "reporter": self.reporter,
        }


with app.app_context():
    db.create_all()


# ── Routes ────────────────────────────────────────────────

@app.route('/')
def index():
    return jsonify({"message": "Welcome to BugZot!"})


@app.route('/users', methods=['GET'])
def get_users():
    users = User.query.all()
    return jsonify([u.to_dict() for u in users])


@app.route('/users', methods=['POST'])
def create_user():
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "Request body must be JSON"}), 400
    if 'username' not in data or 'email' not in data:
        return jsonify({"error": "username and email are required"}), 400
    if User.query.filter_by(username=data['username']).first():
        return jsonify({"error": "Username already exists"}), 409
    if User.query.filter_by(email=data['email']).first():
        return jsonify({"error": "Email already exists"}), 409
    user = User(username=data['username'], email=data['email'])
    db.session.add(user)
    db.session.commit()
    return jsonify(user.to_dict()), 201


@app.route('/users/<int:user_id>', methods=['GET'])
def get_user(user_id):
    user = db.session.get(User, user_id)
    if not user:
        return jsonify({"error": "User not found"}), 404
    return jsonify(user.to_dict())


@app.route('/bugs', methods=['GET'])
def get_bugs():
    bugs = Bug.query.all()
    return jsonify([b.to_dict() for b in bugs])


@app.route('/bugs', methods=['POST'])
def create_bug():
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "Request body must be JSON"}), 400
    required = ['title', 'description', 'severity', 'reporter']
    for field in required:
        if field not in data:
            return jsonify({"error": f"{field} is required"}), 400
    if data['severity'] not in ('low', 'medium', 'high', 'critical'):
        return jsonify({"error": "severity must be low, medium, high, or critical"}), 400
    bug = Bug(
        title=data['title'],
        description=data['description'],
        severity=data['severity'],
        reporter=data['reporter'],
    )
    db.session.add(bug)
    db.session.commit()
    return jsonify(bug.to_dict()), 201


if __name__ == '__main__':
    app.run(debug=True)
