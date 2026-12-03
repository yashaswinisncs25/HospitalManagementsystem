"""
Billing & Payments CRUD Blueprint.
Supports itemized bill generation (consultation, room, medicines, lab tests, discount),
auto-calculation from linked appointments/admissions, payment recording, and status updates.
"""

from datetime import date
from flask import Blueprint, flash, jsonify, redirect, render_template, request, url_for
from mysql.connector import Error
from db import db_transaction, execute_query, friendly_db_error, query_all, query_one
from validators import parse_date, parse_non_negative_float

billing_bp = Blueprint("billing", __name__)

PAYMENT_MODES = ("Cash", "UPI", "Card", "NetBanking", "Insurance")
BILL_STATUSES = ("Pending", "Partial", "Paid")


def _get_billing_lookups():
    """Load patients, recent appointments, admissions, and staff for billing forms."""
    patients = query_all("SELECT patient_id, full_name, phone FROM patient ORDER BY full_name")
    appointments = query_all(
        """
        SELECT a.appointment_id, a.patient_id, a.appointment_date,
               p.full_name AS patient_name, doc.full_name AS doctor_name, doc.consultation_fee
        FROM appointment a
        INNER JOIN patient p ON a.patient_id = p.patient_id
        INNER JOIN doctor doc ON a.doctor_id = doc.doctor_id
        ORDER BY a.appointment_date DESC
        LIMIT 60
        """
    )
    admissions = query_all(
        """
        SELECT adm.admission_id, adm.patient_id, adm.admit_date, adm.discharge_date, adm.status,
               p.full_name AS patient_name, doc.full_name AS doctor_name, r.room_number
        FROM admission adm
        INNER JOIN patient p ON adm.patient_id = p.patient_id
        INNER JOIN doctor doc ON adm.doctor_id = doc.doctor_id
        INNER JOIN room r ON adm.room_id = r.room_id
        ORDER BY adm.admission_id DESC
        LIMIT 60
        """
    )
    staff_list = query_all(
        "SELECT staff_id, full_name, role FROM staff WHERE role IN ('Receptionist', 'Admin') ORDER BY full_name"
    )
    return patients, appointments, admissions, staff_list


def _extract_bill_form(form):
    """Validate itemized bill fields and compute total_amount safely."""
    errors = []
    patient_id = form.get("patient_id")
    appointment_id = form.get("appointment_id") or None
    admission_id = form.get("admission_id") or None

    if not patient_id or not str(patient_id).isdigit():
        errors.append("Please select a patient.")

    bill_date, err = parse_date(form.get("bill_date"), label="Bill date")
    if err:
        errors.append(err)

    consultation_fee, err = parse_non_negative_float(form.get("consultation_fee") or 0, "Consultation fee")
    if err:
        errors.append(err)
    room_charges, err = parse_non_negative_float(form.get("room_charges") or 0, "Room charges")
    if err:
        errors.append(err)
    medicine_charges, err = parse_non_negative_float(form.get("medicine_charges") or 0, "Medicine charges")
    if err:
        errors.append(err)
    lab_charges, err = parse_non_negative_float(form.get("lab_charges") or 0, "Lab charges")
    if err:
        errors.append(err)
    discount, err = parse_non_negative_float(form.get("discount") or 0, "Discount")
    if err:
        errors.append(err)

    subtotal = (consultation_fee or 0) + (room_charges or 0) + (medicine_charges or 0) + (lab_charges or 0)
    if discount is not None and discount > subtotal:
        errors.append("Discount cannot exceed the gross subtotal.")

    total_amount = round(max(subtotal - (discount or 0), 0.0), 2)

    data = {
        "patient_id": int(patient_id) if patient_id and str(patient_id).isdigit() else None,
        "appointment_id": int(appointment_id) if appointment_id and str(appointment_id).isdigit() else None,
        "admission_id": int(admission_id) if admission_id and str(admission_id).isdigit() else None,
        "bill_date": bill_date.isoformat() if bill_date else (form.get("bill_date") or ""),
        "consultation_fee": consultation_fee if consultation_fee is not None else 0.0,
        "room_charges": room_charges if room_charges is not None else 0.0,
        "medicine_charges": medicine_charges if medicine_charges is not None else 0.0,
        "lab_charges": lab_charges if lab_charges is not None else 0.0,
        "discount": discount if discount is not None else 0.0,
        "total_amount": total_amount,
    }
    return data, errors


