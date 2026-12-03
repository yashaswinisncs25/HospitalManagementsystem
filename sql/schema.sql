-- ============================================================================
-- Hospital Management System (HMS) - Database Schema
-- Target RDBMS: MySQL 8.0+
-- Normalization: 3NF (Third Normal Form)
-- ============================================================================

CREATE DATABASE IF NOT EXISTS hms_db
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE hms_db;

-- Drop dependent objects in reverse dependency order for clean re-runs
DROP VIEW IF EXISTS vw_bed_occupancy;
DROP VIEW IF EXISTS vw_department_revenue;
DROP VIEW IF EXISTS vw_current_admissions;
DROP VIEW IF EXISTS vw_patient_billing_summary;
DROP VIEW IF EXISTS vw_doctor_schedule;

DROP PROCEDURE IF EXISTS sp_discharge_and_bill;
DROP TRIGGER IF EXISTS trg_admission_after_insert;
DROP TRIGGER IF EXISTS trg_admission_after_update;

DROP TABLE IF EXISTS payment;
DROP TABLE IF EXISTS bill;
DROP TABLE IF EXISTS patient_lab_test;
DROP TABLE IF EXISTS lab_test;
DROP TABLE IF EXISTS prescription_medicine;
DROP TABLE IF EXISTS prescription;
DROP TABLE IF EXISTS medicine;
DROP TABLE IF EXISTS medical_record;
DROP TABLE IF EXISTS admission;
DROP TABLE IF EXISTS appointment;
DROP TABLE IF EXISTS room;
DROP TABLE IF EXISTS patient;
DROP TABLE IF EXISTS staff;
DROP TABLE IF EXISTS doctor;
DROP TABLE IF EXISTS department;

-- ============================================================================
-- 1. DEPARTMENT
-- ============================================================================
CREATE TABLE department (
    dept_id      INT AUTO_INCREMENT PRIMARY KEY,
    dept_name    VARCHAR(100) NOT NULL UNIQUE,
    floor_number INT NOT NULL CHECK (floor_number >= 0),
    phone_ext    VARCHAR(15) NOT NULL,
    description  VARCHAR(255) NULL
) ENGINE=InnoDB;

-- ============================================================================
-- 2. DOCTOR (includes self-referencing supervisor_id for hierarchy / SELF JOIN)
-- ============================================================================
CREATE TABLE doctor (
    doctor_id        INT AUTO_INCREMENT PRIMARY KEY,
    full_name        VARCHAR(100) NOT NULL,
    specialization   VARCHAR(100) NOT NULL,
    dept_id          INT NOT NULL,
    qualification    VARCHAR(100) NOT NULL,
    phone            VARCHAR(15) NOT NULL UNIQUE,
    email            VARCHAR(100) NOT NULL UNIQUE,
    consultation_fee DECIMAL(10, 2) NOT NULL CHECK (consultation_fee >= 0),
    experience_years INT NOT NULL DEFAULT 0 CHECK (experience_years >= 0),
    supervisor_id    INT NULL,
    is_active        TINYINT(1) NOT NULL DEFAULT 1,
    created_at       TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_doctor_dept
        FOREIGN KEY (dept_id) REFERENCES department(dept_id)
        ON DELETE RESTRICT ON UPDATE CASCADE,
    CONSTRAINT fk_doctor_supervisor
        FOREIGN KEY (supervisor_id) REFERENCES doctor(doctor_id)
        ON DELETE SET NULL ON UPDATE CASCADE
) ENGINE=InnoDB;

-- ============================================================================
-- 3. STAFF (Nurses, Receptionists, Lab Technicians, Pharmacists, Admins)
-- ============================================================================
CREATE TABLE staff (
    staff_id    INT AUTO_INCREMENT PRIMARY KEY,
    full_name   VARCHAR(100) NOT NULL,
    role        ENUM('Nurse', 'Receptionist', 'Lab Technician', 'Pharmacist', 'Admin') NOT NULL,
    dept_id     INT NULL,
    phone       VARCHAR(15) NOT NULL UNIQUE,
    shift       ENUM('Morning', 'Evening', 'Night') NOT NULL DEFAULT 'Morning',
    salary      DECIMAL(10, 2) NOT NULL CHECK (salary > 0),
    joined_date DATE NOT NULL,
    CONSTRAINT fk_staff_dept
        FOREIGN KEY (dept_id) REFERENCES department(dept_id)
        ON DELETE SET NULL ON UPDATE CASCADE
) ENGINE=InnoDB;

