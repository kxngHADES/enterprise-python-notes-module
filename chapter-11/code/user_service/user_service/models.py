from user_service import db
import datetime


class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(25), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    email = db.Column(db.String(255), nullable=False, unique=True)

    def __repr__(self):
        return "<User {}>".format(self.username)


class Token(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey(User.id))
    auth_token = db.Column(db.String(64), nullable=False, unique=True)
    token_timestamp = db.Column(
        db.DateTime, nullable=False, default=datetime.datetime.now()
    )

    def __repr__(self):
        return "<Token {}>".format(self.id)
