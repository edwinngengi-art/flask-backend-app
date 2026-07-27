from flask import Blueprint, jsonify, request, session

from .extensions import db
from .models import JournalEntry, User
from .schemas import serialize_entry, serialize_entries, serialize_user

main_bp = Blueprint("main", __name__)


@main_bp.route("/signup", methods=["POST"])
def signup():
    data = request.get_json(silent=True) or {}
    username = data.get("username")
    password = data.get("password")
    email = data.get("email")

    if not username or not password or not email:
        return jsonify({"error": "username, password, and email are required"}), 400

    if User.query.filter((User.username == username) | (User.email == email)).first():
        return jsonify({"error": "username or email already exists"}), 409

    user = User(username=username, email=email, password=password)
    db.session.add(user)
    db.session.commit()

    session["user_id"] = user.id
    return jsonify({"user": serialize_user(user)}), 201


@main_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json(silent=True) or {}
    username = data.get("username")
    password = data.get("password")

    user = User.query.filter_by(username=username).first()
    if not user or not user.check_password(password):
        return jsonify({"error": "invalid credentials"}), 401

    session["user_id"] = user.id
    return jsonify({"user": serialize_user(user)})


@main_bp.route("/logout", methods=["POST"])
def logout():
    session.pop("user_id", None)
    return jsonify({"message": "logged out"})


@main_bp.route("/me")
def me():
    user_id = session.get("user_id")
    if not user_id:
        return jsonify({"error": "not authenticated"}), 401

    user = User.query.get(user_id)
    if not user:
        return jsonify({"error": "not authenticated"}), 401

    return jsonify(serialize_user(user))


@main_bp.route("/entries", methods=["GET", "POST"])
def entries():
    user_id = session.get("user_id")
    if not user_id:
        return jsonify({"error": "not authenticated"}), 401

    if request.method == "POST":
        data = request.get_json(silent=True) or {}
        title = data.get("title")
        content = data.get("content")
        mood = data.get("mood")
        category = data.get("category")

        if not title or not content or not mood or not category:
            return jsonify({"error": "title, content, mood, and category are required"}), 400

        entry = JournalEntry(title=title, content=content, mood=mood, category=category, user_id=user_id)
        db.session.add(entry)
        db.session.commit()
        return jsonify(serialize_entry(entry)), 201

    page = request.args.get("page", 1, type=int)
    per_page = request.args.get("per_page", 10, type=int)

    query = JournalEntry.query.filter_by(user_id=user_id).order_by(JournalEntry.created_at.desc())
    paginated = query.paginate(page=page, per_page=per_page, error_out=False)

    return jsonify({
        "page": page,
        "per_page": per_page,
        "total": paginated.total,
        "items": serialize_entries(paginated.items),
    })


@main_bp.route("/entries/<int:entry_id>", methods=["GET", "PATCH", "DELETE"])
def entry_detail(entry_id):
    user_id = session.get("user_id")
    if not user_id:
        return jsonify({"error": "not authenticated"}), 401

    entry = JournalEntry.query.filter_by(id=entry_id, user_id=user_id).first()
    if not entry:
        return jsonify({"error": "entry not found"}), 404

    if request.method == "GET":
        return jsonify(serialize_entry(entry))

    if request.method == "PATCH":
        data = request.get_json(silent=True) or {}
        for field in ["title", "content", "mood", "category"]:
            if field in data:
                setattr(entry, field, data[field])
        db.session.commit()
        return jsonify(serialize_entry(entry))

    db.session.delete(entry)
    db.session.commit()
    return jsonify({"message": "entry deleted"})
