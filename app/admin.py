from functools import wraps
from flask import Blueprint, render_template, session, redirect, url_for, flash
from .models import User, Link

bp = Blueprint("admin", __name__, url_prefix="/admin")


# ---------------------------------------------------------------------------
# Decorator
# ---------------------------------------------------------------------------

def admin_required(f):
    """Protege rotas: exige sessão ativa e usuário com is_admin=True."""
    @wraps(f)
    def decorated(*args, **kwargs):
        user_id = session.get("user_id")
        if not user_id:
            flash("Faça login para continuar.", "warning")
            return redirect(url_for("login"))  # ajuste para o nome da sua rota de login

        user = User.query.get(user_id)
        if not user or not user.is_admin:
            flash("Acesso restrito a administradores.", "danger")
            return redirect(url_for("dashboard.index"))  # ajuste para a rota home do seu app

        return f(*args, **kwargs)
    return decorated


# ---------------------------------------------------------------------------
# Rotas
# ---------------------------------------------------------------------------

@bp.route("/")
@admin_required
def dashboard():
    total_users  = User.query.count()
    admin_users  = User.query.filter_by(is_admin=True).count()
    regular_users = total_users - admin_users
    total_links  = Link.query.count()
    active_links = Link.query.filter_by(is_active=True).count()

    recent_users = (
        User.query
        .order_by(User.id.desc())
        .limit(10)
        .all()
    )

    stats = {
        "total_users":   total_users,
        "admin_users":   admin_users,
        "regular_users": regular_users,
        "total_links":   total_links,
        "active_links":  active_links,
    }

    return render_template(
        "admin/dashboard.html",
        stats=stats,
        recent_users=recent_users,
    )