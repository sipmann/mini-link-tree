from .extensions import db


class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(30), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    page_title = db.Column(db.String(80), nullable=False, default="Minha página")
    bio = db.Column(db.String(255), nullable=False, default="Compartilhe seus links")
    background_style = db.Column(db.String(30), nullable=False, default="sunset")
    accent_color = db.Column(db.String(7), nullable=False, default="#ffffff")
    logo_filename = db.Column(db.String(255), nullable=True)
    is_admin = db.Column(db.Boolean, nullable=False, default=False)

    links = db.relationship(
        "Link",
        backref="user",
        lazy=True,
        cascade="all, delete-orphan",
        order_by="Link.position.asc()",
    )


class Link(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(80), nullable=False)
    url = db.Column(db.String(255), nullable=False)
    position = db.Column(db.Integer, nullable=False, default=0)
    is_active = db.Column(db.Boolean, nullable=False, default=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
