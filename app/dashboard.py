from flask import Blueprint, flash, redirect, render_template, request, url_for

from .extensions import db
from .models import Link
from .utils import BACKGROUND_OPTIONS, get_current_user, login_required, normalize_url, save_logo


bp = Blueprint("dashboard", __name__, url_prefix="/dashboard")


@bp.route("/")
@login_required
def index():
    user = get_current_user()
    return render_template(
        "dashboard.html",
        user=user,
        background_options=BACKGROUND_OPTIONS,
    )


@bp.route("/profile", methods=["POST"])
@login_required
def update_profile():
    user = get_current_user()
    page_title = request.form.get("page_title", "").strip()
    bio = request.form.get("bio", "").strip()
    background_style = request.form.get("background_style", "sunset")
    accent_color = request.form.get("accent_color", "#ffffff").strip()
    logo = request.files.get("logo")

    if not page_title:
        flash("O título da página é obrigatório.", "error")
        return redirect(url_for("dashboard.index"))

    user.page_title = page_title[:80]
    user.bio = bio[:255] or "Compartilhe seus links"
    user.background_style = background_style if background_style in BACKGROUND_OPTIONS else "sunset"
    user.accent_color = accent_color if accent_color.startswith("#") and len(accent_color) == 7 else "#ffffff"

    saved_logo = save_logo(logo)
    if logo and logo.filename and not saved_logo:
        flash("Formato de logo inválido. Use PNG, JPG, GIF ou WEBP.", "error")
        return redirect(url_for("dashboard.index"))
    if saved_logo:
        user.logo_filename = saved_logo

    db.session.commit()
    flash("Perfil atualizado.", "success")
    return redirect(url_for("dashboard.index"))


@bp.route("/links/add", methods=["POST"])
@login_required
def add_link():
    user = get_current_user()
    title = request.form.get("title", "").strip()
    url = request.form.get("url", "").strip()

    if not title or not url:
        flash("Informe título e URL para adicionar um link.", "error")
        return redirect(url_for("dashboard.index"))

    last_link = Link.query.filter_by(user_id=user.id).order_by(Link.position.desc()).first()
    next_position = 1 if last_link is None else last_link.position + 1

    link = Link(
        title=title[:80],
        url=normalize_url(url[:255]),
        user_id=user.id,
        position=next_position,
    )
    db.session.add(link)
    db.session.commit()
    flash("Link adicionado.", "success")
    return redirect(url_for("dashboard.index"))


@bp.route("/links/<int:link_id>/toggle", methods=["POST"])
@login_required
def toggle_link(link_id: int):
    user = get_current_user()
    link = Link.query.filter_by(id=link_id, user_id=user.id).first_or_404()
    link.is_active = not link.is_active
    db.session.commit()
    flash("Status do link atualizado.", "success")
    return redirect(url_for("dashboard.index"))


@bp.route("/links/<int:link_id>/delete", methods=["POST"])
@login_required
def delete_link(link_id: int):
    user = get_current_user()
    link = Link.query.filter_by(id=link_id, user_id=user.id).first_or_404()
    db.session.delete(link)
    db.session.commit()
    flash("Link removido.", "success")
    return redirect(url_for("dashboard.index"))
