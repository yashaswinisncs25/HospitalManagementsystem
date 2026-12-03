# STEP 1 – ER Modeling & STEP 2 – Normalization (Hospital Management System)

## 1. Entity-Relationship (ER) Diagram

```mermaid
erDiagram
    DEPARTMENT ||--o{ DOCTOR : "employs"
    DEPARTMENT ||--o{ STAFF : "assigns"
    DEPARTMENT ||--o{ ROOM : "contains"
    DOCTOR ||--o{ DOCTOR : "supervises"
    PATIENT ||--o{ APPOINTMENT : "books"
    DOCTOR ||--o{ APPOINTMENT : "attends"
    STAFF ||--o{ APPOINTMENT : "schedules"
    PATIENT ||--o{ ADMISSION : "admitted_in"
    DOCTOR ||--o{ ADMISSION : "treats"
    ROOM ||--o{ ADMISSION : "allocates"
    STAFF ||--o{ ADMISSION : "processes"
    PATIENT ||--o{ MEDICAL_RECORD : "has"
    DOCTOR ||--o{ MEDICAL_RECORD : "writes"
    APPOINTMENT ||--o{ MEDICAL_RECORD : "produces"
    ADMISSION ||--o{ MEDICAL_RECORD : "documents"
    MEDICAL_RECORD ||--o{ PRESCRIPTION : "generates"
    PATIENT ||--o{ PRESCRIPTION : "receives"
    DOCTOR ||--o{ PRESCRIPTION : "issues"
    PRESCRIPTION ||--|{ PRESCRIPTION_MEDICINE : "contains"
    MEDICINE ||--o{ PRESCRIPTION_MEDICINE : "prescribed_in"
    PATIENT ||--o{ PATIENT_LAB_TEST : "undergoes"
    DOCTOR ||--o{ PATIENT_LAB_TEST : "orders"
    ADMISSION ||--o{ PATIENT_LAB_TEST : "includes"
    LAB_TEST ||--o{ PATIENT_LAB_TEST : "instantiates"
    PATIENT ||--o{ BILL : "billed_to"
    APPOINTMENT ||--o{ BILL : "billed_for"
    ADMISSION ||--o{ BILL : "billed_for"
    BILL ||--o{ PAYMENT : "settled_by"
    STAFF ||--o{ PAYMENT : "collects"

    DEPARTMENT {
        int dept_id PK
        string dept_name UK
        int floor_number
        string phone_ext
        string description
    }
    DOCTOR {
        int doctor_id PK
        string full_name
        string specialization
        int dept_id FK
        string qualification
        string phone UK
        string email UK
        decimal consultation_fee
        int experience_years
        int supervisor_id FK
        tinyint is_active
    }
    STAFF {
        int staff_id PK
        string full_name
        string role
        int dept_id FK
        string phone UK
        string shift
        decimal salary
        date joined_date
    }
    PATIENT {
        int patient_id PK
        string full_name
        string gender
        date dob
        string blood_group
        string phone UK
        string email
        string address
        string emergency_contact
    }
    ROOM {
        int room_id PK
        string room_number UK
        string room_type
        int dept_id FK
        decimal daily_charge
        string status
    }
    APPOINTMENT {
        int appointment_id PK
        int patient_id FK
        int doctor_id FK
        int booked_by_staff_id FK
        date appointment_date
        string time_slot
        string reason
        string status
    }
    ADMISSION {
        int admission_id PK
        int patient_id FK
        int doctor_id FK
        int room_id FK
        int admitted_by_staff_id FK
        date admit_date
        date discharge_date
        string admission_reason
        string status
    }
    MEDICAL_RECORD {
        int record_id PK
        int patient_id FK
        int doctor_id FK
        int appointment_id FK
        int admission_id FK
        date visit_date
        string symptoms
        string diagnosis
    }
    PRESCRIPTION {
        int prescription_id PK
        int record_id FK
        int patient_id FK
        int doctor_id FK
        date prescribed_date
        string instructions
    }
    MEDICINE {
        int medicine_id PK
        string medicine_name UK
        string category
        string manufacturer
        decimal unit_price
        int stock_qty
        date expiry_date
    }
    PRESCRIPTION_MEDICINE {
        int prescription_id PK,FK
        int medicine_id PK,FK
        string dosage
        int duration_days
        int quantity
    }
    LAB_TEST {
        int test_id PK
        string test_name UK
        string category
        string normal_range
        decimal test_cost
    }
    PATIENT_LAB_TEST {
        int patient_test_id PK
        int patient_id FK
        int doctor_id FK
        int admission_id FK
        int test_id FK
        date ordered_date
        string result_value
        string status
    }
    BILL {
        int bill_id PK
        int patient_id FK
        int appointment_id FK
        int admission_id FK
        date bill_date
        decimal consultation_fee
        decimal room_charges
        decimal medicine_charges
        decimal lab_charges
        decimal discount
        decimal total_amount
        string payment_status
    }
    PAYMENT {
        int payment_id PK
        int bill_id FK
        int received_by_staff_id FK
        datetime payment_date
        decimal amount_paid
        string payment_mode
        string transaction_ref
    }
```

