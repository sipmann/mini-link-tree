from app.extensions import db
from app.models import Link, User
from tests.conftest import create_user, login


def test_register_creates_user_and_redirects_to_login(client, app):
    response = client.post(
        "/register",
        data={
            "username": "New_User",
            "email": "new@example.com",
            "password": "secret123",
            "confirm_password": "secret123",
        },
    )

    assert response.status_code == 302
    assert response.headers["Location"].endswith("/login")

    with app.app_context():
        user = User.query.filter_by(username="new_user").one()
        assert user.email == "new@example.com"
        assert user.password_hash != "secret123"


def test_login_with_valid_credentials_sets_session(client, user):
    response = client.post(
        "/login",
        data={"email": "alice@example.com", "password": "secret123"},
    )

    assert response.status_code == 302
    assert response.headers["Location"].endswith("/dashboard/")

    with client.session_transaction() as session:
        assert session["user_id"] == user.id


def test_dashboard_requires_login(client):
    response = client.get("/dashboard/")

    assert response.status_code == 302
    assert response.headers["Location"].endswith("/login")


def test_add_link_normalizes_url_and_sets_position(client, app, user):
    login(client, user.id)

    response = client.post(
        "/dashboard/links/add",
        data={"title": "Site", "url": "example.com"},
    )

    assert response.status_code == 302

    with app.app_context():
        link = Link.query.filter_by(user_id=user.id).one()
        assert link.title == "Site"
        assert link.url == "https://example.com"
        assert link.position == 1
        assert link.is_active


def test_public_profile_shows_only_active_links(client, app, user):
    with app.app_context():
        active = Link(title="Active", url="https://active.test", position=1, user_id=user.id)
        inactive = Link(
            title="Inactive",
            url="https://inactive.test",
            position=2,
            user_id=user.id,
            is_active=False,
        )
        db.session.add_all([active, inactive])
        db.session.commit()

    response = client.get("/u/alice")

    assert response.status_code == 200
    assert b"Active" in response.data
    assert b"Inactive" not in response.data


def test_admin_dashboard_redirects_anonymous_users_to_login(client):
    response = client.get("/admin/")

    assert response.status_code == 302
    assert response.headers["Location"].endswith("/login")


def test_admin_dashboard_rejects_regular_users(client, user):
    login(client, user.id)

    response = client.get("/admin/")

    assert response.status_code == 302
    assert response.headers["Location"].endswith("/dashboard/")


def test_admin_dashboard_shows_stats_for_admin(client, app, admin_user):
    with app.app_context():
        regular = create_user(username="bob", email="bob@example.com")
        db.session.add(Link(title="Bob Link", url="https://example.com", position=1, user_id=regular.id))
        db.session.commit()

    login(client, admin_user.id)

    response = client.get("/admin/")

    assert response.status_code == 200
    assert b"2" in response.data
