-- ============================================================================
-- Hospital Management System (HMS) - Comprehensive SQL Query Collection
-- Covers: Joins (INNER, LEFT, RIGHT, FULL OUTER via UNION, SELF, CROSS),
--         Subqueries (Single-row, IN/ANY/ALL, Correlated, Derived Table in FROM),
--         Aggregates (COUNT, SUM, AVG, MIN, MAX + GROUP BY + HAVING),
--         Clauses (ORDER BY, LIMIT, LIKE, BETWEEN, CASE), Views & Stored Proc.
-- ============================================================================

USE hms_db;

-- ============================================================================
-- SECTION A: JOINS
-- ============================================================================

-- Q1. INNER JOIN: List all completed appointments with patient, doctor, and department names.
SELECT
    a.appointment_id,
    a.appointment_date,
    a.time_slot,
    p.full_name AS patient_name,
    doc.full_name AS doctor_name,
    d.dept_name,
    a.reason
FROM appointment a
INNER JOIN patient p ON a.patient_id = p.patient_id
INNER JOIN doctor doc ON a.doctor_id = doc.doctor_id
INNER JOIN department d ON doc.dept_id = d.dept_id
WHERE a.status = 'Completed'
ORDER BY a.appointment_date DESC;

-- Q2. LEFT JOIN: Show all patients and their total number of bills (including patients with 0 bills).
SELECT
    p.patient_id,
    p.full_name,
    p.phone,
    COUNT(b.bill_id) AS bill_count,
    COALESCE(SUM(b.total_amount), 0.00) AS total_billed_inr
FROM patient p
LEFT JOIN bill b ON p.patient_id = b.patient_id
GROUP BY p.patient_id, p.full_name, p.phone
ORDER BY total_billed_inr DESC;

-- Q3. RIGHT JOIN: Show all departments and any staff assigned to them (ensuring every department appears).
SELECT
    s.staff_id,
    s.full_name AS staff_name,
    s.role,
    d.dept_id,
    d.dept_name
FROM staff s
RIGHT JOIN department d ON s.dept_id = d.dept_id
ORDER BY d.dept_name, s.full_name;

-- Q4. FULL OUTER JOIN (emulated in MySQL using LEFT JOIN UNION RIGHT JOIN):
-- Show every staff member and every department, including staff without a department
-- (e.g., Hospital Admin) and departments without any staff assigned.
SELECT
    s.staff_id,
    s.full_name AS staff_name,
    s.role,
    d.dept_id,
    d.dept_name
FROM staff s
LEFT JOIN department d ON s.dept_id = d.dept_id
UNION
SELECT
    s.staff_id,
    s.full_name AS staff_name,
    s.role,
    d.dept_id,
    d.dept_name
FROM staff s
RIGHT JOIN department d ON s.dept_id = d.dept_id;

-- Q5. SELF JOIN: Display doctors alongside their supervising senior consultant.
SELECT
    jr.doctor_id,
    jr.full_name AS doctor_name,
    jr.specialization,
    jr.experience_years,
    COALESCE(sr.full_name, 'Head / Independent Consultant') AS supervisor_name
FROM doctor jr
LEFT JOIN doctor sr ON jr.supervisor_id = sr.doctor_id
ORDER BY sr.full_name IS NULL DESC, sr.full_name, jr.full_name;

-- Q6. CROSS JOIN: Generate a capacity matrix of all Departments x distinct Room Types
-- to verify which departments currently have rooms of each category.
SELECT
    d.dept_name,
    rt.room_type,
    COUNT(r.room_id) AS room_count
FROM department d
CROSS JOIN (SELECT DISTINCT room_type FROM room) rt
LEFT JOIN room r ON r.dept_id = d.dept_id AND r.room_type = rt.room_type
GROUP BY d.dept_name, rt.room_type
ORDER BY d.dept_name, rt.room_type;

-- ============================================================================
-- SECTION B: SUBQUERIES
-- ============================================================================

-- Q7. Single-row Subquery: Find doctors whose consultation fee is strictly above
-- the hospital's overall average consultation fee.
SELECT
    doctor_id,
    full_name,
    specialization,
    consultation_fee
