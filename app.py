"""
Hospital Management System (HMS) - Main Flask Application Entry Point
Tech Stack: Python Flask + MySQL (mysql-connector-python, raw SQL) + Bootstrap 5 + Chart.js
"""

from datetime import date
from flask import Flask, render_template
from config import Config
from routes import register_blueprints


def create_app():
    """Application factory creating and configuring the Flask app."""
    app = Flask(__name__)
    app.config.from_object(Config)

    # Register all modular route blueprints
    register_blueprints(app)

    @app.context_processor
    def inject_globals():
        """Make common helper values available in every Jinja template."""
        return {
            "today_iso": date.today().isoformat(),
            "hospital_name": "Bengaluru City General Hospital (HMS)",
        }

    @app.errorhandler(404)
    def page_not_found(error):
        return render_template("error.html", code=404, message="The requested page was not found."), 404

    @app.errorhandler(500)
    def internal_error(error):
        return render_template(
            "error.html",
            code=500,
            message="An internal server error occurred. Please verify your MySQL connection.",
        ), 500

    return app


app = create_app()


if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5000)
