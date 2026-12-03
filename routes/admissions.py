"""
Admissions CRUD Blueprint.
Manages admitting patients, automatic room/bed status updates, discharging patients,
and clinical workflows (diagnosis/medical records, prescriptions, and lab tests).
"""

from datetime import date
from flask import Blueprint, flash, redirect, render_template, request, url_for
from mysql.connector import Error
from db import db_transaction, execute_query, friendly_db_error, query_all, query_one
from validators import parse_date, parse_non_negative_float, parse_non_negative_int

admissions_bp = Blueprint("admissions", __name__)


def _get_admission_lookups(current_room_id=None):
    """Load patients, doctors, staff, and available rooms (plus current room on edit)."""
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
    staff_list = query_all("SELECT staff_id, full_name, role FROM staff ORDER BY full_name")
    if current_room_id:
        rooms = query_all(
            """
            SELECT r.*, d.dept_name
            FROM room r
            INNER JOIN department d ON r.dept_id = d.dept_id
            WHERE r.status = 'Available' OR r.room_id = %s
            ORDER BY r.room_number
            """,
            (current_room_id,),
        )
    else:
        rooms = query_all(
            """
            SELECT r.*, d.dept_name
            FROM room r
            INNER JOIN department d ON r.dept_id = d.dept_id
            WHERE r.status = 'Available'
            ORDER BY r.room_number
            """
        )
    return patients, doctors, staff_list, rooms


@admissions_bp.route("/")
def list_admissions():
    """List admissions with search by patient/doctor/room and filter by status or date."""
    q = (request.args.get("q") or "").strip()
    status = (request.args.get("status") or "").strip()
    admit_date = (request.args.get("admit_date") or "").strip()

    sql = """
        SELECT
            adm.*,
            p.full_name AS patient_name,
            p.phone AS patient_phone,
            doc.full_name AS doctor_name,
            d.dept_name,
            r.room_number,
            r.room_type,
            r.daily_charge,
            GREATEST(DATEDIFF(COALESCE(adm.discharge_date, CURDATE()), adm.admit_date), 1) AS stay_days
        FROM admission adm
        INNER JOIN patient p ON adm.patient_id = p.patient_id
        INNER JOIN doctor doc ON adm.doctor_id = doc.doctor_id
        INNER JOIN department d ON doc.dept_id = d.dept_id
        INNER JOIN room r ON adm.room_id = r.room_id
        WHERE 1=1
    """
    params = []
    if q:
        sql += " AND (p.full_name LIKE %s OR doc.full_name LIKE %s OR r.room_number LIKE %s)"
        like_q = f"%{q}%"
        params.extend([like_q, like_q, like_q])
    if status in ("Admitted", "Discharged"):
        sql += " AND adm.status = %s"
        params.append(status)
    if admit_date:
        sql += " AND adm.admit_date = %s"
        params.append(admit_date)

    sql += " ORDER BY adm.status = 'Admitted' DESC, adm.admit_date DESC, adm.admission_id DESC"
    admissions = query_all(sql, tuple(params))
    return render_template(
        "admissions/list.html",
        admissions=admissions,
        q=q,
        status=status,
        admit_date=admit_date,
    )