@billing_bp.route("/")
def list_bills():
    """List bills with search by patient name and filter by payment status or date."""
    q = (request.args.get("q") or "").strip()
    status = (request.args.get("status") or "").strip()
    bill_date = (request.args.get("bill_date") or "").strip()

    sql = """
        SELECT
            b.*,
            p.full_name AS patient_name,
            p.phone AS patient_phone,
            COALESCE(SUM(pay.amount_paid), 0.00) AS amount_paid
        FROM bill b
        INNER JOIN patient p ON b.patient_id = p.patient_id
        LEFT JOIN payment pay ON b.bill_id = pay.bill_id
        WHERE 1=1
    """
    params = []
    if q:
        sql += " AND (p.full_name LIKE %s OR p.phone LIKE %s)"
        params.extend([f"%{q}%", f"%{q}%"])
    if status in BILL_STATUSES:
        sql += " AND b.payment_status = %s"
        params.append(status)
    if bill_date:
        sql += " AND b.bill_date = %s"
        params.append(bill_date)

    sql += " GROUP BY b.bill_id ORDER BY b.bill_date DESC, b.bill_id DESC"
    bills = query_all(sql, tuple(params))

    return render_template(
        "billing/list.html",
        bills=bills,
        statuses=BILL_STATUSES,
        q=q,
        status=status,
        bill_date=bill_date,
    )


@billing_bp.route("/prefill")
def prefill_charges():
    """JSON helper to auto-calculate charges from an appointment_id or admission_id."""
    appointment_id = request.args.get("appointment_id")
    admission_id = request.args.get("admission_id")

    if admission_id and admission_id.isdigit():
        row = query_one(
            """
            SELECT
                adm.patient_id,
                doc.consultation_fee,
                GREATEST(DATEDIFF(COALESCE(adm.discharge_date, CURDATE()), adm.admit_date), 1) * r.daily_charge AS room_charges,
                COALESCE((
                    SELECT SUM(lt.test_cost)
                    FROM patient_lab_test plt
                    INNER JOIN lab_test lt ON plt.test_id = lt.test_id
                    WHERE plt.admission_id = adm.admission_id
                ), 0.00) AS lab_charges,
                COALESCE((
                    SELECT SUM(pm.quantity * m.unit_price)
                    FROM medical_record mr
                    INNER JOIN prescription pr ON pr.record_id = mr.record_id
                    INNER JOIN prescription_medicine pm ON pm.prescription_id = pr.prescription_id
                    INNER JOIN medicine m ON pm.medicine_id = m.medicine_id
                    WHERE mr.admission_id = adm.admission_id
                ), 0.00) AS medicine_charges
            FROM admission adm
            INNER JOIN doctor doc ON adm.doctor_id = doc.doctor_id
            INNER JOIN room r ON adm.room_id = r.room_id
            WHERE adm.admission_id = %s
            """,
            (int(admission_id),),
        )
        if row:
            return jsonify({
                "patient_id": row["patient_id"],
                "consultation_fee": float(row["consultation_fee"]),
                "room_charges": float(row["room_charges"]),
                "medicine_charges": float(row["medicine_charges"]),
                "lab_charges": float(row["lab_charges"]),
            })

    if appointment_id and appointment_id.isdigit():
        row = query_one(
            """
            SELECT
                a.patient_id,
                doc.consultation_fee,
                COALESCE((
                    SELECT SUM(pm.quantity * m.unit_price)
                    FROM medical_record mr
                    INNER JOIN prescription pr ON pr.record_id = mr.record_id
                    INNER JOIN prescription_medicine pm ON pm.prescription_id = pr.prescription_id
                    INNER JOIN medicine m ON pm.medicine_id = m.medicine_id
                    WHERE mr.appointment_id = a.appointment_id
                ), 0.00) AS medicine_charges
            FROM appointment a
            INNER JOIN doctor doc ON a.doctor_id = doc.doctor_id
            WHERE a.appointment_id = %s
            """,
            (int(appointment_id),),
        )
        if row:
            return jsonify({
                "patient_id": row["patient_id"],
                "consultation_fee": float(row["consultation_fee"]),
                "room_charges": 0.0,
                "medicine_charges": float(row["medicine_charges"]),
                "lab_charges": 0.0,
            })

    return jsonify({})


