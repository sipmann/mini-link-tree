from flask import Blueprint, flash, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

from .extensions import db
from .models import User
from .utils import get_current_user


bp = Blueprint("auth", __name__)


@bp.app_context_processor
def inject_current_user():
    return {"current_user": get_current_user()}


@bp.route("/")
def home():
    if session.get("user_id"):
        return redirect(url_for("dashboard.index"))
    return render_template("home.html")


@bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip().lower()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        error = None

        if len(username) < 3 or len(username) > 30 or not username.replace("_", "").isalnum():
            error = "Escolha um username entre 3 e 30 caracteres usando letras, números ou underscore."
        elif User.query.filter_by(username=username).first():
            error = "Esse username já está em uso."
        elif User.query.filter_by(email=email).first():
            error = "Esse e-mail já está cadastrado."
        elif len(password) < 6:
            error = "A senha precisa ter pelo menos 6 caracteres."
        elif password != confirm_password:
            error = "As senhas não conferem."

        if error is None:
            user = User(
                username=username,
                email=email,
                password_hash=generate_password_hash(password),
                page_title=f"@{username}",
            )
            db.session.add(user)
            db.session.commit()
            flash("Conta criada. Faça login para continuar.", "success")
            return redirect(url_for("auth.login"))

        flash(error, "error")

    return render_template("register.html")


@bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        user = User.query.filter_by(email=email).first()
        if user is None or not check_password_hash(user.password_hash, password):
            flash("Credenciais inválidas.", "error")
        else:
            session.clear()
            session["user_id"] = user.id
            return redirect(url_for("dashboard.index"))

    return render_template("login.html")


@bp.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("auth.home"))