@admissions_bp.route("/add", methods=["GET", "POST"])
def add_admission():
    """Admit a patient and mark the selected bed/room as Occupied."""
    patients, doctors, staff_list, rooms = _get_admission_lookups()

    if request.method == "POST":
        patient_id = request.form.get("patient_id")
        doctor_id = request.form.get("doctor_id")
        room_id = request.form.get("room_id")
        staff_id = request.form.get("admitted_by_staff_id") or None
        reason = (request.form.get("admission_reason") or "").strip()
        admit_date, err = parse_date(request.form.get("admit_date"), label="Admit date")

        errors = []
        if not patient_id or not str(patient_id).isdigit():
            errors.append("Please select a patient.")
        if not doctor_id or not str(doctor_id).isdigit():
            errors.append("Please select an attending doctor.")
        if not room_id or not str(room_id).isdigit():
            errors.append("Please select an available room/bed.")
        if err:
            errors.append(err)
        if len(reason) < 3:
            errors.append("Please specify the admission reason.")

        form_data = {
            "patient_id": int(patient_id) if patient_id and str(patient_id).isdigit() else None,
            "doctor_id": int(doctor_id) if doctor_id and str(doctor_id).isdigit() else None,
            "room_id": int(room_id) if room_id and str(room_id).isdigit() else None,
            "admitted_by_staff_id": int(staff_id) if staff_id and str(staff_id).isdigit() else None,
            "admit_date": request.form.get("admit_date") or "",
            "admission_reason": reason,
        }

        if errors:
            for msg in errors:
                flash(msg, "danger")
            return render_template(
                "admissions/form.html",
                mode="add",
                adm=form_data,
                patients=patients,
                doctors=doctors,
                staff_list=staff_list,
                rooms=rooms,
            )

        try:
            with db_transaction() as (_, cursor):
                # Lock & verify room is still available
                cursor.execute("SELECT status FROM room WHERE room_id = %s FOR UPDATE", (form_data["room_id"],))
                room_row = cursor.fetchone()
                if not room_row or room_row["status"] != "Available":
                    raise ValueError("Selected room is no longer available. Please choose another bed.")

                cursor.execute(
                    """
                    INSERT INTO admission (
                        patient_id, doctor_id, room_id, admitted_by_staff_id,
                        admit_date, discharge_date, admission_reason, status
                    ) VALUES (%s, %s, %s, %s, %s, NULL, %s, 'Admitted')
                    """,
                    (
                        form_data["patient_id"],
                        form_data["doctor_id"],
                        form_data["room_id"],
                        form_data["admitted_by_staff_id"],
                        admit_date.isoformat(),
                        reason,
                    ),
                )
                new_adm_id = cursor.lastrowid
                # Ensure room status is Occupied (idempotent with DB trigger)
                cursor.execute("UPDATE room SET status = 'Occupied' WHERE room_id = %s", (form_data["room_id"],))

            flash(f"Patient admitted (Admission #{new_adm_id}) and bed marked Occupied.", "success")
            return redirect(url_for("admissions.view_admission", admission_id=new_adm_id))
        except (ValueError, Error) as err_obj:
            flash(friendly_db_error(err_obj) if isinstance(err_obj, Error) else str(err_obj), "danger")
            return render_template(
                "admissions/form.html",
                mode="add",
                adm=form_data,
                patients=patients,
                doctors=doctors,
                staff_list=staff_list,
                rooms=rooms,
            )

    return render_template(
        "admissions/form.html",
        mode="add",
        adm={"admit_date": date.today().isoformat()},
        patients=patients,
        doctors=doctors,
        staff_list=staff_list,
        rooms=rooms,
    )


@admissions_bp.route("/<int:admission_id>")
def view_admission(admission_id):
    """View admission details, discharge action, medical records, prescriptions & lab tests."""
    adm = query_one(
        """
        SELECT
            adm.*,
            p.full_name AS patient_name, p.phone AS patient_phone, p.blood_group,
            doc.full_name AS doctor_name, doc.consultation_fee, d.dept_name,
            r.room_number, r.room_type, r.daily_charge, r.status AS room_status,
            GREATEST(DATEDIFF(COALESCE(adm.discharge_date, CURDATE()), adm.admit_date), 1) AS stay_days
        FROM admission adm
        INNER JOIN patient p ON adm.patient_id = p.patient_id
        INNER JOIN doctor doc ON adm.doctor_id = doc.doctor_id
        INNER JOIN department d ON doc.dept_id = d.dept_id
        INNER JOIN room r ON adm.room_id = r.room_id
        WHERE adm.admission_id = %s
        """,
        (admission_id,),
    )
    if not adm:
        flash("Admission not found.", "warning")
        return redirect(url_for("admissions.list_admissions"))

    records = query_all(
        """
        SELECT mr.*, doc.full_name AS doctor_name
        FROM medical_record mr
        INNER JOIN doctor doc ON mr.doctor_id = doc.doctor_id
        WHERE mr.admission_id = %s
        ORDER BY mr.visit_date DESC, mr.record_id DESC
        """,
        (admission_id,),
    )
    prescriptions = query_all(
        """
        SELECT
            pr.prescription_id, pr.prescribed_date, pr.instructions,
            m.medicine_name, pm.dosage, pm.duration_days, pm.quantity,
            (pm.quantity * m.unit_price) AS line_cost
        FROM prescription pr
        INNER JOIN medical_record mr ON pr.record_id = mr.record_id
        INNER JOIN prescription_medicine pm ON pr.prescription_id = pm.prescription_id
        INNER JOIN medicine m ON pm.medicine_id = m.medicine_id
        WHERE mr.admission_id = %s
        ORDER BY pr.prescribed_date DESC
        """,
        (admission_id,),
    )
    lab_tests = query_all(
        """
        SELECT plt.*, lt.test_name, lt.normal_range, lt.test_cost
        FROM patient_lab_test plt
        INNER JOIN lab_test lt ON plt.test_id = lt.test_id
        WHERE plt.admission_id = %s
        ORDER BY plt.ordered_date DESC
        """,
        (admission_id,),
    )
    linked_bill = query_one("SELECT * FROM bill WHERE admission_id = %s ORDER BY bill_id DESC LIMIT 1", (admission_id,))
    all_medicines = query_all("SELECT medicine_id, medicine_name, unit_price, stock_qty FROM medicine ORDER BY medicine_name")
    all_lab_tests = query_all("SELECT test_id, test_name, test_cost FROM lab_test ORDER BY test_name")

    return render_template(
        "admissions/detail.html",
        adm=adm,
        records=records,
        prescriptions=prescriptions,
        lab_tests=lab_tests,
        linked_bill=linked_bill,
        all_medicines=all_medicines,
        all_lab_tests=all_lab_tests,
    )


