"""
Patients CRUD Blueprint.
Supports searching/filtering, registration, profile view (history), editing, and safe deletion.
"""

from flask import Blueprint, flash, redirect, render_template, request, url_for
from mysql.connector import Error
from db import execute_query, friendly_db_error, query_all, query_one
from validators import validate_dob, validate_email, validate_phone

patients_bp = Blueprint("patients", __name__)

GENDERS = ("Male", "Female", "Other")
BLOOD_GROUPS = ("A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-")


def _extract_patient_form(form):
    """Validate and normalize patient form fields."""
    errors = []
    full_name = (form.get("full_name") or "").strip()
    gender = (form.get("gender") or "").strip()
    blood_group = (form.get("blood_group") or "").strip()
    address = (form.get("address") or "").strip()

    if len(full_name) < 2:
        errors.append("Full name must be at least 2 characters.")
    if gender not in GENDERS:
        errors.append("Please select a valid gender.")
    if blood_group not in BLOOD_GROUPS:
        errors.append("Please select a valid blood group.")
    if len(address) < 5:
        errors.append("Please enter a complete Bengaluru/local address.")

    dob, err = validate_dob(form.get("dob"))
    if err:
        errors.append(err)

    phone, err = validate_phone(form.get("phone"), label="Patient phone")
    if err:
        errors.append(err)

    emergency_contact, err = validate_phone(form.get("emergency_contact"), label="Emergency contact")
    if err:
        errors.append(err)

    email, err = validate_email(form.get("email"), required=False)
    if err:
        errors.append(err)

    data = {
        "full_name": full_name,
        "gender": gender,
        "dob": dob.isoformat() if dob else (form.get("dob") or ""),
        "blood_group": blood_group,
        "phone": phone or (form.get("phone") or "").strip(),
        "email": email,
        "address": address,
        "emergency_contact": emergency_contact or (form.get("emergency_contact") or "").strip(),
    }
    return data, errors


@patients_bp.route("/")
def list_patients():
    """List patients with optional search by name/phone/address and blood group filter."""
    q = (request.args.get("q") or "").strip()
    blood_group = (request.args.get("blood_group") or "").strip()

    sql = """
        SELECT
            p.*,
            TIMESTAMPDIFF(YEAR, p.dob, CURDATE()) AS age_years
        FROM patient p
        WHERE 1=1
    """
    params = []

    if q:
        sql += " AND (p.full_name LIKE %s OR p.phone LIKE %s OR p.address LIKE %s)"
        like_q = f"%{q}%"
        params.extend([like_q, like_q, like_q])
    if blood_group:
        sql += " AND p.blood_group = %s"
        params.append(blood_group)

    sql += " ORDER BY p.patient_id DESC"
    patients = query_all(sql, tuple(params))
    return render_template(
        "patients/list.html",
        patients=patients,
        q=q,
        blood_group=blood_group,
        blood_groups=BLOOD_GROUPS,
    )


@patients_bp.route("/add", methods=["GET", "POST"])
def add_patient():
    """Register a new patient."""
    if request.method == "POST":
        data, errors = _extract_patient_form(request.form)
        if errors:
            for msg in errors:
                flash(msg, "danger")
            return render_template(
                "patients/form.html",
                mode="add",
                patient=data,
                genders=GENDERS,
                blood_groups=BLOOD_GROUPS,
            )

        sql = """
            INSERT INTO patient (full_name, gender, dob, blood_group, phone, email, address, emergency_contact)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """
        try:
            new_id = execute_query(
                sql,
                (
                    data["full_name"],
                    data["gender"],
                    data["dob"],
                    data["blood_group"],
                    data["phone"],
                    data["email"],
                    data["address"],
                    data["emergency_contact"],
                ),
            )
            flash(f"Patient '{data['full_name']}' registered successfully (ID #{new_id}).", "success")
            return redirect(url_for("patients.list_patients"))
        except Error as err:
            flash(friendly_db_error(err), "danger")
            return render_template(
                "patients/form.html",
                mode="add",
                patient=data,
                genders=GENDERS,
                blood_groups=BLOOD_GROUPS,
            )

    return render_template(
        "patients/form.html",
        mode="add",
        patient={},
        genders=GENDERS,
        blood_groups=BLOOD_GROUPS,
    )


