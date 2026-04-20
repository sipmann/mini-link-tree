from flask import Blueprint, abort, render_template

from .models import User
from .utils import BACKGROUND_OPTIONS


bp = Blueprint("public", __name__)


@bp.route("/u/<username>")
def profile(username: str):
    user = User.query.filter_by(username=username.lower()).first()
    if user is None:
        abort(404)

    active_links = [link for link in user.links if link.is_active]
    return render_template(
        "public_profile.html",
        profile_user=user,
        links=active_links,
        background_name=BACKGROUND_OPTIONS.get(user.background_style, "Sunset Glow"),
    )
