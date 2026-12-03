"""
Appointments CRUD Blueprint.
Includes double-booking prevention (same doctor + date + time_slot) and multi-criteria filtering.
"""

from flask import Blueprint, flash, redirect, render_template, request, url_for
from mysql.connector import Error
from db import execute_query, friendly_db_error, query_all, query_one
from validators import parse_date

appointments_bp = Blueprint("appointments", __name__)

TIME_SLOTS = (
    "09:00 AM", "09:30 AM", "10:00 AM", "10:30 AM",
    "11:00 AM", "11:30 AM", "12:00 PM", "12:30 PM",
    "02:00 PM", "02:30 PM", "03:00 PM", "03:30 PM",
    "04:00 PM", "04:30 PM", "05:00 PM",
)
APPT_STATUSES = ("Scheduled", "Completed", "Cancelled", "No-Show")


def _get_form_lookups():
    """Fetch dropdown lists for patient, doctor, and receptionist staff."""
    patients = query_all("SELECT patient_id, full_name, phone FROM patient ORDER BY full_name")
    doctors = query_all(
        """
        SELECT doc.doctor_id, doc.full_name, d.dept_name
        FROM doctor doc
        INNER JOIN department d ON doc.dept_id = d.dept_id
        WHERE doc.is_active = 1
        ORDER BY doc.full_name
        """
    )
    staff_list = query_all(
        "SELECT staff_id, full_name, role FROM staff WHERE role IN ('Receptionist', 'Admin') ORDER BY full_name"
    )
    return patients, doctors, staff_list


def _has_double_booking(doctor_id, appt_date, time_slot, exclude_appt_id=None):
    """
    Check if a doctor already has a non-cancelled appointment at the same date and time slot.
    Returns True if a conflict exists.
    """
    sql = """
        SELECT appointment_id
        FROM appointment
        WHERE doctor_id = %s
          AND appointment_date = %s
          AND time_slot = %s
          AND status <> 'Cancelled'
    """
    params = [doctor_id, appt_date, time_slot]
    if exclude_appt_id is not None:
        sql += " AND appointment_id <> %s"
        params.append(exclude_appt_id)
    return query_one(sql, tuple(params)) is not None


@appointments_bp.route("/")
def list_appointments():
    """List appointments with search by patient/doctor and filter by department, date, or status."""
    q = (request.args.get("q") or "").strip()
    dept_id = (request.args.get("dept_id") or "").strip()
    filter_date = (request.args.get("date") or "").strip()
    status = (request.args.get("status") or "").strip()

    sql = """
        SELECT
            a.*,
            p.full_name AS patient_name,
            p.phone AS patient_phone,
            doc.full_name AS doctor_name,
            d.dept_name,
            s.full_name AS booked_by_name
        FROM appointment a
        INNER JOIN patient p ON a.patient_id = p.patient_id
        INNER JOIN doctor doc ON a.doctor_id = doc.doctor_id
        INNER JOIN department d ON doc.dept_id = d.dept_id
        LEFT JOIN staff s ON a.booked_by_staff_id = s.staff_id
        WHERE 1=1
    """
    params = []

    if q:
        sql += " AND (p.full_name LIKE %s OR doc.full_name LIKE %s OR a.reason LIKE %s)"
        like_q = f"%{q}%"
        params.extend([like_q, like_q, like_q])
    if dept_id and dept_id.isdigit():
        sql += " AND doc.dept_id = %s"
        params.append(int(dept_id))
    if filter_date:
        sql += " AND a.appointment_date = %s"
        params.append(filter_date)
    if status in APPT_STATUSES:
        sql += " AND a.status = %s"
        params.append(status)

    sql += " ORDER BY a.appointment_date DESC, a.time_slot ASC"
    appointments = query_all(sql, tuple(params))
    departments = query_all("SELECT dept_id, dept_name FROM department ORDER BY dept_name")

    return render_template(
        "appointments/list.html",
        appointments=appointments,
        departments=departments,
        statuses=APPT_STATUSES,
        q=q,
        dept_id=dept_id,
        filter_date=filter_date,
        status=status,
    )