-- ============================================================================
-- 4. PATIENT
-- ============================================================================
CREATE TABLE patient (
    patient_id        INT AUTO_INCREMENT PRIMARY KEY,
    full_name         VARCHAR(100) NOT NULL,
    gender            ENUM('Male', 'Female', 'Other') NOT NULL,
    dob               DATE NOT NULL,
    blood_group       ENUM('A+', 'A-', 'B+', 'B-', 'AB+', 'AB-', 'O+', 'O-') NOT NULL,
    phone             VARCHAR(15) NOT NULL UNIQUE,
    email             VARCHAR(100) NULL,
    address           VARCHAR(255) NOT NULL,
    emergency_contact VARCHAR(15) NOT NULL,
    registered_at     DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- ============================================================================
-- 5. ROOM / BED
-- ============================================================================
CREATE TABLE room (
    room_id      INT AUTO_INCREMENT PRIMARY KEY,
    room_number  VARCHAR(20) NOT NULL UNIQUE,
    room_type    ENUM('General Ward', 'Semi-Private', 'Private', 'ICU', 'NICU') NOT NULL,
    dept_id      INT NOT NULL,
    daily_charge DECIMAL(10, 2) NOT NULL CHECK (daily_charge >= 0),
    status       ENUM('Available', 'Occupied', 'Maintenance') NOT NULL DEFAULT 'Available',
    CONSTRAINT fk_room_dept
        FOREIGN KEY (dept_id) REFERENCES department(dept_id)
        ON DELETE RESTRICT ON UPDATE CASCADE
) ENGINE=InnoDB;

-- ============================================================================
-- 6. APPOINTMENT
-- ============================================================================
CREATE TABLE appointment (
    appointment_id     INT AUTO_INCREMENT PRIMARY KEY,
    patient_id         INT NOT NULL,
    doctor_id          INT NOT NULL,
    booked_by_staff_id INT NULL,
    appointment_date   DATE NOT NULL,
    time_slot          VARCHAR(20) NOT NULL,
    reason             VARCHAR(255) NOT NULL,
    status             ENUM('Scheduled', 'Completed', 'Cancelled', 'No-Show') NOT NULL DEFAULT 'Scheduled',
    created_at         TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_appt_patient
        FOREIGN KEY (patient_id) REFERENCES patient(patient_id)
        ON DELETE RESTRICT ON UPDATE CASCADE,
    CONSTRAINT fk_appt_doctor
        FOREIGN KEY (doctor_id) REFERENCES doctor(doctor_id)
        ON DELETE RESTRICT ON UPDATE CASCADE,
    CONSTRAINT fk_appt_staff
        FOREIGN KEY (booked_by_staff_id) REFERENCES staff(staff_id)
        ON DELETE SET NULL ON UPDATE CASCADE,
    INDEX idx_appt_doc_date_slot (doctor_id, appointment_date, time_slot)
) ENGINE=InnoDB;

-- ============================================================================
-- 7. ADMISSION (In-patient stays)
-- ============================================================================
CREATE TABLE admission (
    admission_id         INT AUTO_INCREMENT PRIMARY KEY,
    patient_id           INT NOT NULL,
    doctor_id            INT NOT NULL,
    room_id              INT NOT NULL,
    admitted_by_staff_id INT NULL,
    admit_date           DATE NOT NULL,
    discharge_date       DATE NULL,
    admission_reason     VARCHAR(255) NOT NULL,
    status               ENUM('Admitted', 'Discharged') NOT NULL DEFAULT 'Admitted',
    CONSTRAINT chk_admission_dates
        CHECK (discharge_date IS NULL OR discharge_date >= admit_date),
    CONSTRAINT fk_adm_patient
        FOREIGN KEY (patient_id) REFERENCES patient(patient_id)
        ON DELETE RESTRICT ON UPDATE CASCADE,
    CONSTRAINT fk_adm_doctor
        FOREIGN KEY (doctor_id) REFERENCES doctor(doctor_id)
        ON DELETE RESTRICT ON UPDATE CASCADE,
    CONSTRAINT fk_adm_room
        FOREIGN KEY (room_id) REFERENCES room(room_id)
        ON DELETE RESTRICT ON UPDATE CASCADE,
    CONSTRAINT fk_adm_staff
        FOREIGN KEY (admitted_by_staff_id) REFERENCES staff(staff_id)
        ON DELETE SET NULL ON UPDATE CASCADE
) ENGINE=InnoDB;

-- ============================================================================
-- 8. MEDICAL_RECORD (Diagnosis & clinical notes)
-- ============================================================================
CREATE TABLE medical_record (
    record_id      INT AUTO_INCREMENT PRIMARY KEY,
    patient_id     INT NOT NULL,
    doctor_id      INT NOT NULL,
    appointment_id INT NULL,
    admission_id   INT NULL,
    visit_date     DATE NOT NULL,
    symptoms       TEXT NOT NULL,
    diagnosis      VARCHAR(200) NOT NULL,
    notes          TEXT NULL,
    CONSTRAINT fk_medrec_patient
        FOREIGN KEY (patient_id) REFERENCES patient(patient_id)
        ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT fk_medrec_doctor
        FOREIGN KEY (doctor_id) REFERENCES doctor(doctor_id)
        ON DELETE RESTRICT ON UPDATE CASCADE,
    CONSTRAINT fk_medrec_appt
        FOREIGN KEY (appointment_id) REFERENCES appointment(appointment_id)
        ON DELETE SET NULL ON UPDATE CASCADE,
    CONSTRAINT fk_medrec_adm
        FOREIGN KEY (admission_id) REFERENCES admission(admission_id)
        ON DELETE SET NULL ON UPDATE CASCADE
) ENGINE=InnoDB;

-- ============================================================================
-- 9. MEDICINE (Pharmacy inventory)
-- ============================================================================
CREATE TABLE medicine (
    medicine_id   INT AUTO_INCREMENT PRIMARY KEY,
    medicine_name VARCHAR(120) NOT NULL UNIQUE,
    category      VARCHAR(60) NOT NULL,
    manufacturer  VARCHAR(100) NOT NULL,
    unit_price    DECIMAL(10, 2) NOT NULL CHECK (unit_price > 0),
    stock_qty     INT NOT NULL DEFAULT 0 CHECK (stock_qty >= 0),
    expiry_date   DATE NOT NULL
) ENGINE=InnoDB;

-- ============================================================================
-- 10. PRESCRIPTION
-- ============================================================================
CREATE TABLE prescription (
    prescription_id INT AUTO_INCREMENT PRIMARY KEY,
    record_id       INT NOT NULL,
    patient_id      INT NOT NULL,
    doctor_id       INT NOT NULL,
    prescribed_date DATE NOT NULL,
    instructions    VARCHAR(255) NULL,
    CONSTRAINT fk_presc_record
        FOREIGN KEY (record_id) REFERENCES medical_record(record_id)
        ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT fk_presc_patient
        FOREIGN KEY (patient_id) REFERENCES patient(patient_id)
        ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT fk_presc_doctor
        FOREIGN KEY (doctor_id) REFERENCES doctor(doctor_id)
        ON DELETE RESTRICT ON UPDATE CASCADE
) ENGINE=InnoDB;

-- ============================================================================
-- 11. PRESCRIPTION_MEDICINE (Junction table resolving M:N Prescription <-> Medicine)
-- ============================================================================
CREATE TABLE prescription_medicine (
    prescription_id INT NOT NULL,
    medicine_id     INT NOT NULL,
    dosage          VARCHAR(60) NOT NULL,
    duration_days   INT NOT NULL CHECK (duration_days > 0),
    quantity        INT NOT NULL CHECK (quantity > 0),
    PRIMARY KEY (prescription_id, medicine_id),
    CONSTRAINT fk_pm_prescription
        FOREIGN KEY (prescription_id) REFERENCES prescription(prescription_id)
        ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT fk_pm_medicine
        FOREIGN KEY (medicine_id) REFERENCES medicine(medicine_id)
        ON DELETE RESTRICT ON UPDATE CASCADE
) ENGINE=InnoDB;

-- ============================================================================
-- 12. LAB_TEST (Catalog of diagnostic tests)
-- ============================================================================
CREATE TABLE lab_test (
    test_id      INT AUTO_INCREMENT PRIMARY KEY,
    test_name    VARCHAR(100) NOT NULL UNIQUE,
    category     VARCHAR(60) NOT NULL,
    normal_range VARCHAR(100) NOT NULL,
    test_cost    DECIMAL(10, 2) NOT NULL CHECK (test_cost >= 0)
) ENGINE=InnoDB;

-- ============================================================================
-- 13. PATIENT_LAB_TEST (Junction table resolving M:N Patient <-> Lab_Test)
-- ============================================================================
CREATE TABLE patient_lab_test (
    patient_test_id INT AUTO_INCREMENT PRIMARY KEY,
    patient_id      INT NOT NULL,
    doctor_id       INT NOT NULL,
    admission_id    INT NULL,
    test_id         INT NOT NULL,
    ordered_date    DATE NOT NULL,
    result_value    VARCHAR(120) NULL,
    status          ENUM('Pending', 'Completed') NOT NULL DEFAULT 'Pending',
    CONSTRAINT fk_plt_patient
        FOREIGN KEY (patient_id) REFERENCES patient(patient_id)
        ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT fk_plt_doctor
        FOREIGN KEY (doctor_id) REFERENCES doctor(doctor_id)
        ON DELETE RESTRICT ON UPDATE CASCADE,
    CONSTRAINT fk_plt_admission
        FOREIGN KEY (admission_id) REFERENCES admission(admission_id)
        ON DELETE SET NULL ON UPDATE CASCADE,
    CONSTRAINT fk_plt_test
        FOREIGN KEY (test_id) REFERENCES lab_test(test_id)
        ON DELETE RESTRICT ON UPDATE CASCADE
) ENGINE=InnoDB;

-- ============================================================================
-- 14. BILL (Itemized charges in INR)
-- ============================================================================
CREATE TABLE bill (
    bill_id          INT AUTO_INCREMENT PRIMARY KEY,
    patient_id       INT NOT NULL,
    appointment_id   INT NULL,
    admission_id     INT NULL,
    bill_date        DATE NOT NULL,
    consultation_fee DECIMAL(10, 2) NOT NULL DEFAULT 0.00 CHECK (consultation_fee >= 0),
    room_charges     DECIMAL(10, 2) NOT NULL DEFAULT 0.00 CHECK (room_charges >= 0),
    medicine_charges DECIMAL(10, 2) NOT NULL DEFAULT 0.00 CHECK (medicine_charges >= 0),
    lab_charges      DECIMAL(10, 2) NOT NULL DEFAULT 0.00 CHECK (lab_charges >= 0),
    discount         DECIMAL(10, 2) NOT NULL DEFAULT 0.00 CHECK (discount >= 0),
    total_amount     DECIMAL(10, 2) NOT NULL CHECK (total_amount >= 0),
    payment_status   ENUM('Pending', 'Partial', 'Paid') NOT NULL DEFAULT 'Pending',
    CONSTRAINT fk_bill_patient
        FOREIGN KEY (patient_id) REFERENCES patient(patient_id)
        ON DELETE RESTRICT ON UPDATE CASCADE,
    CONSTRAINT fk_bill_appointment
        FOREIGN KEY (appointment_id) REFERENCES appointment(appointment_id)
        ON DELETE SET NULL ON UPDATE CASCADE,
    CONSTRAINT fk_bill_admission
        FOREIGN KEY (admission_id) REFERENCES admission(admission_id)
        ON DELETE SET NULL ON UPDATE CASCADE
) ENGINE=InnoDB;

-- ============================================================================
-- 15. PAYMENT
-- ============================================================================
CREATE TABLE payment (
    payment_id           INT AUTO_INCREMENT PRIMARY KEY,
    bill_id              INT NOT NULL,
    received_by_staff_id INT NULL,
    payment_date         DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    amount_paid          DECIMAL(10, 2) NOT NULL CHECK (amount_paid > 0),
    payment_mode         ENUM('Cash', 'UPI', 'Card', 'NetBanking', 'Insurance') NOT NULL,
    transaction_ref      VARCHAR(80) NULL,
    CONSTRAINT fk_pay_bill
        FOREIGN KEY (bill_id) REFERENCES bill(bill_id)
        ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT fk_pay_staff
        FOREIGN KEY (received_by_staff_id) REFERENCES staff(staff_id)
        ON DELETE SET NULL ON UPDATE CASCADE
) ENGINE=InnoDB;

-- ============================================================================
-- VIEWS (5 reusable analytical & operational views)
-- ============================================================================

-- View 1: Doctor appointment schedule with patient & department info
CREATE OR REPLACE VIEW vw_doctor_schedule AS
SELECT
    a.appointment_id,
    a.appointment_date,
    a.time_slot,
    a.status AS appointment_status,
    a.reason,
    doc.doctor_id,
    doc.full_name AS doctor_name,
    doc.specialization,
    d.dept_name,
    p.patient_id,
    p.full_name AS patient_name,
    p.phone AS patient_phone
FROM appointment a
INNER JOIN doctor doc ON a.doctor_id = doc.doctor_id
INNER JOIN department d ON doc.dept_id = d.dept_id
INNER JOIN patient p ON a.patient_id = p.patient_id;

-- View 2: Patient billing summary (total billed, total paid, balance due)
CREATE OR REPLACE VIEW vw_patient_billing_summary AS
SELECT
    p.patient_id,
    p.full_name AS patient_name,
    p.phone,
    COUNT(DISTINCT b.bill_id) AS total_bills,
    COALESCE(SUM(b.total_amount), 0.00) AS total_billed,
    COALESCE(SUM(pay_agg.paid_for_bill), 0.00) AS total_paid,
    COALESCE(SUM(b.total_amount), 0.00) - COALESCE(SUM(pay_agg.paid_for_bill), 0.00) AS balance_due
FROM patient p
LEFT JOIN bill b ON p.patient_id = b.patient_id
LEFT JOIN (
    SELECT bill_id, SUM(amount_paid) AS paid_for_bill
    FROM payment
    GROUP BY bill_id
) pay_agg ON b.bill_id = pay_agg.bill_id
GROUP BY p.patient_id, p.full_name, p.phone;

-- View 3: Currently admitted patients with room & attending doctor details
CREATE OR REPLACE VIEW vw_current_admissions AS
SELECT
    adm.admission_id,
    adm.admit_date,
    DATEDIFF(CURDATE(), adm.admit_date) + 1 AS days_stayed,
    adm.admission_reason,
    p.patient_id,
    p.full_name AS patient_name,
    p.phone AS patient_phone,
    doc.doctor_id,
    doc.full_name AS doctor_name,
    d.dept_name,
    r.room_id,
    r.room_number,
    r.room_type,
    r.daily_charge
FROM admission adm
INNER JOIN patient p ON adm.patient_id = p.patient_id
INNER JOIN doctor doc ON adm.doctor_id = doc.doctor_id
INNER JOIN department d ON doc.dept_id = d.dept_id
INNER JOIN room r ON adm.room_id = r.room_id
WHERE adm.status = 'Admitted';

-- View 4: Department-wise revenue summary
CREATE OR REPLACE VIEW vw_department_revenue AS
SELECT
    d.dept_id,
    d.dept_name,
    COUNT(DISTINCT b.bill_id) AS total_bills,
    COALESCE(SUM(b.total_amount), 0.00) AS total_billed_amount,
    COALESCE(SUM(CASE WHEN b.payment_status = 'Paid' THEN b.total_amount ELSE 0 END), 0.00) AS collected_amount
FROM department d
LEFT JOIN doctor doc ON doc.dept_id = d.dept_id
LEFT JOIN (
    SELECT
        b2.bill_id,
        b2.total_amount,
        b2.payment_status,
        COALESCE(ap.doctor_id, ad.doctor_id) AS doctor_id
    FROM bill b2
    LEFT JOIN appointment ap ON b2.appointment_id = ap.appointment_id
    LEFT JOIN admission ad ON b2.admission_id = ad.admission_id
) b ON b.doctor_id = doc.doctor_id
GROUP BY d.dept_id, d.dept_name;

-- View 5: Room / Bed occupancy statistics by room type
CREATE OR REPLACE VIEW vw_bed_occupancy AS
SELECT
    room_type,
    COUNT(*) AS total_beds,
    SUM(CASE WHEN status = 'Occupied' THEN 1 ELSE 0 END) AS occupied_beds,
    SUM(CASE WHEN status = 'Available' THEN 1 ELSE 0 END) AS available_beds,
    SUM(CASE WHEN status = 'Maintenance' THEN 1 ELSE 0 END) AS maintenance_beds,
    ROUND(100.0 * SUM(CASE WHEN status = 'Occupied' THEN 1 ELSE 0 END) / COUNT(*), 1) AS occupancy_pct
FROM room
GROUP BY room_type;

-- ============================================================================
-- TRIGGERS: Automatically sync room status on admission & discharge
-- ============================================================================
DELIMITER $$

CREATE TRIGGER trg_admission_after_insert
AFTER INSERT ON admission
FOR EACH ROW
BEGIN
    IF NEW.status = 'Admitted' THEN
        UPDATE room
        SET status = 'Occupied'
        WHERE room_id = NEW.room_id;
    END IF;
END$$

CREATE TRIGGER trg_admission_after_update
AFTER UPDATE ON admission
FOR EACH ROW
BEGIN
    IF NEW.status = 'Discharged' AND OLD.status <> 'Discharged' THEN
        UPDATE room
        SET status = 'Available'
        WHERE room_id = NEW.room_id;
    ELSEIF NEW.status = 'Admitted' AND OLD.status <> 'Admitted' THEN
        UPDATE room
        SET status = 'Occupied'
        WHERE room_id = NEW.room_id;
    END IF;
END$$

-- ============================================================================
-- STORED PROCEDURE: Discharge patient and auto-generate itemized bill
-- ============================================================================
CREATE PROCEDURE sp_discharge_and_bill(
    IN  p_admission_id   INT,
    IN  p_discharge_date DATE,
    IN  p_discount       DECIMAL(10, 2),
    OUT p_new_bill_id    INT
)
BEGIN
    DECLARE v_patient_id     INT;
    DECLARE v_doctor_id      INT;
    DECLARE v_admit_date     DATE;
    DECLARE v_daily_charge   DECIMAL(10, 2);
    DECLARE v_consult_fee    DECIMAL(10, 2);
    DECLARE v_days_stayed    INT;
    DECLARE v_room_charges   DECIMAL(10, 2);
    DECLARE v_lab_charges    DECIMAL(10, 2);
    DECLARE v_med_charges    DECIMAL(10, 2);
    DECLARE v_total          DECIMAL(10, 2);

    SELECT adm.patient_id, adm.doctor_id, adm.admit_date, r.daily_charge, doc.consultation_fee
    INTO v_patient_id, v_doctor_id, v_admit_date, v_daily_charge, v_consult_fee
    FROM admission adm
    INNER JOIN room r ON adm.room_id = r.room_id
    INNER JOIN doctor doc ON adm.doctor_id = doc.doctor_id
    WHERE adm.admission_id = p_admission_id;

    -- Update admission record (trigger will mark room Available)
    UPDATE admission
    SET status = 'Discharged',
        discharge_date = p_discharge_date
    WHERE admission_id = p_admission_id;

    SET v_days_stayed = GREATEST(DATEDIFF(p_discharge_date, v_admit_date), 1);
    SET v_room_charges = v_days_stayed * v_daily_charge;

    -- Sum lab charges linked to this admission
    SELECT COALESCE(SUM(lt.test_cost), 0.00)
    INTO v_lab_charges
    FROM patient_lab_test plt
    INNER JOIN lab_test lt ON plt.test_id = lt.test_id
    WHERE plt.admission_id = p_admission_id;

    -- Sum medicine charges linked to medical records of this admission
    SELECT COALESCE(SUM(pm.quantity * m.unit_price), 0.00)
    INTO v_med_charges
    FROM medical_record mr
    INNER JOIN prescription pr ON pr.record_id = mr.record_id
    INNER JOIN prescription_medicine pm ON pm.prescription_id = pr.prescription_id
    INNER JOIN medicine m ON pm.medicine_id = m.medicine_id
    WHERE mr.admission_id = p_admission_id;

    SET v_total = GREATEST(v_consult_fee + v_room_charges + v_med_charges + v_lab_charges - COALESCE(p_discount, 0.00), 0.00);

    INSERT INTO bill (
        patient_id, appointment_id, admission_id, bill_date,
        consultation_fee, room_charges, medicine_charges, lab_charges,
        discount, total_amount, payment_status
    ) VALUES (
        v_patient_id, NULL, p_admission_id, p_discharge_date,
        v_consult_fee, v_room_charges, v_med_charges, v_lab_charges,
        COALESCE(p_discount, 0.00), v_total, 'Pending'
    );

    SET p_new_bill_id = LAST_INSERT_ID();
END$$

DELIMITER ;
