"""
Doctors CRUD Blueprint.
Supports search by name/specialization, department filter, supervisor linking, and safe deletion.
"""

from flask import Blueprint, flash, redirect, render_template, request, url_for
from mysql.connector import Error
from db import execute_query, friendly_db_error, query_all, query_one
from validators import parse_non_negative_float, parse_non_negative_int, validate_email, validate_phone

doctors_bp = Blueprint("doctors", __name__)


def _extract_doctor_form(form):
    """Validate and normalize doctor form input."""
    errors = []
    full_name = (form.get("full_name") or "").strip()
    specialization = (form.get("specialization") or "").strip()
    qualification = (form.get("qualification") or "").strip()
    dept_id = form.get("dept_id")
    supervisor_id = form.get("supervisor_id") or None
    is_active = 1 if form.get("is_active") == "1" else 0

    if len(full_name) < 3:
        errors.append("Doctor name must be at least 3 characters.")
    if not specialization:
        errors.append("Specialization is required.")
    if not qualification:
        errors.append("Qualification is required.")
    if not dept_id:
        errors.append("Department is required.")

    phone, err = validate_phone(form.get("phone"), label="Doctor phone")
    if err:
        errors.append(err)

    email, err = validate_email(form.get("email"), required=True)
    if err:
        errors.append(err)

    fee, err = parse_non_negative_float(form.get("consultation_fee"), label="Consultation fee", allow_zero=True)
    if err:
        errors.append(err)

    exp, err = parse_non_negative_int(form.get("experience_years"), label="Experience years", allow_zero=True)
    if err:
        errors.append(err)

    data = {
        "full_name": full_name,
        "specialization": specialization,
        "dept_id": int(dept_id) if dept_id and str(dept_id).isdigit() else None,
        "qualification": qualification,
        "phone": phone or (form.get("phone") or "").strip(),
        "email": email or (form.get("email") or "").strip(),
        "consultation_fee": fee if fee is not None else form.get("consultation_fee"),
        "experience_years": exp if exp is not None else form.get("experience_years"),
        "supervisor_id": int(supervisor_id) if supervisor_id and str(supervisor_id).isdigit() else None,
        "is_active": is_active,
    }
    return data, errors


@doctors_bp.route("/")
def list_doctors():
    """List doctors with search by name/specialization and department filter."""
    q = (request.args.get("q") or "").strip()
    dept_id = (request.args.get("dept_id") or "").strip()

    sql = """
        SELECT
            doc.*,
            d.dept_name,
            sup.full_name AS supervisor_name
        FROM doctor doc
        INNER JOIN department d ON doc.dept_id = d.dept_id
        LEFT JOIN doctor sup ON doc.supervisor_id = sup.doctor_id
        WHERE 1=1
    """
    params = []
    if q:
        sql += " AND (doc.full_name LIKE %s OR doc.specialization LIKE %s)"
        params.extend([f"%{q}%", f"%{q}%"])
    if dept_id and dept_id.isdigit():
        sql += " AND doc.dept_id = %s"
        params.append(int(dept_id))

    sql += " ORDER BY d.dept_name, doc.full_name"
    doctors = query_all(sql, tuple(params))
    departments = query_all("SELECT dept_id, dept_name FROM department ORDER BY dept_name")
    return render_template("doctors/list.html", doctors=doctors, departments=departments, q=q, dept_id=dept_id)


@doctors_bp.route("/add", methods=["GET", "POST"])
def add_doctor():
    """Add a new doctor."""
    departments = query_all("SELECT dept_id, dept_name FROM department ORDER BY dept_name")
    supervisors = query_all("SELECT doctor_id, full_name FROM doctor ORDER BY full_name")

    if request.method == "POST":
        data, errors = _extract_doctor_form(request.form)
        if errors:
            for msg in errors:
                flash(msg, "danger")
            return render_template(
                "doctors/form.html",
                mode="add",
                doctor=data,
                departments=departments,
                supervisors=supervisors,
            )

        sql = """
            INSERT INTO doctor (
                full_name, specialization, dept_id, qualification,
                phone, email, consultation_fee, experience_years, supervisor_id, is_active
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        try:
            execute_query(
                sql,
                (
                    data["full_name"],
                    data["specialization"],
                    data["dept_id"],
                    data["qualification"],
                    data["phone"],
                    data["email"],
                    data["consultation_fee"],
                    data["experience_years"],
                    data["supervisor_id"],
                    data["is_active"],
                ),
            )
            flash(f"Doctor '{data['full_name']}' added successfully.", "success")
            return redirect(url_for("doctors.list_doctors"))
        except Error as err:
            flash(friendly_db_error(err), "danger")
            return render_template(
                "doctors/form.html",
                mode="add",
                doctor=data,
                departments=departments,
                supervisors=supervisors,
            )

    return render_template(
        "doctors/form.html",
        mode="add",
        doctor={"is_active": 1, "experience_years": 0},
        departments=departments,
        supervisors=supervisors,
    )


@doctors_bp.route("/<int:doctor_id>/edit", methods=["GET", "POST"])
def edit_doctor(doctor_id):
    """Update an existing doctor's profile."""
    existing = query_one("SELECT * FROM doctor WHERE doctor_id = %s", (doctor_id,))
    if not existing:
        flash("Doctor not found.", "warning")
        return redirect(url_for("doctors.list_doctors"))

    departments = query_all("SELECT dept_id, dept_name FROM department ORDER BY dept_name")
    supervisors = query_all(
        "SELECT doctor_id, full_name FROM doctor WHERE doctor_id <> %s ORDER BY full_name",
        (doctor_id,),
    )

    if request.method == "POST":
        data, errors = _extract_doctor_form(request.form)
        data["doctor_id"] = doctor_id
        if errors:
            for msg in errors:
                flash(msg, "danger")
            return render_template(
                "doctors/form.html",
                mode="edit",
                doctor=data,
                departments=departments,
                supervisors=supervisors,
            )

        sql = """
            UPDATE doctor
            SET full_name = %s, specialization = %s, dept_id = %s, qualification = %s,
                phone = %s, email = %s, consultation_fee = %s, experience_years = %s,
                supervisor_id = %s, is_active = %s
            WHERE doctor_id = %s
        """
        try:
            execute_query(
                sql,
                (
                    data["full_name"],
                    data["specialization"],
                    data["dept_id"],
                    data["qualification"],
                    data["phone"],
                    data["email"],
                    data["consultation_fee"],
                    data["experience_years"],
                    data["supervisor_id"],
                    data["is_active"],
                    doctor_id,
                ),
            )
            flash("Doctor details updated.", "success")
            return redirect(url_for("doctors.list_doctors"))
        except Error as err:
            flash(friendly_db_error(err), "danger")
            return render_template(
                "doctors/form.html",
                mode="edit",
                doctor=data,
                departments=departments,
                supervisors=supervisors,
            )

    return render_template(
        "doctors/form.html",
        mode="edit",
        doctor=existing,
        departments=departments,
        supervisors=supervisors,
    )


@doctors_bp.route("/<int:doctor_id>/delete", methods=["POST"])
def delete_doctor(doctor_id):
    """Delete a doctor with graceful foreign-key error handling."""
    try:
        affected = execute_query("DELETE FROM doctor WHERE doctor_id = %s", (doctor_id,))
        flash("Doctor removed." if affected else "Doctor not found.", "success" if affected else "warning")
    except Error as err:
        flash(friendly_db_error(err), "danger")
    return redirect(url_for("doctors.list_doctors"))
