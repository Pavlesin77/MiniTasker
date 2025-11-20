from db import db


class UserModel(db.Model):
    __tablename__ = "users"  # ime tabele u bazi

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(256), nullable=False)

    tasks = db.relationship("TaskModel", back_populates="user", lazy="dynamic", cascade='all, delete-orphan')
