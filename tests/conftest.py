import os
import shutil

import pytest
from sqlalchemy.pool import StaticPool
from werkzeug.security import generate_password_hash

from app import create_app
from app.extensions import db
from app.models import User


@pytest.fixture
def app():
    test_data_path = os.path.abspath(os.path.join("instance", "test-data"))
    upload_path = os.path.join(test_data_path, "uploads")

    shutil.rmtree(test_data_path, ignore_errors=True)

    app = create_app(
        {
            "TESTING": True,
            "SECRET_KEY": "test-secret",
            "SQLALCHEMY_DATABASE_URI": "sqlite://",
            "SQLALCHEMY_ENGINE_OPTIONS": {
                "connect_args": {"check_same_thread": False},
                "poolclass": StaticPool,
            },
            "UPLOAD_FOLDER": upload_path,
        }
    )

    yield app

    with app.app_context():
        db.session.remove()
        db.drop_all()

    shutil.rmtree(test_data_path, ignore_errors=True)


@pytest.fixture
def client(app):
    return app.test_client()


def create_user(username="alice", email="alice@example.com", password="secret123", is_admin=False):
    user = User(
        username=username,
        email=email,
        password_hash=generate_password_hash(password),
        page_title=f"@{username}",
        is_admin=is_admin,
    )
    db.session.add(user)
    db.session.commit()
    db.session.refresh(user)
    return user


@pytest.fixture
def user(app):
    with app.app_context():
        return create_user()


@pytest.fixture
def admin_user(app):
    with app.app_context():
        return create_user(
            username="admin",
            email="admin@example.com",
            password="secret123",
            is_admin=True,
        )


def login(client, user_id):
    with client.session_transaction() as session:
        session["user_id"] = user_id