@appointments_bp.route("/add", methods=["GET", "POST"])
def add_appointment():
    """Book a new appointment while preventing doctor time-slot double-booking."""
    patients, doctors, staff_list = _get_form_lookups()

    if request.method == "POST":
        patient_id = request.form.get("patient_id")
        doctor_id = request.form.get("doctor_id")
        booked_by_staff_id = request.form.get("booked_by_staff_id") or None
        time_slot = (request.form.get("time_slot") or "").strip()
        reason = (request.form.get("reason") or "").strip()
        status = (request.form.get("status") or "Scheduled").strip()

        appt_date, date_err = parse_date(request.form.get("appointment_date"), label="Appointment date")

        errors = []
        if not patient_id or not str(patient_id).isdigit():
            errors.append("Please select a patient.")
        if not doctor_id or not str(doctor_id).isdigit():
            errors.append("Please select a doctor.")
        if date_err:
            errors.append(date_err)
        if time_slot not in TIME_SLOTS:
            errors.append("Please select a valid time slot.")
        if len(reason) < 3:
            errors.append("Please enter a brief reason for the appointment.")
        if status not in APPT_STATUSES:
            errors.append("Invalid appointment status.")

        form_data = {
            "patient_id": int(patient_id) if patient_id and str(patient_id).isdigit() else None,
            "doctor_id": int(doctor_id) if doctor_id and str(doctor_id).isdigit() else None,
            "booked_by_staff_id": int(booked_by_staff_id) if booked_by_staff_id and str(booked_by_staff_id).isdigit() else None,
            "appointment_date": request.form.get("appointment_date") or "",
            "time_slot": time_slot,
            "reason": reason,
            "status": status,
        }

        if not errors and status != "Cancelled":
            if _has_double_booking(form_data["doctor_id"], appt_date.isoformat(), time_slot):
                errors.append(
                    f"Double-booking blocked: this doctor already has an active appointment on "
                    f"{appt_date.isoformat()} at {time_slot}."
                )

        if errors:
            for msg in errors:
                flash(msg, "danger")
            return render_template(
                "appointments/form.html",
                mode="add",
                appt=form_data,
                patients=patients,
                doctors=doctors,
                staff_list=staff_list,
                time_slots=TIME_SLOTS,
                statuses=APPT_STATUSES,
            )

        try:
            execute_query(
                """
                INSERT INTO appointment (
                    patient_id, doctor_id, booked_by_staff_id,
                    appointment_date, time_slot, reason, status
                ) VALUES (%s, %s, %s, %s, %s, %s, %s)
                """,
                (
                    form_data["patient_id"],
                    form_data["doctor_id"],
                    form_data["booked_by_staff_id"],
                    appt_date.isoformat(),
                    time_slot,
                    reason,
                    status,
                ),
            )
            flash("Appointment booked successfully.", "success")
            return redirect(url_for("appointments.list_appointments"))
        except Error as err:
            flash(friendly_db_error(err), "danger")
            return render_template(
                "appointments/form.html",
                mode="add",
                appt=form_data,
                patients=patients,
                doctors=doctors,
                staff_list=staff_list,
                time_slots=TIME_SLOTS,
                statuses=APPT_STATUSES,
            )

    return render_template(
        "appointments/form.html",
        mode="add",
        appt={"status": "Scheduled"},
        patients=patients,
        doctors=doctors,
        staff_list=staff_list,
        time_slots=TIME_SLOTS,
        statuses=APPT_STATUSES,
    )