@admissions_bp.route("/<int:admission_id>/discharge", methods=["POST"])
def discharge_patient(admission_id):
    """Discharge an admitted patient, free the bed, and optionally generate a bill."""
    adm = query_one("SELECT * FROM admission WHERE admission_id = %s", (admission_id,))
    if not adm:
        flash("Admission not found.", "warning")
        return redirect(url_for("admissions.list_admissions"))
    if adm["status"] == "Discharged":
        flash("Patient is already discharged.", "info")
        return redirect(url_for("admissions.view_admission", admission_id=admission_id))

    discharge_date, err = parse_date(request.form.get("discharge_date") or date.today().isoformat(), label="Discharge date")
    if err:
        flash(err, "danger")
        return redirect(url_for("admissions.view_admission", admission_id=admission_id))

    if discharge_date < adm["admit_date"]:
        flash("Discharge date cannot be earlier than admit date.", "danger")
        return redirect(url_for("admissions.view_admission", admission_id=admission_id))

    generate_bill = request.form.get("generate_bill") == "1"
    discount, disc_err = parse_non_negative_float(request.form.get("discount") or 0, label="Discount")
    if disc_err:
        discount = 0.0

    try:
        if generate_bill:
            # Call the stored procedure sp_discharge_and_bill
            with db_transaction() as (conn, _):
                proc_cursor = conn.cursor()
                try:
                    args = (admission_id, discharge_date.isoformat(), discount, 0)
                    result_args = proc_cursor.callproc("sp_discharge_and_bill", args)
                    new_bill_id = result_args[3]
                finally:
                    proc_cursor.close()
            flash(f"Patient discharged, bed released, and Bill #{new_bill_id} generated!", "success")
            return redirect(url_for("billing.view_bill", bill_id=new_bill_id))
        else:
            with db_transaction() as (_, cursor):
                cursor.execute(
                    "UPDATE admission SET status = 'Discharged', discharge_date = %s WHERE admission_id = %s",
                    (discharge_date.isoformat(), admission_id),
                )
                cursor.execute("UPDATE room SET status = 'Available' WHERE room_id = %s", (adm["room_id"],))
            flash("Patient discharged and bed marked Available.", "success")
    except Error as err_obj:
        flash(friendly_db_error(err_obj), "danger")

    return redirect(url_for("admissions.view_admission", admission_id=admission_id))