@billing_bp.route("/add", methods=["GET", "POST"])
def add_bill():
    """Generate a new itemized bill."""
    patients, appointments, admissions, _ = _get_billing_lookups()

    if request.method == "POST":
        data, errors = _extract_bill_form(request.form)
        if errors:
            for msg in errors:
                flash(msg, "danger")
            return render_template(
                "billing/form.html",
                mode="add",
                bill=data,
                patients=patients,
                appointments=appointments,
                admissions=admissions,
            )

        try:
            new_bill_id = execute_query(
                """
                INSERT INTO bill (
                    patient_id, appointment_id, admission_id, bill_date,
                    consultation_fee, room_charges, medicine_charges, lab_charges,
                    discount, total_amount, payment_status
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, 'Pending')
                """,
                (
                    data["patient_id"],
                    data["appointment_id"],
                    data["admission_id"],
                    data["bill_date"],
                    data["consultation_fee"],
                    data["room_charges"],
                    data["medicine_charges"],
                    data["lab_charges"],
                    data["discount"],
                    data["total_amount"],
                ),
            )
            flash(f"Bill #{new_bill_id} generated for ₹{data['total_amount']:.2f}.", "success")
            return redirect(url_for("billing.view_bill", bill_id=new_bill_id))
        except Error as err:
            flash(friendly_db_error(err), "danger")
            return render_template(
                "billing/form.html",
                mode="add",
                bill=data,
                patients=patients,
                appointments=appointments,
                admissions=admissions,
            )

    default_bill = {
        "bill_date": date.today().isoformat(),
        "consultation_fee": 0,
        "room_charges": 0,
        "medicine_charges": 0,
        "lab_charges": 0,
        "discount": 0,
    }
    return render_template(
        "billing/form.html",
        mode="add",
        bill=default_bill,
        patients=patients,
        appointments=appointments,
        admissions=admissions,
    )


@billing_bp.route("/<int:bill_id>")
def view_bill(bill_id):
    """Display itemized bill invoice, payment history, and record-payment form."""
    bill = query_one(
        """
        SELECT
            b.*,
            p.full_name AS patient_name, p.phone AS patient_phone, p.address AS patient_address,
            COALESCE((SELECT SUM(amount_paid) FROM payment WHERE bill_id = b.bill_id), 0.00) AS total_paid
        FROM bill b
        INNER JOIN patient p ON b.patient_id = p.patient_id
        WHERE b.bill_id = %s
        """,
        (bill_id,),
    )
    if not bill:
        flash("Bill not found.", "warning")
        return redirect(url_for("billing.list_bills"))

    payments = query_all(
        """
        SELECT pay.*, s.full_name AS received_by_name
        FROM payment pay
        LEFT JOIN staff s ON pay.received_by_staff_id = s.staff_id
        WHERE pay.bill_id = %s
        ORDER BY pay.payment_date DESC
        """,
        (bill_id,),
    )
    staff_list = query_all(
        "SELECT staff_id, full_name, role FROM staff WHERE role IN ('Receptionist', 'Admin') ORDER BY full_name"
    )
    balance_due = round(max(float(bill["total_amount"]) - float(bill["total_paid"]), 0.0), 2)

    return render_template(
        "billing/detail.html",
        bill=bill,
        payments=payments,
        staff_list=staff_list,
        payment_modes=PAYMENT_MODES,
        balance_due=balance_due,
    )


