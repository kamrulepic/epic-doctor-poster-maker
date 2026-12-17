
import os
from flask import Flask, render_template
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import text

db = SQLAlchemy()


class Doctor(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    doctor_name = db.Column(db.String(200), nullable=False)
    degree = db.Column(db.String(300))
    specialist = db.Column(db.String(200))
    designation = db.Column(db.String(200))

    hospital_name = db.Column(db.String(250))
    chamber_address = db.Column(db.Text)

    mobile = db.Column(db.String(30))
    email = db.Column(db.String(150))

    profile_image = db.Column(db.String(500))

    is_active = db.Column(db.Boolean, default=True)

    created_at = db.Column(
        db.DateTime,
        server_default=db.func.now()
    )


def create_app():
    app = Flask(__name__)

    database_url = os.environ.get("DATABASE_URL")

    if database_url:
        if database_url.startswith("postgres://"):
            database_url = database_url.replace(
                "postgres://",
                "postgresql+psycopg://",
                1
            )
        elif database_url.startswith("postgresql://"):
            database_url = database_url.replace(
                "postgresql://",
                "postgresql+psycopg://",
                1
            )

    app.config["SQLALCHEMY_DATABASE_URI"] = (
        database_url or "sqlite:///epic_poster.db"
    )

    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    app.config["SECRET_KEY"] = os.environ.get(
        "SECRET_KEY",
        "change-this-secret-key"
    )

    db.init_app(app)

    @app.route("/")
    def home():
        return render_template("index.html")

    @app.route("/health")
    def health():
        return {"status": "healthy"}

    @app.route("/db-check")
    def db_check():
        try:
            with db.engine.connect() as connection:
                connection.execute(text("SELECT 1"))

            return {
                "status": "success",
                "database": "connected"
            }

        except Exception:
            app.logger.exception("Database connection failed")

            return {
                "status": "error",
                "message": "Database connection failed. Check server logs."
            }, 500

    return app


app = create_app()


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