### Relationship Descriptions & Cardinalities
1. **Department → Doctor (`1:N`)**: Each department employs one or more doctors; each doctor belongs to exactly one department (`doctor.dept_id`).
2. **Doctor → Doctor (`1:N` recursive / self-referencing)**: A senior consultant may supervise zero or more junior doctors (`doctor.supervisor_id`).
3. **Department → Staff (`1:N`)**: A department can have many nurses/technicians/receptionists; hospital-wide admins can have `dept_id = NULL`.
4. **Department → Room (`1:N`)**: Each department manages one or more ward/ICU/private rooms (`room.dept_id`).
5. **Patient ↔ Doctor via Appointment (`M:N` resolved as `1:N` + `1:N`)**: A patient can book many appointments across different doctors, and a doctor sees many patients. `APPOINTMENT` stores `appointment_date`, `time_slot`, `reason`, and `status`.
6. **Patient ↔ Doctor ↔ Room via Admission (`1:N`)**: A patient may be admitted multiple times over time; each admission assigns one attending doctor and one room/bed.
7. **Patient & Doctor → Medical_Record (`1:N`)**: Each clinical encounter (outpatient appointment or inpatient admission) produces diagnosis and symptom records.
8. **Medical_Record → Prescription (`1:N`)**: A clinical diagnosis can result in one or more prescriptions.
9. **Prescription ↔ Medicine (`M:N` resolved via `PRESCRIPTION_MEDICINE`)**: One prescription can include multiple medicines, and one medicine can appear on many prescriptions. The junction table `PRESCRIPTION_MEDICINE` has composite PK `(prescription_id, medicine_id)` plus `dosage`, `duration_days`, and `quantity`.
10. **Patient ↔ Lab_Test (`M:N` resolved via `PATIENT_LAB_TEST`)**: A patient can undergo many lab tests, and a lab test is ordered for many patients. `PATIENT_LAB_TEST` captures `ordered_date`, `result_value`, and `status`.
11. **Patient / Appointment / Admission → Bill (`1:N`)**: A bill belongs to one patient and optionally links to an appointment or admission, storing itemized totals.
12. **Bill → Payment (`1:N`)**: A single bill can be paid in full or via multiple partial installments (`Cash`, `UPI`, `Card`, `NetBanking`, `Insurance`).

---

## 2. Normalization (UNF → 1NF → 2NF → 3NF)

### Unnormalized Form (UNF): Single "Patient Visit Sheet"
Imagine a spreadsheet kept at a hospital reception desk:

`Visit_Sheet(visit_id, visit_date, patient_name, patient_phone, patient_dob, patient_address, doctor_name, doctor_phone, dept_name, dept_floor, room_number, room_type, daily_charge, diagnosis, medicines_list, lab_tests_list, total_bill, payment_mode)`

Where `medicines_list` contains repeating groups like `"Dolo 650 (10 tabs @ ₹3.50), Pan 40 (7 tabs @ ₹11.50)"` and `lab_tests_list` contains `"CBC (₹450), ECG (₹500)"`.

**Anomalies in UNF:**
- **Insertion Anomaly:** Cannot add a new medicine or new doctor until a patient visit exists.
- **Update Anomaly:** Changing Cardiology's floor or a doctor's phone requires updating hundreds of visit rows.
- **Deletion Anomaly:** Deleting a patient's only visit deletes all information about that doctor, department, or medicine.

### Step 1: First Normal Form (1NF)
**Rule:** Eliminate repeating groups and multi-valued attributes; every cell must hold an atomic value and the table must have a primary key.

- Split repeating `medicines_list` and `lab_tests_list` into separate rows or child tables so each medicine and lab test is atomic.
- Composite key for a combined flat visit-line table would be `(visit_id, medicine_id, test_id)`.