@patients_bp.route("/<int:patient_id>")
def view_patient(patient_id):
    """Display complete patient profile with appointments, admissions, records, labs & bills."""
    patient = query_one(
        """
        SELECT p.*, TIMESTAMPDIFF(YEAR, p.dob, CURDATE()) AS age_years
        FROM patient p
        WHERE p.patient_id = %s
        """,
        (patient_id,),
    )
    if not patient:
        flash("Patient not found.", "warning")
        return redirect(url_for("patients.list_patients"))

    appointments = query_all(
        """
        SELECT a.*, doc.full_name AS doctor_name, d.dept_name
        FROM appointment a
        INNER JOIN doctor doc ON a.doctor_id = doc.doctor_id
        INNER JOIN department d ON doc.dept_id = d.dept_id
        WHERE a.patient_id = %s
        ORDER BY a.appointment_date DESC, a.time_slot DESC
        """,
        (patient_id,),
    )
    admissions = query_all(
        """
        SELECT adm.*, doc.full_name AS doctor_name, r.room_number, r.room_type
        FROM admission adm
        INNER JOIN doctor doc ON adm.doctor_id = doc.doctor_id
        INNER JOIN room r ON adm.room_id = r.room_id
        WHERE adm.patient_id = %s
        ORDER BY adm.admit_date DESC
        """,
        (patient_id,),
    )
    records = query_all(
        """
        SELECT mr.*, doc.full_name AS doctor_name
        FROM medical_record mr
        INNER JOIN doctor doc ON mr.doctor_id = doc.doctor_id
        WHERE mr.patient_id = %s
        ORDER BY mr.visit_date DESC
        """,
        (patient_id,),
    )
    lab_tests = query_all(
        """
        SELECT plt.*, lt.test_name, lt.normal_range, lt.test_cost, doc.full_name AS doctor_name
        FROM patient_lab_test plt
        INNER JOIN lab_test lt ON plt.test_id = lt.test_id
        INNER JOIN doctor doc ON plt.doctor_id = doc.doctor_id
        WHERE plt.patient_id = %s
        ORDER BY plt.ordered_date DESC
        """,
        (patient_id,),
    )
    billing_summary = query_one(
        "SELECT * FROM vw_patient_billing_summary WHERE patient_id = %s",
        (patient_id,),
    )
    bills = query_all(
        "SELECT * FROM bill WHERE patient_id = %s ORDER BY bill_date DESC",
        (patient_id,),
    )

    return render_template(
        "patients/detail.html",
        patient=patient,
        appointments=appointments,
        admissions=admissions,
        records=records,
        lab_tests=lab_tests,
        billing_summary=billing_summary,
        bills=bills,
    )


@patients_bp.route("/<int:patient_id>/edit", methods=["GET", "POST"])
def edit_patient(patient_id):
    """Edit an existing patient's details."""
    existing = query_one("SELECT * FROM patient WHERE patient_id = %s", (patient_id,))
    if not existing:
        flash("Patient not found.", "warning")
        return redirect(url_for("patients.list_patients"))

    if request.method == "POST":
        data, errors = _extract_patient_form(request.form)
        data["patient_id"] = patient_id
        if errors:
            for msg in errors:
                flash(msg, "danger")
            return render_template(
                "patients/form.html",
                mode="edit",
                patient=data,
                genders=GENDERS,
                blood_groups=BLOOD_GROUPS,
            )

        sql = """
            UPDATE patient
            SET full_name = %s, gender = %s, dob = %s, blood_group = %s,
                phone = %s, email = %s, address = %s, emergency_contact = %s
            WHERE patient_id = %s
        """
        try:
            execute_query(
                sql,
                (
                    data["full_name"],
                    data["gender"],
                    data["dob"],
                    data["blood_group"],
                    data["phone"],
                    data["email"],
                    data["address"],
                    data["emergency_contact"],
                    patient_id,
                ),
            )
            flash("Patient details updated successfully.", "success")
            return redirect(url_for("patients.view_patient", patient_id=patient_id))
        except Error as err:
            flash(friendly_db_error(err), "danger")
            return render_template(
                "patients/form.html",
                mode="edit",
                patient=data,
                genders=GENDERS,
                blood_groups=BLOOD_GROUPS,
            )

    if existing.get("dob"):
        existing["dob"] = existing["dob"].isoformat()
    return render_template(
        "patients/form.html",
        mode="edit",
        patient=existing,
        genders=GENDERS,
        blood_groups=BLOOD_GROUPS,
    )


@patients_bp.route("/<int:patient_id>/delete", methods=["POST"])
def delete_patient(patient_id):
    """Delete a patient, gracefully handling foreign-key constraint errors."""
    try:
        affected = execute_query("DELETE FROM patient WHERE patient_id = %s", (patient_id,))
        if affected:
            flash("Patient record deleted.", "success")
        else:
            flash("Patient not found.", "warning")
    except Error as err:
        flash(friendly_db_error(err), "danger")
    return redirect(url_for("patients.list_patients"))