@admissions_bp.route("/<int:admission_id>/add-record", methods=["POST"])
def add_medical_record(admission_id):
    """Add a diagnosis / clinical note to an admission."""
    adm = query_one("SELECT * FROM admission WHERE admission_id = %s", (admission_id,))
    if not adm:
        flash("Admission not found.", "warning")
        return redirect(url_for("admissions.list_admissions"))

    symptoms = (request.form.get("symptoms") or "").strip()
    diagnosis = (request.form.get("diagnosis") or "").strip()
    notes = (request.form.get("notes") or "").strip()
    if len(symptoms) < 3 or len(diagnosis) < 2:
        flash("Both symptoms and diagnosis are required.", "danger")
        return redirect(url_for("admissions.view_admission", admission_id=admission_id))

    try:
        execute_query(
            """
            INSERT INTO medical_record (patient_id, doctor_id, appointment_id, admission_id, visit_date, symptoms, diagnosis, notes)
            VALUES (%s, %s, NULL, %s, CURDATE(), %s, %s, %s)
            """,
            (adm["patient_id"], adm["doctor_id"], admission_id, symptoms, diagnosis, notes or None),
        )
        flash("Diagnosis & clinical record saved.", "success")
    except Error as err_obj:
        flash(friendly_db_error(err_obj), "danger")
    return redirect(url_for("admissions.view_admission", admission_id=admission_id))


@admissions_bp.route("/<int:admission_id>/add-prescription", methods=["POST"])
def add_prescription(admission_id):
    """Add a medicine to a medical record's prescription (or create a new prescription)."""
    adm = query_one("SELECT * FROM admission WHERE admission_id = %s", (admission_id,))
    if not adm:
        flash("Admission not found.", "warning")
        return redirect(url_for("admissions.list_admissions"))

    record_id = request.form.get("record_id")
    medicine_id = request.form.get("medicine_id")
    dosage = (request.form.get("dosage") or "").strip()
    duration_days, dur_err = parse_non_negative_int(request.form.get("duration_days"), label="Duration", allow_zero=False)
    quantity, qty_err = parse_non_negative_int(request.form.get("quantity"), label="Quantity", allow_zero=False)

    if not record_id or not medicine_id or not dosage or dur_err or qty_err:
        flash("Please select a medical record, medicine, dosage, valid duration, and quantity.", "danger")
        return redirect(url_for("admissions.view_admission", admission_id=admission_id))

    try:
        with db_transaction() as (_, cursor):
            cursor.execute("SELECT prescription_id FROM prescription WHERE record_id = %s LIMIT 1", (int(record_id),))
            presc = cursor.fetchone()
            if presc:
                presc_id = presc["prescription_id"]
            else:
                cursor.execute(
                    """
                    INSERT INTO prescription (record_id, patient_id, doctor_id, prescribed_date, instructions)
                    VALUES (%s, %s, %s, CURDATE(), %s)
                    """,
                    (int(record_id), adm["patient_id"], adm["doctor_id"], "Follow prescribed dosage"),
                )
                presc_id = cursor.lastrowid

            cursor.execute(
                """
                INSERT INTO prescription_medicine (prescription_id, medicine_id, dosage, duration_days, quantity)
                VALUES (%s, %s, %s, %s, %s)
                ON DUPLICATE KEY UPDATE dosage = VALUES(dosage), duration_days = VALUES(duration_days), quantity = VALUES(quantity)
                """,
                (presc_id, int(medicine_id), dosage, duration_days, quantity),
            )
        flash("Medicine added to prescription.", "success")
    except Error as err_obj:
        flash(friendly_db_error(err_obj), "danger")
    return redirect(url_for("admissions.view_admission", admission_id=admission_id))


@admissions_bp.route("/<int:admission_id>/add-lab-test", methods=["POST"])
def add_lab_test(admission_id):
    """Order a diagnostic lab test for an admitted patient."""
    adm = query_one("SELECT * FROM admission WHERE admission_id = %s", (admission_id,))
    if not adm:
        flash("Admission not found.", "warning")
        return redirect(url_for("admissions.list_admissions"))

    test_id = request.form.get("test_id")
    if not test_id or not str(test_id).isdigit():
        flash("Please select a lab test.", "danger")
        return redirect(url_for("admissions.view_admission", admission_id=admission_id))

    try:
        execute_query(
            """
            INSERT INTO patient_lab_test (patient_id, doctor_id, admission_id, test_id, ordered_date, status)
            VALUES (%s, %s, %s, %s, CURDATE(), 'Pending')
            """,
            (adm["patient_id"], adm["doctor_id"], admission_id, int(test_id)),
        )
        flash("Lab test ordered.", "success")
    except Error as err_obj:
        flash(friendly_db_error(err_obj), "danger")
    return redirect(url_for("admissions.view_admission", admission_id=admission_id))