**Remaining Problem:** Non-key attributes depend on only *part* of the composite key (partial dependencies) and on other non-key attributes (transitive dependencies).

### Step 2: Second Normal Form (2NF)
**Rule:** Must be in 1NF and have **no partial dependencies** (every non-prime attribute must be fully functionally dependent on the whole primary key).

**Functional Dependencies Identified:**
- `patient_id → patient_name, gender, dob, blood_group, phone, email, address, emergency_contact`
- `doctor_id → full_name, specialization, dept_id, qualification, phone, email, consultation_fee`
- `prescription_id → record_id, patient_id, doctor_id, prescribed_date`
- `medicine_id → medicine_name, category, manufacturer, unit_price, stock_qty, expiry_date`
- `(prescription_id, medicine_id) → dosage, duration_days, quantity`
- `test_id → test_name, category, normal_range, test_cost`

**Action Taken (2NF Decomposition):**
- Separated `PATIENT`, `DOCTOR`, `ROOM`, `MEDICINE`, `LAB_TEST`, `PRESCRIPTION`, `PRESCRIPTION_MEDICINE`, and `PATIENT_LAB_TEST` so attributes like `medicine_name` and `unit_price` depend only on `medicine_id`, while `dosage` and `quantity` depend on the full composite key `(prescription_id, medicine_id)`.

**Anomalies Removed:** You can now update a medicine's `unit_price` in one place (`MEDICINE`) without touching every prescription row.

### Step 3: Third Normal Form (3NF)
**Rule:** Must be in 2NF and have **no transitive dependencies** (no non-key attribute may determine another non-key attribute: $A \rightarrow B \rightarrow C$ where $B$ is not a candidate key).

**Transitive Dependencies Removed:**
1. In `DOCTOR`: `doctor_id → dept_id → dept_name, floor_number, phone_ext`.
   - Extracted `DEPARTMENT(dept_id, dept_name, floor_number, phone_ext, description)` and kept only `dept_id` (FK) in `DOCTOR`.
2. In `ADMISSION`: `admission_id → room_id → room_number, room_type, daily_charge`.
   - Extracted `ROOM(room_id, room_number, room_type, dept_id, daily_charge, status)` and kept only `room_id` (FK) in `ADMISSION`.
3. In `BILL`: `bill_id → patient_id → patient_name, patient_phone`.
   - `BILL` stores only `patient_id` (FK), eliminating duplicated patient contact fields.
4. In `PAYMENT`: Separated `PAYMENT(payment_id, bill_id, amount_paid, payment_mode, ...)` from `BILL` so multiple payments per bill do not repeat bill totals.

### Final Set of 3NF Tables (15 Tables)
1. `department(dept_id, dept_name, floor_number, phone_ext, description)`
2. `doctor(doctor_id, full_name, specialization, dept_id, qualification, phone, email, consultation_fee, experience_years, supervisor_id, is_active, created_at)`
3. `staff(staff_id, full_name, role, dept_id, phone, shift, salary, joined_date)`
4. `patient(patient_id, full_name, gender, dob, blood_group, phone, email, address, emergency_contact, registered_at)`
5. `room(room_id, room_number, room_type, dept_id, daily_charge, status)`
6. `appointment(appointment_id, patient_id, doctor_id, booked_by_staff_id, appointment_date, time_slot, reason, status, created_at)`
7. `admission(admission_id, patient_id, doctor_id, room_id, admitted_by_staff_id, admit_date, discharge_date, admission_reason, status)`
8. `medical_record(record_id, patient_id, doctor_id, appointment_id, admission_id, visit_date, symptoms, diagnosis, notes)`
9. `medicine(medicine_id, medicine_name, category, manufacturer, unit_price, stock_qty, expiry_date)`
10. `prescription(prescription_id, record_id, patient_id, doctor_id, prescribed_date, instructions)`
11. `prescription_medicine(prescription_id, medicine_id, dosage, duration_days, quantity)`
12. `lab_test(test_id, test_name, category, normal_range, test_cost)`
13. `patient_lab_test(patient_test_id, patient_id, doctor_id, admission_id, test_id, ordered_date, result_value, status)`
14. `bill(bill_id, patient_id, appointment_id, admission_id, bill_date, consultation_fee, room_charges, medicine_charges, lab_charges, discount, total_amount, payment_status)`
15. `payment(payment_id, bill_id, received_by_staff_id, payment_date, amount_paid, payment_mode, transaction_ref)`
