import os

from dotenv import load_dotenv
from flask import Flask

from .db import close_db
from .orders import bp


def create_app(test_config=None):
    load_dotenv()
    app = Flask(__name__)
    app.config.from_mapping(
        SECRET_KEY=os.getenv("FLASK_SECRET_KEY", "dev-only-secret"),
        MYSQL_HOST=os.getenv("MYSQL_HOST", "127.0.0.1"),
        MYSQL_PORT=int(os.getenv("MYSQL_PORT", "3306")),
        MYSQL_USER=os.getenv("MYSQL_USER", "root"),
        MYSQL_PASSWORD=os.getenv("MYSQL_PASSWORD", ""),
        MYSQL_DATABASE=os.getenv("MYSQL_DATABASE", "campus_runner"),
        DEFAULT_USER_ID=int(os.getenv("DEFAULT_USER_ID", "1")),
        DEFAULT_RUNNER_ID=int(os.getenv("DEFAULT_RUNNER_ID", "2")),
    )
    if test_config:
        app.config.update(test_config)

    app.teardown_appcontext(close_db)
    app.register_blueprint(bp)
    return app

