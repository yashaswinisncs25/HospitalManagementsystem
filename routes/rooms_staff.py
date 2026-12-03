"""
Rooms/Beds, Staff, and Lab Tests Management Blueprint.
Provides operational views and quick creation/status updates for supporting entities.
"""

from flask import Blueprint, flash, redirect, render_template, request, url_for
from mysql.connector import Error
from db import execute_query, friendly_db_error, query_all
from validators import parse_date, parse_non_negative_float, validate_phone

rooms_staff_bp = Blueprint("rooms_staff", __name__)

ROOM_TYPES = ("General Ward", "Semi-Private", "Private", "ICU", "NICU")
ROOM_STATUSES = ("Available", "Occupied", "Maintenance")
STAFF_ROLES = ("Nurse", "Receptionist", "Lab Technician", "Pharmacist", "Admin")
SHIFTS = ("Morning", "Evening", "Night")


@rooms_staff_bp.route("/rooms", methods=["GET", "POST"])
def list_rooms():
    """List rooms/beds with occupancy overview and allow adding a new room."""
    if request.method == "POST":
        room_number = (request.form.get("room_number") or "").strip().upper()
        room_type = (request.form.get("room_type") or "").strip()
        dept_id = request.form.get("dept_id")
        daily_charge, err = parse_non_negative_float(request.form.get("daily_charge"), "Daily charge")

        if not room_number or room_type not in ROOM_TYPES or not dept_id or err:
            flash(err or "Please fill in valid room details.", "danger")
        else:
            try:
                execute_query(
                    "INSERT INTO room (room_number, room_type, dept_id, daily_charge, status) VALUES (%s, %s, %s, %s, 'Available')",
                    (room_number, room_type, int(dept_id), daily_charge),
                )
                flash(f"Room '{room_number}' added.", "success")
            except Error as err_obj:
                flash(friendly_db_error(err_obj), "danger")
        return redirect(url_for("rooms_staff.list_rooms"))

    rooms = query_all(
        """
        SELECT r.*, d.dept_name
        FROM room r
        INNER JOIN department d ON r.dept_id = d.dept_id
        ORDER BY r.room_number
        """
    )
    occupancy = query_all("SELECT * FROM vw_bed_occupancy")
    departments = query_all("SELECT dept_id, dept_name FROM department ORDER BY dept_name")
    return render_template(
        "rooms/list.html",
        rooms=rooms,
        occupancy=occupancy,
        departments=departments,
        room_types=ROOM_TYPES,
        room_statuses=ROOM_STATUSES,
    )


@rooms_staff_bp.route("/rooms/<int:room_id>/status", methods=["POST"])
def update_room_status(room_id):
    """Toggle room status between Available and Maintenance (Occupied is managed by Admissions)."""
    new_status = (request.form.get("status") or "").strip()
    if new_status not in ("Available", "Maintenance"):
        flash("Only Available/Maintenance status can be set manually.", "warning")
        return redirect(url_for("rooms_staff.list_rooms"))
    try:
        execute_query("UPDATE room SET status = %s WHERE room_id = %s", (new_status, room_id))
        flash("Room status updated.", "success")
    except Error as err:
        flash(friendly_db_error(err), "danger")
    return redirect(url_for("rooms_staff.list_rooms"))


@rooms_staff_bp.route("/staff", methods=["GET", "POST"])
def list_staff():
    """List hospital staff and allow adding a staff member."""
    if request.method == "POST":
        full_name = (request.form.get("full_name") or "").strip()
        role = (request.form.get("role") or "").strip()
        dept_id = request.form.get("dept_id") or None
        shift = (request.form.get("shift") or "Morning").strip()
        phone, p_err = validate_phone(request.form.get("phone"), "Staff phone")
        salary, s_err = parse_non_negative_float(request.form.get("salary"), "Salary", allow_zero=False)
        joined_date, d_err = parse_date(request.form.get("joined_date"), "Joined date")

        errors = [e for e in (p_err, s_err, d_err) if e]
        if len(full_name) < 2:
            errors.append("Staff name is required.")
        if role not in STAFF_ROLES:
            errors.append("Invalid staff role.")
        if shift not in SHIFTS:
            errors.append("Invalid shift.")

        if errors:
            for msg in errors:
                flash(msg, "danger")
        else:
            try:
                execute_query(
                    """
                    INSERT INTO staff (full_name, role, dept_id, phone, shift, salary, joined_date)
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                    """,
                    (
                        full_name,
                        role,
                        int(dept_id) if dept_id and str(dept_id).isdigit() else None,
                        phone,
                        shift,
                        salary,
                        joined_date.isoformat(),
                    ),
                )
                flash(f"Staff member '{full_name}' added.", "success")
            except Error as err:
                flash(friendly_db_error(err), "danger")
        return redirect(url_for("rooms_staff.list_staff"))

    staff_list = query_all(
        """
        SELECT s.*, COALESCE(d.dept_name, 'Hospital-Wide') AS dept_name
        FROM staff s
        LEFT JOIN department d ON s.dept_id = d.dept_id
        ORDER BY s.role, s.full_name
        """
    )
    departments = query_all("SELECT dept_id, dept_name FROM department ORDER BY dept_name")
    return render_template(
        "staff/list.html",
        staff_list=staff_list,
        departments=departments,
        roles=STAFF_ROLES,
        shifts=SHIFTS,
    )


@rooms_staff_bp.route("/lab-tests", methods=["GET", "POST"])
def list_lab_tests():
    """List diagnostic lab tests catalog and allow adding a new test."""
    if request.method == "POST":
        test_name = (request.form.get("test_name") or "").strip()
        category = (request.form.get("category") or "").strip()
        normal_range = (request.form.get("normal_range") or "").strip()
        test_cost, err = parse_non_negative_float(request.form.get("test_cost"), "Test cost")

        if not test_name or not category or not normal_range or err:
            flash(err or "All lab test fields are required.", "danger")
        else:
            try:
                execute_query(
                    "INSERT INTO lab_test (test_name, category, normal_range, test_cost) VALUES (%s, %s, %s, %s)",
                    (test_name, category, normal_range, test_cost),
                )
                flash(f"Lab test '{test_name}' added.", "success")
            except Error as err_obj:
                flash(friendly_db_error(err_obj), "danger")
        return redirect(url_for("rooms_staff.list_lab_tests"))

    tests = query_all("SELECT * FROM lab_test ORDER BY category, test_name")
    recent_orders = query_all(
        """
        SELECT plt.*, lt.test_name, p.full_name AS patient_name, doc.full_name AS doctor_name
        FROM patient_lab_test plt
        INNER JOIN lab_test lt ON plt.test_id = lt.test_id
        INNER JOIN patient p ON plt.patient_id = p.patient_id
        INNER JOIN doctor doc ON plt.doctor_id = doc.doctor_id
        ORDER BY plt.ordered_date DESC, plt.patient_test_id DESC
        LIMIT 20
        """
    )
    return render_template("lab_tests/list.html", tests=tests, recent_orders=recent_orders)