@admissions_bp.route("/<int:admission_id>/lab-result/<int:patient_test_id>", methods=["POST"])
def update_lab_result(admission_id, patient_test_id):
    """Enter lab test result and mark Completed."""
    result_value = (request.form.get("result_value") or "").strip()
    if not result_value:
        flash("Please enter a result value.", "danger")
        return redirect(url_for("admissions.view_admission", admission_id=admission_id))
    try:
        execute_query(
            "UPDATE patient_lab_test SET result_value = %s, status = 'Completed' WHERE patient_test_id = %s",
            (result_value, patient_test_id),
        )
        flash("Lab test result recorded.", "success")
    except Error as err_obj:
        flash(friendly_db_error(err_obj), "danger")
    return redirect(url_for("admissions.view_admission", admission_id=admission_id))


@admissions_bp.route("/<int:admission_id>/edit", methods=["GET", "POST"])
def edit_admission(admission_id):
    """Edit an admission's doctor, room, admit date, or reason."""
    existing = query_one("SELECT * FROM admission WHERE admission_id = %s", (admission_id,))
    if not existing:
        flash("Admission not found.", "warning")
        return redirect(url_for("admissions.list_admissions"))

    patients, doctors, staff_list, rooms = _get_admission_lookups(current_room_id=existing["room_id"])

    if request.method == "POST":
        patient_id = request.form.get("patient_id")
        doctor_id = request.form.get("doctor_id")
        new_room_id = request.form.get("room_id")
        staff_id = request.form.get("admitted_by_staff_id") or None
        reason = (request.form.get("admission_reason") or "").strip()
        admit_date, err = parse_date(request.form.get("admit_date"), label="Admit date")

        if not patient_id or not doctor_id or not new_room_id or err or len(reason) < 3:
            flash(err or "Please fill in all required fields.", "danger")
            return render_template(
                "admissions/form.html",
                mode="edit",
                adm=existing,
                patients=patients,
                doctors=doctors,
                staff_list=staff_list,
                rooms=rooms,
            )

        try:
            new_room_int = int(new_room_id)
            with db_transaction() as (_, cursor):
                cursor.execute(
                    """
                    UPDATE admission
                    SET patient_id = %s, doctor_id = %s, room_id = %s,
                        admitted_by_staff_id = %s, admit_date = %s, admission_reason = %s
                    WHERE admission_id = %s
                    """,
                    (
                        int(patient_id),
                        int(doctor_id),
                        new_room_int,
                        int(staff_id) if staff_id and str(staff_id).isdigit() else None,
                        admit_date.isoformat(),
                        reason,
                        admission_id,
                    ),
                )
                # If room changed while Admitted, free old room and occupy new room
                if existing["status"] == "Admitted" and new_room_int != existing["room_id"]:
                    cursor.execute("UPDATE room SET status = 'Available' WHERE room_id = %s", (existing["room_id"],))
                    cursor.execute("UPDATE room SET status = 'Occupied' WHERE room_id = %s", (new_room_int,))
            flash("Admission updated.", "success")
            return redirect(url_for("admissions.view_admission", admission_id=admission_id))
        except Error as err_obj:
            flash(friendly_db_error(err_obj), "danger")

    if existing.get("admit_date"):
        existing["admit_date"] = existing["admit_date"].isoformat()
    return render_template(
        "admissions/form.html",
        mode="edit",
        adm=existing,
        patients=patients,
        doctors=doctors,
        staff_list=staff_list,
        rooms=rooms,
    )


@admissions_bp.route("/<int:admission_id>/delete", methods=["POST"])
def delete_admission(admission_id):
    """Delete an admission (frees room if it was active)."""
    existing = query_one("SELECT room_id, status FROM admission WHERE admission_id = %s", (admission_id,))
    try:
        with db_transaction() as (_, cursor):
            cursor.execute("DELETE FROM admission WHERE admission_id = %s", (admission_id,))
            if existing and existing["status"] == "Admitted":
                cursor.execute("UPDATE room SET status = 'Available' WHERE room_id = %s", (existing["room_id"],))
        flash("Admission deleted.", "success")
    except Error as err_obj:
        flash(friendly_db_error(err_obj), "danger")
    return redirect(url_for("admissions.list_admissions"))
