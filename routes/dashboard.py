"""
Dashboard & Data Analysis Reports Blueprint.
Executes raw SQL queries and database views for KPIs and Chart.js visualizations,
and passes each query string to the UI so users can inspect it via "View SQL".
"""

from flask import Blueprint, render_template
from db import query_all, query_one

dashboard_bp = Blueprint("dashboard", __name__)


@dashboard_bp.route("/")
def index():
    """Render the Hospital Performance & Analytics Dashboard."""
    sql_map = {
        "kpi_counts": """
SELECT
    (SELECT COUNT(*) FROM patient) AS total_patients,
    (SELECT COUNT(*) FROM doctor WHERE is_active = 1) AS total_doctors,
    (SELECT COUNT(*) FROM appointment WHERE appointment_date = CURDATE()) AS today_appointments,
    (SELECT COUNT(*) FROM admission WHERE status = 'Admitted') AS current_admissions;""".strip(),
        "bed_occupancy": """
SELECT
    COUNT(*) AS total_beds,
    SUM(CASE WHEN status = 'Occupied' THEN 1 ELSE 0 END) AS occupied_beds,
    ROUND(100.0 * SUM(CASE WHEN status = 'Occupied' THEN 1 ELSE 0 END) / NULLIF(COUNT(*), 0), 1) AS occupancy_rate
FROM room
WHERE status <> 'Maintenance';""".strip(),
        "avg_stay": """
SELECT
    ROUND(AVG(GREATEST(DATEDIFF(discharge_date, admit_date), 1)), 1) AS avg_stay_days
FROM admission
WHERE status = 'Discharged' AND discharge_date IS NOT NULL;""".strip(),
        "appts_per_doctor": """
SELECT doc.full_name AS doctor_name, COUNT(a.appointment_id) AS appointment_count
FROM doctor doc
LEFT JOIN appointment a ON doc.doctor_id = a.doctor_id AND a.status <> 'Cancelled'
GROUP BY doc.doctor_id, doc.full_name
ORDER BY appointment_count DESC
LIMIT 8;""".strip(),
        "appts_per_dept": """
SELECT d.dept_name, COUNT(a.appointment_id) AS appointment_count
FROM department d
LEFT JOIN doctor doc ON d.dept_id = doc.dept_id
LEFT JOIN appointment a ON doc.doctor_id = a.doctor_id AND a.status <> 'Cancelled'
GROUP BY d.dept_id, d.dept_name
ORDER BY appointment_count DESC;""".strip(),
        "monthly_revenue": """
SELECT
    DATE_FORMAT(bill_date, '%Y-%m') AS month_label,
    SUM(total_amount) AS billed_revenue,
    SUM(CASE WHEN payment_status = 'Paid' THEN total_amount ELSE 0 END) AS collected_revenue
FROM bill
GROUP BY DATE_FORMAT(bill_date, '%Y-%m')
ORDER BY month_label ASC;""".strip(),
        "dept_revenue": """
SELECT dept_name, total_billed_amount, collected_amount
FROM vw_department_revenue
ORDER BY total_billed_amount DESC;""".strip(),
        "top_medicines": """
SELECT m.medicine_name, SUM(pm.quantity) AS total_units
FROM prescription_medicine pm
INNER JOIN medicine m ON pm.medicine_id = m.medicine_id
GROUP BY m.medicine_id, m.medicine_name
ORDER BY total_units DESC
LIMIT 7;""".strip(),
        "common_diagnoses": """
SELECT diagnosis, COUNT(*) AS case_count
FROM medical_record
GROUP BY diagnosis
ORDER BY case_count DESC
LIMIT 7;""".strip(),
        "bill_status": """
SELECT
    payment_status,
    COUNT(*) AS bill_count,
    COALESCE(SUM(total_amount), 0) AS amount_sum
FROM bill
GROUP BY payment_status
ORDER BY FIELD(payment_status, 'Paid', 'Partial', 'Pending');""".strip(),
        "top_doctors": """
SELECT
    doc.doctor_id,
    doc.full_name AS doctor_name,
    d.dept_name,
    doc.specialization,
    COUNT(DISTINCT visits.patient_id) AS patients_treated
FROM doctor doc
INNER JOIN department d ON doc.dept_id = d.dept_id
LEFT JOIN (
    SELECT doctor_id, patient_id FROM appointment WHERE status <> 'Cancelled'
    UNION ALL
    SELECT doctor_id, patient_id FROM admission
) visits ON visits.doctor_id = doc.doctor_id
GROUP BY doc.doctor_id, doc.full_name, d.dept_name, doc.specialization
ORDER BY patients_treated DESC
LIMIT 5;""".strip(),
        "today_schedule": """
SELECT * FROM vw_doctor_schedule
WHERE appointment_date = CURDATE()
ORDER BY time_slot ASC;""".strip(),
    }

    kpis = query_one(sql_map["kpi_counts"]) or {}
    bed_stats = query_one(sql_map["bed_occupancy"]) or {"total_beds": 0, "occupied_beds": 0, "occupancy_rate": 0}
    stay_stats = query_one(sql_map["avg_stay"]) or {"avg_stay_days": 0}

    appts_per_doctor = query_all(sql_map["appts_per_doctor"])
    appts_per_dept = query_all(sql_map["appts_per_dept"])
    monthly_revenue = query_all(sql_map["monthly_revenue"])
    dept_revenue = query_all(sql_map["dept_revenue"])
    top_medicines = query_all(sql_map["top_medicines"])
    common_diagnoses = query_all(sql_map["common_diagnoses"])
    bill_status = query_all(sql_map["bill_status"])
    top_doctors = query_all(sql_map["top_doctors"])
    today_schedule = query_all(sql_map["today_schedule"])

    # Convert Decimal values to float for JSON serialization in Chart.js
    chart_data = {
        "appts_doctor": {
            "labels": [r["doctor_name"] for r in appts_per_doctor],
            "values": [int(r["appointment_count"]) for r in appts_per_doctor],
        },
        "appts_dept": {
            "labels": [r["dept_name"] for r in appts_per_dept],
            "values": [int(r["appointment_count"]) for r in appts_per_dept],
        },
        "monthly_revenue": {
            "labels": [r["month_label"] for r in monthly_revenue],
            "billed": [float(r["billed_revenue"] or 0) for r in monthly_revenue],
            "collected": [float(r["collected_revenue"] or 0) for r in monthly_revenue],
        },
        "dept_revenue": {
            "labels": [r["dept_name"] for r in dept_revenue],
            "billed": [float(r["total_billed_amount"] or 0) for r in dept_revenue],
            "collected": [float(r["collected_amount"] or 0) for r in dept_revenue],
        },
        "top_medicines": {
            "labels": [r["medicine_name"] for r in top_medicines],
            "values": [int(r["total_units"] or 0) for r in top_medicines],
        },
        "common_diagnoses": {
            "labels": [r["diagnosis"] for r in common_diagnoses],
            "values": [int(r["case_count"]) for r in common_diagnoses],
        },
        "bill_status": {
            "labels": [r["payment_status"] for r in bill_status],
            "counts": [int(r["bill_count"]) for r in bill_status],
            "amounts": [float(r["amount_sum"] or 0) for r in bill_status],
        },
    }

    return render_template(
        "dashboard.html",
        kpis=kpis,
        bed_stats=bed_stats,
        stay_stats=stay_stats,
        chart_data=chart_data,
        top_doctors=top_doctors,
        today_schedule=today_schedule,
        sql_map=sql_map,
    )
