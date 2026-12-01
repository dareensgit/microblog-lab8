"""Tiny microblog API used for the Lab 8 CI/CD pipeline."""
from flask import Flask

from app.models import PostStore
from app.routes import bp


def create_app():
    """Application factory."""
    application = Flask(__name__)
    application.config["STORE"] = PostStore()
    application.register_blueprint(bp)
    return application
