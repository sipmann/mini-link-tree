import os
import uuid
from functools import wraps
from urllib.parse import urlparse

from flask import current_app, redirect, session, url_for
from werkzeug.utils import secure_filename

from .models import User


ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "gif", "webp"}
BACKGROUND_OPTIONS = {
    "sunset": "Sunset Glow",
    "forest": "Forest Mist",
    "ocean": "Ocean Breeze",
    "midnight": "Midnight Grid",
}


def allowed_file(filename: str) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def save_logo(file_storage):
    if not file_storage or not file_storage.filename:
        return None

    if not allowed_file(file_storage.filename):
        return None

    extension = file_storage.filename.rsplit(".", 1)[1].lower()
    filename = secure_filename(f"{uuid.uuid4().hex}.{extension}")
    destination = os.path.join(current_app.config["UPLOAD_FOLDER"], filename)
    file_storage.save(destination)
    return filename


def get_current_user():
    user_id = session.get("user_id")
    if not user_id:
        return None
    return User.query.get(user_id)


def login_required(view):
    @wraps(view)
    def wrapped_view(**kwargs):
        if "user_id" not in session:
            return redirect(url_for("auth.login"))
        return view(**kwargs)

    return wrapped_view


def normalize_url(url: str) -> str:
    parsed = urlparse(url)
    if parsed.scheme:
        return url
    return f"https://{url}"
