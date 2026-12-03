"""Blueprint registration package for the Hospital Management System."""

from routes.dashboard import dashboard_bp
from routes.patients import patients_bp
from routes.doctors import doctors_bp
from routes.departments import departments_bp
from routes.appointments import appointments_bp
from routes.admissions import admissions_bp
from routes.medicines import medicines_bp
from routes.billing import billing_bp
from routes.rooms_staff import rooms_staff_bp


def register_blueprints(app):
    """Register all feature blueprints onto the Flask application."""
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(patients_bp, url_prefix="/patients")
    app.register_blueprint(doctors_bp, url_prefix="/doctors")
    app.register_blueprint(departments_bp, url_prefix="/departments")
    app.register_blueprint(appointments_bp, url_prefix="/appointments")
    app.register_blueprint(admissions_bp, url_prefix="/admissions")
    app.register_blueprint(medicines_bp, url_prefix="/medicines")
    app.register_blueprint(billing_bp, url_prefix="/billing")
    app.register_blueprint(rooms_staff_bp)
