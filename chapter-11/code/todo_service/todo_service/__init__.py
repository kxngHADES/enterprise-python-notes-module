from flask import Flask
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.config.from_object('todo_service.config')

db = SQLAlchemy(app)

from todo_service import models, views

with app.app_context():
    db.create_all()
