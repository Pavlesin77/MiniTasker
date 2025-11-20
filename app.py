import os
from flask import Flask
import config
from db import db
from dotenv import load_dotenv
from routes import users_bp, tasks_bp


def create_app(env_file):
    """Kreira i konfiguriše Flask aplikaciju"""
    # Učitaj odgovarajući .env fajl
    load_dotenv(env_file)

    app = Flask(__name__)
    app.config.from_object(config)
    app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv("DATABASE_URL")
    app.secret_key = os.getenv("SECRET_KEY")
    db.init_app(app)

    app.register_blueprint(users_bp)
    app.register_blueprint(tasks_bp)

    return app


if __name__ == "__main__":
    app = create_app(".env_postgres")
    app.run()

# @app.route("/")
# def index():
#     return "MiniTasker API radi!"
#
#
# if __name__ == "__main__":
#     app.run()