FROM doctor
WHERE consultation_fee > (SELECT AVG(consultation_fee) FROM doctor)
ORDER BY consultation_fee DESC;

-- Q8. Multi-row Subquery (IN): Find all patients who have been admitted to an ICU or NICU room.
SELECT
    patient_id,
    full_name,
    phone,
    blood_group
FROM patient
WHERE patient_id IN (
    SELECT DISTINCT adm.patient_id
    FROM admission adm
    INNER JOIN room r ON adm.room_id = r.room_id
    WHERE r.room_type IN ('ICU', 'NICU')
);

-- Q9. Multi-row Subquery (ANY): Find medicines whose unit price is higher than
-- at least one Antibiotic medicine.
SELECT
    medicine_id,
    medicine_name,
    category,
    unit_price
FROM medicine
WHERE unit_price > ANY (
    SELECT unit_price
    FROM medicine
    WHERE category = 'Antibiotic'
)
ORDER BY unit_price DESC;

-- Q10. Multi-row Subquery (ALL): Find bills whose total amount exceeds every single
-- outpatient-only bill (bills with no admission_id).
SELECT
    bill_id,
    patient_id,
    bill_date,
    total_amount
FROM bill
WHERE total_amount > ALL (
    SELECT total_amount
    FROM bill
    WHERE admission_id IS NULL
)
ORDER BY total_amount DESC;

-- Q11. Correlated Subquery: Find doctors who charge more than the average consultation fee
-- of their own department.
SELECT
    d1.doctor_id,
    d1.full_name,
    dept.dept_name,
    d1.consultation_fee
FROM doctor d1
INNER JOIN department dept ON d1.dept_id = dept.dept_id
WHERE d1.consultation_fee > (
    SELECT AVG(d2.consultation_fee)
    FROM doctor d2
    WHERE d2.dept_id = d1.dept_id
);

-- Q12. Subquery in FROM (Derived Table): Calculate the average total billing per patient
-- among patients who have at least 1 bill, and show top 10 highest-spending patients.
SELECT
    summary.patient_id,
    p.full_name,
    summary.bill_count,
    summary.total_spent
FROM (
    SELECT
        patient_id,
        COUNT(*) AS bill_count,
        SUM(total_amount) AS total_spent
    FROM bill
    GROUP BY patient_id
) summary
INNER JOIN patient p ON summary.patient_id = p.patient_id
ORDER BY summary.total_spent DESC
LIMIT 10;

-- ============================================================================
-- SECTION C: AGGREGATES (COUNT, SUM, AVG, MIN, MAX) + GROUP BY + HAVING
-- ============================================================================

-- Q13. Department summary using COUNT, AVG, MIN, MAX on doctor consultation fees,
-- filtered with HAVING to show departments with 2 or more doctors.
SELECT
    d.dept_name,
    COUNT(doc.doctor_id) AS total_doctors,
    ROUND(AVG(doc.consultation_fee), 2) AS avg_fee,
    MIN(doc.consultation_fee) AS min_fee,
    MAX(doc.consultation_fee) AS max_fee
FROM department d
INNER JOIN doctor doc ON d.dept_id = doc.dept_id
GROUP BY d.dept_id, d.dept_name
HAVING COUNT(doc.doctor_id) >= 2
ORDER BY avg_fee DESC;

-- Q14. Monthly revenue trend using SUM, COUNT, and AVG on bills.
SELECT
    DATE_FORMAT(bill_date, '%Y-%m') AS billing_month,
    COUNT(*) AS bill_count,
    SUM(total_amount) AS gross_billed,
    ROUND(AVG(total_amount), 2) AS avg_bill_value
FROM bill
GROUP BY DATE_FORMAT(bill_date, '%Y-%m')
HAVING SUM(total_amount) > 1000
ORDER BY billing_month ASC;

-- ============================================================================
-- SECTION D: ORDER BY, LIMIT, LIKE, BETWEEN, CASE
-- ============================================================================

