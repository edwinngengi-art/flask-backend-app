from flask import Flask

from .config import Config
from .extensions import bcrypt, db, migrate
from .models import JournalEntry, User
from .routes import main_bp


def create_app(config_override=None):
    app = Flask(__name__)
    app.config.from_object(Config)

    if config_override:
        app.config.update(config_override)

    db.init_app(app)
    bcrypt.init_app(app)
    migrate.init_app(app, db)

    app.register_blueprint(main_bp)

    with app.app_context():
        db.create_all()

    return app