@billing_bp.route("/<int:bill_id>/pay", methods=["POST"])
def record_payment(bill_id):
    """Record a payment against a bill and auto-update payment_status."""
    bill = query_one("SELECT total_amount FROM bill WHERE bill_id = %s", (bill_id,))
    if not bill:
        flash("Bill not found.", "warning")
        return redirect(url_for("billing.list_bills"))

    amount, err = parse_non_negative_float(request.form.get("amount_paid"), label="Payment amount", allow_zero=False)
    payment_mode = (request.form.get("payment_mode") or "").strip()
    staff_id = request.form.get("received_by_staff_id") or None
    transaction_ref = (request.form.get("transaction_ref") or "").strip() or None

    if err or payment_mode not in PAYMENT_MODES:
        flash(err or "Please select a valid payment mode.", "danger")
        return redirect(url_for("billing.view_bill", bill_id=bill_id))

    try:
        with db_transaction() as (_, cursor):
            cursor.execute(
                """
                INSERT INTO payment (bill_id, received_by_staff_id, payment_date, amount_paid, payment_mode, transaction_ref)
                VALUES (%s, %s, NOW(), %s, %s, %s)
                """,
                (
                    bill_id,
                    int(staff_id) if staff_id and str(staff_id).isdigit() else None,
                    amount,
                    payment_mode,
                    transaction_ref,
                ),
            )
            cursor.execute("SELECT COALESCE(SUM(amount_paid), 0) AS paid FROM payment WHERE bill_id = %s", (bill_id,))
            total_paid = float(cursor.fetchone()["paid"])
            total_due = float(bill["total_amount"])

            if total_paid >= total_due:
                new_status = "Paid"
            elif total_paid > 0:
                new_status = "Partial"
            else:
                new_status = "Pending"

            cursor.execute("UPDATE bill SET payment_status = %s WHERE bill_id = %s", (new_status, bill_id))

        flash(f"Payment of ₹{amount:.2f} via {payment_mode} recorded. Status: {new_status}.", "success")
    except Error as err_obj:
        flash(friendly_db_error(err_obj), "danger")

    return redirect(url_for("billing.view_bill", bill_id=bill_id))


@billing_bp.route("/<int:bill_id>/edit", methods=["GET", "POST"])
def edit_bill(bill_id):
    """Edit itemized bill charges."""
    existing = query_one("SELECT * FROM bill WHERE bill_id = %s", (bill_id,))
    if not existing:
        flash("Bill not found.", "warning")
        return redirect(url_for("billing.list_bills"))

    patients, appointments, admissions, _ = _get_billing_lookups()

    if request.method == "POST":
        data, errors = _extract_bill_form(request.form)
        data["bill_id"] = bill_id
        if errors:
            for msg in errors:
                flash(msg, "danger")
            return render_template(
                "billing/form.html",
                mode="edit",
                bill=data,
                patients=patients,
                appointments=appointments,
                admissions=admissions,
            )

        try:
            with db_transaction() as (_, cursor):
                cursor.execute(
                    "SELECT COALESCE(SUM(amount_paid), 0) AS paid FROM payment WHERE bill_id = %s",
                    (bill_id,),
                )
                paid = float(cursor.fetchone()["paid"])
                if paid >= data["total_amount"]:
                    status = "Paid"
                elif paid > 0:
                    status = "Partial"
                else:
                    status = "Pending"

                cursor.execute(
                    """
                    UPDATE bill
                    SET patient_id = %s, appointment_id = %s, admission_id = %s, bill_date = %s,
                        consultation_fee = %s, room_charges = %s, medicine_charges = %s,
                        lab_charges = %s, discount = %s, total_amount = %s, payment_status = %s
                    WHERE bill_id = %s
                    """,
                    (
                        data["patient_id"],
                        data["appointment_id"],
                        data["admission_id"],
                        data["bill_date"],
                        data["consultation_fee"],
                        data["room_charges"],
                        data["medicine_charges"],
                        data["lab_charges"],
                        data["discount"],
                        data["total_amount"],
                        status,
                        bill_id,
                    ),
                )
            flash("Bill updated successfully.", "success")
            return redirect(url_for("billing.view_bill", bill_id=bill_id))
        except Error as err:
            flash(friendly_db_error(err), "danger")

    if existing.get("bill_date"):
        existing["bill_date"] = existing["bill_date"].isoformat()
    return render_template(
        "billing/form.html",
        mode="edit",
        bill=existing,
        patients=patients,
        appointments=appointments,
        admissions=admissions,
    )


@billing_bp.route("/<int:bill_id>/delete", methods=["POST"])
def delete_bill(bill_id):
    """Delete a bill (payments cascade delete automatically via FK ON DELETE CASCADE)."""
    try:
        affected = execute_query("DELETE FROM bill WHERE bill_id = %s", (bill_id,))
        flash("Bill deleted." if affected else "Bill not found.", "success" if affected else "warning")
    except Error as err:
        flash(friendly_db_error(err), "danger")
    return redirect(url_for("billing.list_bills"))
