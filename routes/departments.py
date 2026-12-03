"""
Departments CRUD Blueprint.
"""

from flask import Blueprint, flash, redirect, render_template, request, url_for
from mysql.connector import Error
from db import execute_query, friendly_db_error, query_all, query_one
from validators import parse_non_negative_int

departments_bp = Blueprint("departments", __name__)


def _extract_department_form(form):
    """Validate department form data."""
    errors = []
    dept_name = (form.get("dept_name") or "").strip()
    phone_ext = (form.get("phone_ext") or "").strip()
    description = (form.get("description") or "").strip()

    if len(dept_name) < 2:
        errors.append("Department name must be at least 2 characters.")
    if not phone_ext:
        errors.append("Phone extension is required.")

    floor_number, err = parse_non_negative_int(form.get("floor_number"), label="Floor number", allow_zero=True)
    if err:
        errors.append(err)

    return {
        "dept_name": dept_name,
        "floor_number": floor_number if floor_number is not None else form.get("floor_number"),
        "phone_ext": phone_ext,
        "description": description or None,
    }, errors


@departments_bp.route("/")
def list_departments():
    """List all departments with doctor and room counts."""
    q = (request.args.get("q") or "").strip()
    sql = """
        SELECT
            d.*,
            COUNT(DISTINCT doc.doctor_id) AS doctor_count,
            COUNT(DISTINCT r.room_id) AS room_count
        FROM department d
        LEFT JOIN doctor doc ON d.dept_id = doc.dept_id
        LEFT JOIN room r ON d.dept_id = r.dept_id
        WHERE 1=1
    """
    params = []
    if q:
        sql += " AND (d.dept_name LIKE %s OR d.description LIKE %s)"
        params.extend([f"%{q}%", f"%{q}%"])
    sql += " GROUP BY d.dept_id ORDER BY d.floor_number, d.dept_name"

    departments = query_all(sql, tuple(params))
    return render_template("departments/list.html", departments=departments, q=q)


@departments_bp.route("/add", methods=["GET", "POST"])
def add_department():
    """Create a new hospital department."""
    if request.method == "POST":
        data, errors = _extract_department_form(request.form)
        if errors:
            for msg in errors:
                flash(msg, "danger")
            return render_template("departments/form.html", mode="add", dept=data)

        try:
            execute_query(
                "INSERT INTO department (dept_name, floor_number, phone_ext, description) VALUES (%s, %s, %s, %s)",
                (data["dept_name"], data["floor_number"], data["phone_ext"], data["description"]),
            )
            flash(f"Department '{data['dept_name']}' added.", "success")
            return redirect(url_for("departments.list_departments"))
        except Error as err:
            flash(friendly_db_error(err), "danger")
            return render_template("departments/form.html", mode="add", dept=data)

    return render_template("departments/form.html", mode="add", dept={"floor_number": 1})


@departments_bp.route("/<int:dept_id>/edit", methods=["GET", "POST"])
def edit_department(dept_id):
    """Edit an existing department."""
    existing = query_one("SELECT * FROM department WHERE dept_id = %s", (dept_id,))
    if not existing:
        flash("Department not found.", "warning")
        return redirect(url_for("departments.list_departments"))

    if request.method == "POST":
        data, errors = _extract_department_form(request.form)
        data["dept_id"] = dept_id
        if errors:
            for msg in errors:
                flash(msg, "danger")
            return render_template("departments/form.html", mode="edit", dept=data)

        try:
            execute_query(
                """
                UPDATE department
                SET dept_name = %s, floor_number = %s, phone_ext = %s, description = %s
                WHERE dept_id = %s
                """,
                (data["dept_name"], data["floor_number"], data["phone_ext"], data["description"], dept_id),
            )
            flash("Department updated successfully.", "success")
            return redirect(url_for("departments.list_departments"))
        except Error as err:
            flash(friendly_db_error(err), "danger")
            return render_template("departments/form.html", mode="edit", dept=data)

    return render_template("departments/form.html", mode="edit", dept=existing)


@departments_bp.route("/<int:dept_id>/delete", methods=["POST"])
def delete_department(dept_id):
    """Delete a department (blocked gracefully if doctors or rooms exist)."""
    try:
        affected = execute_query("DELETE FROM department WHERE dept_id = %s", (dept_id,))
        flash("Department deleted." if affected else "Department not found.", "success" if affected else "warning")
    except Error as err:
        flash(friendly_db_error(err), "danger")
    return redirect(url_for("departments.list_departments"))