@appointments_bp.route("/<int:appointment_id>/edit", methods=["GET", "POST"])
def edit_appointment(appointment_id):
    """Edit an appointment with double-booking check."""
    existing = query_one("SELECT * FROM appointment WHERE appointment_id = %s", (appointment_id,))
    if not existing:
        flash("Appointment not found.", "warning")
        return redirect(url_for("appointments.list_appointments"))

    patients, doctors, staff_list = _get_form_lookups()

    if request.method == "POST":
        patient_id = request.form.get("patient_id")
        doctor_id = request.form.get("doctor_id")
        booked_by_staff_id = request.form.get("booked_by_staff_id") or None
        time_slot = (request.form.get("time_slot") or "").strip()
        reason = (request.form.get("reason") or "").strip()
        status = (request.form.get("status") or "Scheduled").strip()
        appt_date, date_err = parse_date(request.form.get("appointment_date"), label="Appointment date")

        errors = []
        if not patient_id or not str(patient_id).isdigit():
            errors.append("Please select a patient.")
        if not doctor_id or not str(doctor_id).isdigit():
            errors.append("Please select a doctor.")
        if date_err:
            errors.append(date_err)
        if time_slot not in TIME_SLOTS:
            errors.append("Please select a valid time slot.")
        if len(reason) < 3:
            errors.append("Please enter a brief reason.")
        if status not in APPT_STATUSES:
            errors.append("Invalid status.")

        form_data = {
            "appointment_id": appointment_id,
            "patient_id": int(patient_id) if patient_id and str(patient_id).isdigit() else None,
            "doctor_id": int(doctor_id) if doctor_id and str(doctor_id).isdigit() else None,
            "booked_by_staff_id": int(booked_by_staff_id) if booked_by_staff_id and str(booked_by_staff_id).isdigit() else None,
            "appointment_date": request.form.get("appointment_date") or "",
            "time_slot": time_slot,
            "reason": reason,
            "status": status,
        }

        if not errors and status != "Cancelled":
            if _has_double_booking(form_data["doctor_id"], appt_date.isoformat(), time_slot, exclude_appt_id=appointment_id):
                errors.append(
                    f"Double-booking blocked: this doctor already has an active appointment on "
                    f"{appt_date.isoformat()} at {time_slot}."
                )

        if errors:
            for msg in errors:
                flash(msg, "danger")
            return render_template(
                "appointments/form.html",
                mode="edit",
                appt=form_data,
                patients=patients,
                doctors=doctors,
                staff_list=staff_list,
                time_slots=TIME_SLOTS,
                statuses=APPT_STATUSES,
            )

        try:
            execute_query(
                """
                UPDATE appointment
                SET patient_id = %s, doctor_id = %s, booked_by_staff_id = %s,
                    appointment_date = %s, time_slot = %s, reason = %s, status = %s
                WHERE appointment_id = %s
                """,
                (
                    form_data["patient_id"],
                    form_data["doctor_id"],
                    form_data["booked_by_staff_id"],
                    appt_date.isoformat(),
                    time_slot,
                    reason,
                    status,
                    appointment_id,
                ),
            )
            flash("Appointment updated successfully.", "success")
            return redirect(url_for("appointments.list_appointments"))
        except Error as err:
            flash(friendly_db_error(err), "danger")

    if existing.get("appointment_date"):
        existing["appointment_date"] = existing["appointment_date"].isoformat()
    return render_template(
        "appointments/form.html",
        mode="edit",
        appt=existing,
        patients=patients,
        doctors=doctors,
        staff_list=staff_list,
        time_slots=TIME_SLOTS,
        statuses=APPT_STATUSES,
    )


@appointments_bp.route("/<int:appointment_id>/delete", methods=["POST"])
def delete_appointment(appointment_id):
    """Delete an appointment."""
    try:
        affected = execute_query("DELETE FROM appointment WHERE appointment_id = %s", (appointment_id,))
        flash("Appointment deleted." if affected else "Appointment not found.", "success" if affected else "warning")
    except Error as err:
        flash(friendly_db_error(err), "danger")
    return redirect(url_for("appointments.list_appointments"))