-- Q15. LIKE & ORDER BY: Search Bengaluru patients living in Indiranagar or Koramangala.
SELECT
    patient_id,
    full_name,
    phone,
    address
FROM patient
WHERE address LIKE '%Indiranagar%' OR address LIKE '%Koramangala%'
ORDER BY full_name ASC;

-- Q16. BETWEEN & LIMIT: Top 5 most expensive bills generated between Jan and Nov 2026.
SELECT
    b.bill_id,
    p.full_name AS patient_name,
    b.bill_date,
    b.total_amount,
    b.payment_status
FROM bill b
INNER JOIN patient p ON b.patient_id = p.patient_id
WHERE b.bill_date BETWEEN '2026-01-01' AND '2026-11-30'
ORDER BY b.total_amount DESC
LIMIT 5;

-- Q17. CASE expression: Categorize medicines by stock level for pharmacy restocking alerts.
SELECT
    medicine_id,
    medicine_name,
    category,
    stock_qty,
    unit_price,
    CASE
        WHEN stock_qty < 150 THEN 'Low Stock - Reorder Soon'
        WHEN stock_qty BETWEEN 150 AND 400 THEN 'Moderate Stock'
        ELSE 'Well Stocked'
    END AS stock_status
FROM medicine
ORDER BY stock_qty ASC;

-- ============================================================================
-- SECTION E: DASHBOARD & REPORTING QUERIES + VIEWS
-- ============================================================================

-- Q18. Most prescribed medicines (by total prescribed quantity).
SELECT
    m.medicine_name,
    m.category,
    COUNT(pm.prescription_id) AS times_prescribed,
    SUM(pm.quantity) AS total_units_prescribed
FROM prescription_medicine pm
INNER JOIN medicine m ON pm.medicine_id = m.medicine_id
GROUP BY m.medicine_id, m.medicine_name, m.category
ORDER BY total_units_prescribed DESC
LIMIT 8;

-- Q19. Most common diagnoses across medical records.
SELECT
    diagnosis,
    COUNT(*) AS case_count
FROM medical_record
GROUP BY diagnosis
ORDER BY case_count DESC
LIMIT 8;

-- Q20. Average length of stay (in days) for discharged admissions.
SELECT
    ROUND(AVG(GREATEST(DATEDIFF(discharge_date, admit_date), 1)), 2) AS avg_length_of_stay_days,
    MIN(GREATEST(DATEDIFF(discharge_date, admit_date), 1)) AS min_stay_days,
    MAX(GREATEST(DATEDIFF(discharge_date, admit_date), 1)) AS max_stay_days
FROM admission
WHERE status = 'Discharged' AND discharge_date IS NOT NULL;

-- Q21. Top 5 doctors by unique patients treated (appointments + admissions combined).
SELECT
    doc.doctor_id,
    doc.full_name AS doctor_name,
    d.dept_name,
    COUNT(DISTINCT visits.patient_id) AS patients_treated
FROM doctor doc
INNER JOIN department d ON doc.dept_id = d.dept_id
LEFT JOIN (
    SELECT doctor_id, patient_id FROM appointment WHERE status <> 'Cancelled'
    UNION ALL
    SELECT doctor_id, patient_id FROM admission
) visits ON visits.doctor_id = doc.doctor_id
GROUP BY doc.doctor_id, doc.full_name, d.dept_name
ORDER BY patients_treated DESC
LIMIT 5;

-- Q22. Querying the 5 Views defined in schema.sql
SELECT * FROM vw_doctor_schedule ORDER BY appointment_date DESC LIMIT 10;
SELECT * FROM vw_patient_billing_summary WHERE balance_due > 0;
SELECT * FROM vw_current_admissions;
SELECT * FROM vw_department_revenue ORDER BY total_billed_amount DESC;
SELECT * FROM vw_bed_occupancy;

-- Q23. Example Stored Procedure call (for reference - executes discharge + billing):
-- CALL sp_discharge_and_bill(16, CURDATE(), 500.00, @generated_bill_id);
-- SELECT @generated_bill_id AS new_bill_id;
