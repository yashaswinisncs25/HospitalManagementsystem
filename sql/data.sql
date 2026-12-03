-- ============================================================================
-- Hospital Management System (HMS) - Sample Fictional Data
-- Region: Bengaluru, Karnataka | Currency: INR (₹)
-- ============================================================================

USE hms_db;

-- ----------------------------------------------------------------------------
-- 1. DEPARTMENTS (8)
-- ----------------------------------------------------------------------------
INSERT INTO department (dept_name, floor_number, phone_ext, description) VALUES
('General Medicine', 1, '101', 'Primary adult healthcare, fever clinic, and chronic illness management'),
('Cardiology', 2, '201', 'Heart care, ECG, echocardiography, and interventional cardiology'),
('Orthopedics', 2, '205', 'Bone, joint, spine trauma, and sports injury care'),
('Pediatrics', 3, '301', 'Child and adolescent medical care and immunization'),
('Gynecology & Obstetrics', 3, '305', 'Women health, maternity care, and neonatal coordination'),
('Neurology', 4, '401', 'Brain, spinal cord, stroke, and nerve disorder treatment'),
('Dermatology', 1, '108', 'Skin, hair, allergy, and clinical dermatology'),
('ENT', 4, '408', 'Ear, nose, throat, and head-neck outpatient and surgical care');

-- ----------------------------------------------------------------------------
-- 2. DOCTORS (16 - Senior consultants first, then junior doctors with supervisor_id)
-- ----------------------------------------------------------------------------
INSERT INTO doctor (full_name, specialization, dept_id, qualification, phone, email, consultation_fee, experience_years, supervisor_id) VALUES
('Dr. Rajeshwari Kulkarni', 'Internal Medicine', 1, 'MBBS, MD (General Medicine)', '9845011001', 'rajeshwari.k@hmsblr.in', 600.00, 18, NULL),
('Dr. Arvind Narayanan', 'Interventional Cardiology', 2, 'MBBS, MD, DM (Cardiology)', '9845011002', 'arvind.n@hmsblr.in', 1200.00, 20, NULL),
('Dr. Suresh Babu Gowda', 'Joint Replacement', 3, 'MBBS, MS (Orthopedics)', '9845011003', 'suresh.gowda@hmsblr.in', 900.00, 16, NULL),
('Dr. Meenakshi Deshmukh', 'Neonatology & Pediatrics', 4, 'MBBS, MD (Pediatrics)', '9845011004', 'meenakshi.d@hmsblr.in', 700.00, 15, NULL),
('Dr. Kavitha Subramanian', 'High-Risk Obstetrics', 5, 'MBBS, MS (OBG)', '9845011005', 'kavitha.s@hmsblr.in', 850.00, 17, NULL),
('Dr. Vikramaditya Rao', 'Stroke & Epilepsy', 6, 'MBBS, MD, DM (Neurology)', '9845011006', 'vikram.rao@hmsblr.in', 1300.00, 19, NULL),
('Dr. Ananya Hegde', 'Clinical Dermatology', 7, 'MBBS, MD (DVL)', '9845011007', 'ananya.hegde@hmsblr.in', 650.00, 12, NULL),
('Dr. Pradeep Shenoy', 'Otology & Sinus Surgery', 8, 'MBBS, MS (ENT)', '9845011008', 'pradeep.shenoy@hmsblr.in', 750.00, 14, NULL),
('Dr. Karthikeya Murthy', 'Diabetology', 1, 'MBBS, MD (General Medicine)', '9845011009', 'karthik.murthy@hmsblr.in', 550.00, 7, 1),
('Dr. Sneha Venkatesh', 'General Physician', 1, 'MBBS, DNB (Medicine)', '9845011010', 'sneha.v@hmsblr.in', 500.00, 5, 1),
('Dr. Rohan Deshpande', 'Non-Invasive Cardiology', 2, 'MBBS, MD, DNB (Cardiology)', '9845011011', 'rohan.d@hmsblr.in', 950.00, 8, 2),
('Dr. Nikhil Shetty', 'Sports Orthopedics', 3, 'MBBS, DNB (Ortho)', '9845011012', 'nikhil.shetty@hmsblr.in', 750.00, 6, 3),
('Dr. Divya Chandrasekhar', 'Pediatric Pulmonology', 4, 'MBBS, DCH, DNB', '9845011013', 'divya.c@hmsblr.in', 600.00, 6, 4),
('Dr. Shalini Nair', 'Gynecology', 5, 'MBBS, DGO, MS', '9845011014', 'shalini.nair@hmsblr.in', 700.00, 8, 5),
('Dr. Siddharth Menon', 'Neurophysiology', 6, 'MBBS, MD, DM (Neuro)', '9845011015', 'siddharth.m@hmsblr.in', 1000.00, 7, 6),
('Dr. Pooja Bhat', 'Cosmetic Dermatology', 7, 'MBBS, DDVL', '9845011016', 'pooja.bhat@hmsblr.in', 600.00, 4, 7);

-- ----------------------------------------------------------------------------
-- 3. STAFF (10)
-- ----------------------------------------------------------------------------
INSERT INTO staff (full_name, role, dept_id, phone, shift, salary, joined_date) VALUES
('Lakshmi Devi R', 'Nurse', 1, '9900122001', 'Morning', 34000.00, '2021-03-15'),
('Manjunath K', 'Receptionist', 1, '9900122002', 'Morning', 26000.00, '2022-06-01'),
('Rekha Kumari S', 'Nurse', 2, '9900122003', 'Evening', 36000.00, '2020-11-10'),
('Harishankar P', 'Lab Technician', 1, '9900122004', 'Morning', 31000.00, '2021-08-20'),
('Nandini Prabhu', 'Pharmacist', 1, '9900122005', 'Morning', 33000.00, '2022-01-12'),
('Vinayaka Hegde', 'Receptionist', 2, '9900122006', 'Evening', 25500.00, '2023-02-14'),
('Deepika Ramesh', 'Nurse', 4, '9900122007', 'Night', 35000.00, '2021-07-05'),
('Santhosh Kumar B', 'Lab Technician', 6, '9900122008', 'Evening', 32000.00, '2022-09-18'),
('Geetha Krishnan', 'Nurse', 5, '9900122009', 'Morning', 37000.00, '2019-05-22'),
('Raghavendra Joshi', 'Admin', NULL, '9900122010', 'Morning', 48000.00, '2018-04-01');

-- ----------------------------------------------------------------------------
-- 4. ROOMS / BEDS (20)
-- Note: Trigger trg_admission_after_insert automatically marks occupied rooms!
-- ----------------------------------------------------------------------------
INSERT INTO room (room_number, room_type, dept_id, daily_charge, status) VALUES
('GW-101', 'General Ward', 1, 1200.00, 'Available'),
('GW-102', 'General Ward', 1, 1200.00, 'Available'),
('GW-103', 'General Ward', 3, 1200.00, 'Available'),
('GW-104', 'General Ward', 4, 1200.00, 'Available'),
('SP-201', 'Semi-Private', 1, 2500.00, 'Available'),
('SP-202', 'Semi-Private', 2, 2800.00, 'Available'),
('SP-203', 'Semi-Private', 3, 2500.00, 'Available'),
('SP-204', 'Semi-Private', 5, 2600.00, 'Available'),
('PR-301', 'Private', 1, 4500.00, 'Available'),
('PR-302', 'Private', 2, 4800.00, 'Available'),
('PR-303', 'Private', 3, 4500.00, 'Available'),
('PR-304', 'Private', 5, 4600.00, 'Available'),
('PR-305', 'Private', 6, 4800.00, 'Available'),
('PR-306', 'Private', 8, 4200.00, 'Available'),
('ICU-401', 'ICU', 2, 8500.00, 'Available'),
('ICU-402', 'ICU', 2, 8500.00, 'Available'),
('ICU-403', 'ICU', 6, 9000.00, 'Available'),
('ICU-404', 'ICU', 1, 8000.00, 'Available'),
('NICU-301', 'NICU', 4, 7500.00, 'Available'),
('GW-105', 'General Ward', 7, 1200.00, 'Maintenance');

-- ----------------------------------------------------------------------------
-- 5. PATIENTS (42 - Realistic Indian names & Bengaluru addresses)
-- ----------------------------------------------------------------------------
INSERT INTO patient (full_name, gender, dob, blood_group, phone, email, address, emergency_contact, registered_at) VALUES
('Aarav Sharma', 'Male', '1992-04-14', 'O+', '9880100001', 'aarav.sharma@example.in', '12th Main, Indiranagar, Bengaluru 560038', '9880200001', '2026-01-10 09:15:00'),
('Anjali Nair', 'Female', '1988-09-21', 'A+', '9880100002', 'anjali.nair@example.in', '4th Block, Koramangala, Bengaluru 560034', '9880200002', '2026-01-14 10:30:00'),
('Rohan Deshpande', 'Male', '1979-11-03', 'B+', '9880100003', 'rohan.d@example.in', '3rd Block, Jayanagar, Bengaluru 560011', '9880200003', '2026-01-22 11:00:00'),
('Priya Venkatesh', 'Female', '1995-02-18', 'AB+', '9880100004', 'priya.v@example.in', 'ITPL Main Rd, Whitefield, Bengaluru 560066', '9880200004', '2026-02-02 14:20:00'),
('Siddharth Kulkarni', 'Male', '1965-07-29', 'O-', '9880100005', 'siddharth.k@example.in', '8th Cross, Malleshwaram, Bengaluru 560003', '9880200005', '2026-02-11 08:45:00'),
('Kavya Hegde', 'Female', '2001-06-12', 'A-', '9880100006', 'kavya.hegde@example.in', 'Sector 2, HSR Layout, Bengaluru 560102', '9880200006', '2026-02-18 16:10:00'),
('Manish Agarwal', 'Male', '1984-12-05', 'B+', '9880100007', 'manish.a@example.in', '1st Stage, BTM Layout, Bengaluru 560068', '9880200007', '2026-03-04 09:50:00'),
('Deepa Rajagopal', 'Female', '1972-03-25', 'O+', '9880100008', 'deepa.r@example.in', '5th Phase, JP Nagar, Bengaluru 560078', '9880200008', '2026-03-12 10:15:00'),
('Vikas Gowda', 'Male', '1990-08-09', 'A+', '9880100009', 'vikas.gowda@example.in', '2nd Stage, Rajajinagar, Bengaluru 560010', '9880200009', '2026-03-19 12:30:00'),
('Neha Chawla', 'Female', '1998-01-30', 'B-', '9880100010', 'neha.chawla@example.in', 'Outer Ring Rd, Bellandur, Bengaluru 560103', '9880200010', '2026-04-01 11:20:00'),
('Suresh Iyer', 'Male', '1958-05-17', 'O+', '9880100011', 'suresh.iyer@example.in', 'Bull Temple Rd, Basavanagudi, Bengaluru 560004', '9880200011', '2026-04-10 08:30:00'),
('Latha Ramamurthy', 'Female', '1969-10-11', 'A+', '9880100012', 'latha.r@example.in', '2nd Block, RT Nagar, Bengaluru 560032', '9880200012', '2026-04-18 15:05:00'),
('Pranav Joshi', 'Male', '2016-07-22', 'B+', '9880100013', 'pranav.parent@example.in', 'Yelahanka New Town, Bengaluru 560064', '9880200013', '2026-05-03 10:40:00'),
('Shreya Menon', 'Female', '1993-11-19', 'O+', '9880100014', 'shreya.menon@example.in', '1st Block, Kalyan Nagar, Bengaluru 560043', '9880200014', '2026-05-14 13:15:00'),
('Arjun Malhotra', 'Male', '1987-03-08', 'AB-', '9880100015', 'arjun.m@example.in', '100 Feet Rd, Indiranagar, Bengaluru 560038', '9880200015', '2026-05-25 17:00:00'),
('Meera Krishnan', 'Female', '1991-08-27', 'A+', '9880100016', 'meera.k@example.in', 'Sarjapur Main Rd, Bengaluru 560035', '9880200016', '2026-06-05 09:20:00'),
('Harishankar Bhat', 'Male', '1961-01-15', 'B+', '9880100017', 'harish.bhat@example.in', '3rd Stage, Banashankari, Bengaluru 560085', '9880200017', '2026-06-15 11:45:00'),
('Pooja Shetty', 'Female', '1996-05-04', 'O+', '9880100018', 'pooja.shetty@example.in', 'Marathahalli Bridge Rd, Bengaluru 560037', '9880200018', '2026-06-27 14:50:00'),
('Nikhil Verma', 'Male', '1982-09-13', 'A+', '9880100019', 'nikhil.verma@example.in', 'Electronic City Phase 1, Bengaluru 560100', '9880200019', '2026-07-08 10:00:00'),
('Divya Prakash', 'Female', '1999-12-28', 'B+', '9880100020', 'divya.p@example.in', '6th Block, Koramangala, Bengaluru 560095', '9880200020', '2026-07-19 16:25:00'),
('Ramesh Chandra', 'Male', '1954-02-06', 'O+', '9880100021', 'ramesh.c@example.in', 'Sadashivanagar, Bengaluru 560080', '9880200021', '2026-07-29 09:10:00'),
('Swathi Murthy', 'Female', '1989-04-23', 'AB+', '9880100022', 'swathi.m@example.in', 'Vijayanagar 2nd Stage, Bengaluru 560040', '9880200022', '2026-08-06 11:30:00'),
('Kiran Kumar S', 'Male', '1994-06-17', 'B+', '9880100023', 'kiran.ks@example.in', 'Hebbal Kempapura, Bengaluru 560024', '9880200023', '2026-08-14 15:40:00'),
('Bhavana Rao', 'Female', '1977-10-02', 'A+', '9880100024', 'bhavana.rao@example.in', '7th Block, Jayanagar, Bengaluru 560070', '9880200024', '2026-08-24 10:15:00'),
('Aditi Sen', 'Female', '2019-03-11', 'O+', '9880100025', 'aditi.parent@example.in', 'Brookefield, Kundalahalli, Bengaluru 560037', '9880200025', '2026-09-02 12:00:00'),
('Varun Srinivasan', 'Male', '1986-07-08', 'O-', '9880100026', 'varun.s@example.in', 'Domlur Layout, Bengaluru 560071', '9880200026', '2026-09-11 09:30:00'),
('Nandita Gupta', 'Female', '1990-01-19', 'A-', '9880100027', 'nandita.g@example.in', 'Kadugodi, Whitefield, Bengaluru 560067', '9880200027', '2026-09-20 14:10:00'),
('Gautam Bhatia', 'Male', '1975-08-14', 'B+', '9880100028', 'gautam.b@example.in', 'Richmond Town, Bengaluru 560025', '9880200028', '2026-09-28 11:05:00'),
('Pallavi Deshmukh', 'Female', '1983-05-26', 'O+', '9880100029', 'pallavi.d@example.in', 'Bannerghatta Rd, Arekere, Bengaluru 560076', '9880200029', '2026-10-05 10:25:00'),
('Chetan Reddy', 'Male', '1997-11-30', 'A+', '9880100030', 'chetan.r@example.in', 'Banaswadi Main Rd, Bengaluru 560043', '9880200030', '2026-10-12 16:45:00'),
('Rekha Subbiah', 'Female', '1967-04-07', 'B-', '9880100031', 'rekha.s@example.in', 'Ulsoor Lake Rd, Bengaluru 560008', '9880200031', '2026-10-19 09:55:00'),
('Abhishek Tiwari', 'Male', '1991-02-15', 'O+', '9880100032', 'abhishek.t@example.in', 'Sector 6, HSR Layout, Bengaluru 560102', '9880200032', '2026-10-27 13:30:00'),
('Ishaan Kapoor', 'Male', '2021-09-09', 'A+', '9880100033', 'ishaan.parent@example.in', 'Frazer Town, Bengaluru 560005', '9880200033', '2026-11-02 10:20:00'),
('Tanvi Kulkarni', 'Female', '1994-12-21', 'AB+', '9880100034', 'tanvi.k@example.in', 'Kengeri Satellite Town, Bengaluru 560060', '9880200034', '2026-11-08 11:10:00'),
('Mohan Lalwani', 'Male', '1963-06-03', 'B+', '9880100035', 'mohan.l@example.in', 'MG Road, Shivajinagar, Bengaluru 560001', '9880200035', '2026-11-12 08:50:00'),
('Aishwarya Kamath', 'Female', '1988-03-16', 'O+', '9880100036', 'aishwarya.k@example.in', 'Malleshwaram 15th Cross, Bengaluru 560055', '9880200036', '2026-11-16 15:20:00'),
('Tarun Bansal', 'Male', '1980-07-24', 'A+', '9880100037', 'tarun.b@example.in', 'Mahadevapura, Bengaluru 560048', '9880200037', '2026-11-20 12:40:00'),
('Vidya Shankar', 'Female', '1974-09-12', 'O-', '9880100038', 'vidya.s@example.in', 'Rajarajeshwari Nagar, Bengaluru 560098', '9880200038', '2026-11-24 10:00:00'),
('Sandeep Nayak', 'Male', '1996-01-28', 'B+', '9880100039', 'sandeep.n@example.in', 'Peenya 2nd Stage, Bengaluru 560058', '9880200039', '2026-11-27 14:05:00'),
('Ritika Banerjee', 'Female', '1992-05-09', 'A+', '9880100040', 'ritika.b@example.in', 'Hennur Main Rd, Bengaluru 560043', '9880200040', '2026-11-30 09:40:00'),
('Devansh Patel', 'Male', '2014-11-18', 'O+', '9880100041', 'devansh.parent@example.in', '1st Block, Koramangala, Bengaluru 560034', '9880200041', '2026-12-01 11:15:00'),
('Sameer Kulkarni', 'Male', '1985-10-25', 'B+', '9880100042', 'sameer.k@example.in', '1st Stage, Indiranagar, Bengaluru 560038', '9880200042', '2026-12-02 16:00:00');

-- ----------------------------------------------------------------------------
-- 6. APPOINTMENTS (55 - Spanning 2026 + 6 scheduled for CURDATE())
-- ----------------------------------------------------------------------------
INSERT INTO appointment (patient_id, doctor_id, booked_by_staff_id, appointment_date, time_slot, reason, status) VALUES
(1, 1, 2, '2026-01-12', '09:30 AM', 'Persistent high fever and body ache', 'Completed'),
(2, 5, 2, '2026-01-16', '10:00 AM', 'Routine prenatal checkup', 'Completed'),
(3, 2, 6, '2026-01-25', '11:00 AM', 'Chest tightness on exertion', 'Completed'),
(4, 7, 2, '2026-02-04', '02:00 PM', 'Allergic skin rash on arms', 'Completed'),
(5, 2, 6, '2026-02-12', '09:00 AM', 'Hypertension follow-up and ECG', 'Completed'),
(6, 8, 2, '2026-02-20', '03:00 PM', 'Sinus headache and ear fullness', 'Completed'),
(7, 9, 2, '2026-03-05', '10:30 AM', 'Fasting sugar check and diet review', 'Completed'),
(8, 3, 6, '2026-03-14', '11:30 AM', 'Chronic knee joint pain', 'Completed'),
(9, 12, 2, '2026-03-21', '04:00 PM', 'Ankle sprain during badminton', 'Completed'),
(10, 14, 2, '2026-04-02', '10:00 AM', 'Irregular cycle consultation', 'Completed'),
(11, 2, 6, '2026-04-11', '09:30 AM', 'Palpitations and dizziness', 'Completed'),
(12, 6, 6, '2026-04-19', '12:00 PM', 'Recurrent migraine episodes', 'Completed'),
(13, 4, 2, '2026-05-04', '09:00 AM', 'Seasonal cough and wheezing', 'Completed'),
(14, 1, 2, '2026-05-15', '10:00 AM', 'Acidity and abdominal discomfort', 'Completed'),
(15, 3, 6, '2026-05-26', '02:30 PM', 'Lower back stiffness', 'Completed'),
(16, 5, 2, '2026-06-06', '11:00 AM', 'Second trimester ultrasound review', 'Completed'),
(17, 11, 6, '2026-06-16', '09:30 AM', 'Post-angioplasty review', 'Completed'),
(18, 16, 2, '2026-06-28', '04:30 PM', 'Acne and pigmentation care', 'Completed'),
(19, 9, 2, '2026-07-09', '10:00 AM', 'HbA1c follow-up', 'Completed'),
(20, 8, 6, '2026-07-20', '03:30 PM', 'Sore throat and tonsillitis', 'Completed'),
(21, 6, 6, '2026-07-30', '11:00 AM', 'Hand tremor evaluation', 'Completed'),
(22, 10, 2, '2026-08-07', '09:30 AM', 'Dengue fever screening', 'Completed'),
(23, 12, 6, '2026-08-15', '02:00 PM', 'Shoulder dislocation follow-up', 'Completed'),
(24, 1, 2, '2026-08-25', '10:30 AM', 'Thyroid and fatigue check', 'Completed'),
(25, 13, 2, '2026-09-03', '09:00 AM', 'Pediatric vaccination & checkup', 'Completed'),
(26, 15, 6, '2026-09-12', '12:30 PM', 'Cervical radiculopathy evaluation', 'Completed'),
(27, 7, 2, '2026-09-21', '03:00 PM', 'Eczema flare-up', 'Completed'),
(28, 2, 6, '2026-09-29', '10:00 AM', 'Annual cardiac preventive check', 'Completed'),
(29, 14, 2, '2026-10-06', '11:30 AM', 'PCOS management review', 'Completed'),
(30, 10, 2, '2026-10-13', '09:30 AM', 'Viral upper respiratory infection', 'Completed'),
(31, 3, 6, '2026-10-20', '02:30 PM', 'Osteoarthritis physiotherapy plan', 'Completed'),
(32, 9, 2, '2026-10-28', '10:30 AM', 'Borderline hypertension check', 'Completed'),
(33, 4, 2, '2026-11-03', '09:30 AM', 'High fever and rash in child', 'Completed'),
(34, 8, 6, '2026-11-09', '04:00 PM', 'Allergic rhinitis', 'Completed'),
(35, 2, 6, '2026-11-13', '10:30 AM', 'Shortness of breath on stairs', 'Completed'),
(36, 5, 2, '2026-11-17', '11:00 AM', 'Routine obstetric consultation', 'Completed'),
(37, 11, 6, '2026-11-21', '09:00 AM', 'Cholesterol and lipid profile review', 'Completed'),
(38, 6, 6, '2026-11-25', '03:00 PM', 'Vertigo and balance check', 'Completed'),
(39, 1, 2, '2026-11-28', '10:00 AM', 'Acute gastroenteritis', 'Completed'),
(40, 7, 2, '2026-11-30', '02:00 PM', 'Fungal skin infection', 'Completed'),
(41, 13, 2, '2026-12-01', '09:30 AM', 'Asthma inhaler review', 'Completed'),
(42, 10, 6, '2026-12-01', '11:00 AM', 'Weakness and low BP', 'Completed'),
(1, 9, 2, '2026-12-02', '10:00 AM', 'Follow-up blood sugar report', 'Completed'),
(3, 11, 6, '2026-12-02', '11:30 AM', 'Stress test evaluation', 'Cancelled'),
(7, 1, 2, '2026-12-02', '03:00 PM', 'Routine general health check', 'No-Show'),
(10, 5, 2, DATE_SUB(CURDATE(), INTERVAL 1 DAY), '10:30 AM', 'Ultrasound follow-up', 'Completed'),
(14, 1, 2, DATE_SUB(CURDATE(), INTERVAL 1 DAY), '02:00 PM', 'Gastritis follow-up', 'Completed'),
(19, 9, 6, DATE_SUB(CURDATE(), INTERVAL 1 DAY), '04:00 PM', 'Diabetes medication titration', 'Scheduled'),
(22, 1, 2, CURDATE(), '09:30 AM', 'Post-dengue platelet review', 'Scheduled'),
(24, 2, 6, CURDATE(), '10:00 AM', 'Blood pressure & ECG review', 'Scheduled'),
(26, 6, 6, CURDATE(), '10:30 AM', 'Neck pain & MRI review', 'Scheduled'),
(30, 3, 2, CURDATE(), '11:30 AM', 'Right wrist fracture check', 'Scheduled'),
(34, 8, 2, CURDATE(), '02:30 PM', 'Deviated septum evaluation', 'Scheduled'),
(41, 4, 6, CURDATE(), '04:00 PM', 'Pediatric cough follow-up', 'Scheduled'),
(42, 10, 2, DATE_ADD(CURDATE(), INTERVAL 1 DAY), '09:30 AM', 'General wellness consultation', 'Scheduled');

-- ----------------------------------------------------------------------------
-- 7. ADMISSIONS (22 - 15 Discharged + 7 Currently Admitted in distinct rooms)
-- ----------------------------------------------------------------------------
INSERT INTO admission (patient_id, doctor_id, room_id, admitted_by_staff_id, admit_date, discharge_date, admission_reason, status) VALUES
-- 15 Discharged admissions across 2026
(3, 2, 15, 1, '2026-01-25', '2026-01-29', 'Unstable angina observation in ICU', 'Discharged'),
(5, 2, 10, 3, '2026-02-12', '2026-02-16', 'Hypertensive crisis stabilization', 'Discharged'),
(8, 3, 11, 1, '2026-03-14', '2026-03-18', 'Knee arthroscopy post-op care', 'Discharged'),
(11, 2, 16, 3, '2026-04-11', '2026-04-15', 'Atrial fibrillation monitoring', 'Discharged'),
(13, 4, 4, 7, '2026-05-04', '2026-05-07', 'Acute pediatric pneumonia', 'Discharged'),
(16, 5, 12, 9, '2026-06-06', '2026-06-10', 'Maternity delivery and post-natal care', 'Discharged'),
(17, 11, 6, 3, '2026-06-16', '2026-06-19', 'Post-angioplasty cardiac monitoring', 'Discharged'),
(21, 6, 17, 8, '2026-07-30', '2026-08-04', 'Transient ischemic attack observation', 'Discharged'),
(22, 10, 1, 1, '2026-08-07', '2026-08-12', 'Dengue fever with thrombocytopenia', 'Discharged'),
(23, 12, 7, 1, '2026-08-15', '2026-08-18', 'Shoulder reduction and observation', 'Discharged'),
(28, 2, 10, 3, '2026-09-29', '2026-10-02', 'Coronary evaluation and telemetry', 'Discharged'),
(31, 3, 3, 1, '2026-10-20', '2026-10-25', 'Total knee replacement recovery', 'Discharged'),
(33, 4, 19, 7, '2026-11-03', '2026-11-06', 'Severe febrile illness observation', 'Discharged'),
(35, 2, 15, 3, '2026-11-13', '2026-11-17', 'Acute congestive heart failure management', 'Discharged'),
(39, 1, 5, 1, '2026-11-28', '2026-12-01', 'Severe dehydration and gastroenteritis', 'Discharged'),

-- 7 Currently Admitted patients (using 7 distinct rooms: 2, 8, 9, 13, 14, 16, 18)
(12, 6, 13, 8, DATE_SUB(CURDATE(), INTERVAL 4 DAY), NULL, 'Status migrainosus & MRI workup', 'Admitted'),
(15, 3, 9, 1, DATE_SUB(CURDATE(), INTERVAL 3 DAY), NULL, 'Lumbar disc prolapse traction', 'Admitted'),
(20, 8, 14, 1, DATE_SUB(CURDATE(), INTERVAL 2 DAY), NULL, 'Post-tonsillectomy recovery', 'Admitted'),
(24, 1, 2, 1, DATE_SUB(CURDATE(), INTERVAL 2 DAY), NULL, 'Severe enteric fever IV antibiotics', 'Admitted'),
(36, 5, 8, 9, DATE_SUB(CURDATE(), INTERVAL 1 DAY), NULL, 'Pre-eclampsia observation', 'Admitted'),
(37, 11, 16, 3, DATE_SUB(CURDATE(), INTERVAL 1 DAY), NULL, 'Acute coronary syndrome monitoring', 'Admitted'),
(42, 10, 18, 1, CURDATE(), NULL, 'Severe sepsis & hypotension stabilization', 'Admitted');

-- ----------------------------------------------------------------------------
-- 8. MEDICINES (25)
-- ----------------------------------------------------------------------------
INSERT INTO medicine (medicine_name, category, manufacturer, unit_price, stock_qty, expiry_date) VALUES
('Dolo 650 (Paracetamol)', 'Analgesic', 'Micro Labs Ltd', 3.50, 850, '2028-06-30'),
('Augmentin 625 Duo', 'Antibiotic', 'GSK India', 22.00, 420, '2027-11-30'),
('Pan 40 (Pantoprazole)', 'Antacid', 'Alkem Laboratories', 11.50, 600, '2028-03-31'),
('Azithral 500', 'Antibiotic', 'Alembic Pharma', 24.00, 310, '2027-09-30'),
('Glycomet 500 SR', 'Antidiabetic', 'USV Pvt Ltd', 4.50, 740, '2028-08-31'),
('Atorva 10mg', 'Statin', 'Zydus Cadila', 9.00, 500, '2028-05-31'),
('Telma 40 (Telmisartan)', 'Antihypertensive', 'Glenmark Pharma', 14.00, 460, '2028-02-28'),
('Ecosprin 75', 'Antiplatelet', 'USV Pvt Ltd', 1.80, 920, '2028-10-31'),
('Montair LC', 'Antihistamine', 'Cipla Ltd', 18.50, 380, '2027-12-31'),
('Zerodol SP', 'Anti-inflammatory', 'Ipca Laboratories', 12.50, 410, '2028-01-31'),
('Amoxyclav 500', 'Antibiotic', 'Sun Pharma', 19.00, 290, '2027-10-31'),
('Amlokind 5 (Amlodipine)', 'Antihypertensive', 'Mankind Pharma', 3.20, 650, '2028-07-31'),
('Thyronorm 50mcg', 'Hormone', 'Abbott India', 2.80, 540, '2028-09-30'),
('Asthalin Inhaler', 'Bronchodilator', 'Cipla Ltd', 165.00, 110, '2027-08-31'),
('Allegra 120mg', 'Antihistamine', 'Sanofi India', 21.00, 340, '2028-04-30'),
('Shelcal 500', 'Supplement', 'Torrent Pharma', 8.50, 520, '2028-11-30'),
('Becosules Z', 'Multivitamin', 'Pfizer India', 4.20, 780, '2028-06-30'),
('Omez 20 (Omeprazole)', 'Antacid', 'Dr. Reddys Labs', 5.50, 610, '2028-03-31'),
('Clopitab 75', 'Antiplatelet', 'Lupin Ltd', 11.00, 320, '2027-12-31'),
('Sumo Tablet', 'Analgesic', 'Alkem Laboratories', 10.50, 450, '2028-02-28'),
('Cefixime 200mg', 'Antibiotic', 'Aristo Pharma', 16.00, 270, '2027-11-30'),
('Ondem 4mg', 'Antiemetic', 'Alkem Laboratories', 6.80, 490, '2028-05-31'),
('Electral ORS Sachet', 'Electrolyte', 'FDC Ltd', 22.00, 400, '2028-12-31'),
('Betadine Ointment 20g', 'Antiseptic', 'Win-Medicare', 95.00, 140, '2028-01-31'),
('Naxdom 500', 'Antimigraine', 'Sun Pharma', 15.50, 230, '2027-10-31');

-- ----------------------------------------------------------------------------
-- 9. LAB TESTS (10)
-- ----------------------------------------------------------------------------
INSERT INTO lab_test (test_name, category, normal_range, test_cost) VALUES
('Complete Blood Count (CBC)', 'Hematology', 'WBC 4000-11000 /uL; Hb 12-16 g/dL', 450.00),
('Fasting Blood Glucose', 'Biochemistry', '70 - 100 mg/dL', 250.00),
('HbA1c', 'Biochemistry', '< 5.7%', 650.00),
('Lipid Profile', 'Biochemistry', 'Total Cholesterol < 200 mg/dL', 850.00),
('Liver Function Test (LFT)', 'Biochemistry', 'Bilirubin 0.2-1.2 mg/dL; SGOT < 40', 950.00),
('Kidney Function Test (KFT)', 'Biochemistry', 'Creatinine 0.7-1.3 mg/dL', 900.00),
('Thyroid Profile (T3 T4 TSH)', 'Endocrinology', 'TSH 0.4 - 4.0 mIU/L', 750.00),
('12-Lead ECG', 'Cardiology', 'Normal Sinus Rhythm 60-100 bpm', 500.00),
('Chest X-Ray PA View', 'Radiology', 'Clear lung fields, normal cardiac silhouette', 600.00),
('Dengue NS1 & IgM Panel', 'Microbiology', 'Negative', 1100.00);

-- ----------------------------------------------------------------------------
-- 10. MEDICAL RECORDS (24)
-- ----------------------------------------------------------------------------
INSERT INTO medical_record (patient_id, doctor_id, appointment_id, admission_id, visit_date, symptoms, diagnosis, notes) VALUES
(1, 1, 1, NULL, '2026-01-12', 'High fever 102F, body pain, fatigue', 'Viral Fever', 'Advised rest and hydration'),
(2, 5, 2, NULL, '2026-01-16', 'Routine 20-week pregnancy check', 'Normal Pregnancy', 'Continue iron and calcium supplements'),
(3, 2, 3, 1, '2026-01-25', 'Retrosternal chest pain, sweating', 'Unstable Angina', 'Admitted to ICU for troponin monitoring'),
(4, 7, 4, NULL, '2026-02-04', 'Itchy erythematous patches on forearms', 'Allergic Dermatitis', 'Avoid trigger detergents'),
(5, 2, 5, 2, '2026-02-12', 'BP 190/110 mmHg, occipital headache', 'Hypertensive Crisis', 'IV antihypertensives started'),
(6, 8, 6, NULL, '2026-02-20', 'Nasal congestion, frontal headache', 'Acute Sinusitis', 'Steam inhalation and nasal spray'),
(7, 9, 7, NULL, '2026-03-05', 'Increased thirst and urination', 'Type 2 Diabetes Mellitus', 'Diet control + Metformin started'),
(8, 3, 8, 3, '2026-03-14', 'Swelling and locking of right knee', 'Osteoarthritis Knee', 'Underwent arthroscopic debridement'),
(11, 2, 11, 4, '2026-04-11', 'Irregular heartbeat, lightheadedness', 'Atrial Fibrillation', 'Rate control stabilized'),
(12, 6, 12, NULL, '2026-04-19', 'Unilateral throbbing headache, photophobia', 'Migraine', 'Prescribed prophylactic and acute therapy'),
(13, 4, 13, 5, '2026-05-04', 'Fever, rapid breathing, productive cough', 'Acute Pneumonia', 'IV antibiotics & nebulization'),
(14, 1, 14, NULL, '2026-05-15', 'Epigastric burning after meals', 'Acute Gastritis', 'Avoid spicy food, PPI course'),
(16, 5, 16, 6, '2026-06-06', 'Labor pains at 39 weeks', 'Full-Term Delivery', 'Healthy baby delivered, uneventful recovery'),
(17, 11, 17, 7, '2026-06-16', 'Follow-up post stenting', 'Coronary Artery Disease', 'Continue dual antiplatelet therapy'),
(19, 9, 19, NULL, '2026-07-09', 'Routine diabetic review', 'Type 2 Diabetes Mellitus', 'HbA1c improved to 6.8%'),
(21, 6, 21, 8, '2026-07-30', 'Brief right arm weakness for 15 mins', 'Transient Ischemic Attack', 'Brain imaging normal, started aspirin'),
(22, 10, 22, 9, '2026-08-07', 'High fever, retro-orbital pain, low platelets', 'Dengue Fever', 'Daily platelet count monitoring'),
(24, 1, 24, NULL, '2026-08-25', 'Weight gain, cold intolerance', 'Hypothyroidism', 'Started Thyronorm 50mcg'),
(28, 2, 28, 11, '2026-09-29', 'Exertional dyspnea', 'Coronary Artery Disease', 'Telemetry and echo normal'),
(31, 3, 31, 12, '2026-10-20', 'Severe bilateral knee degeneration', 'Osteoarthritis Knee', 'Post TKR physiotherapy started'),
(35, 2, 35, 14, '2026-11-13', 'Orthopnea, pedal edema', 'Congestive Heart Failure', 'Diuretics & fluid restriction'),
(39, 1, 39, 15, '2026-11-28', 'Frequent loose stools and vomiting', 'Acute Gastroenteritis', 'IV fluids and ORS recovery'),
(12, 6, NULL, 16, DATE_SUB(CURDATE(), INTERVAL 4 DAY), 'Intractable migraine for 48 hours', 'Migraine', 'Admitted for IV management'),
(24, 1, NULL, 19, DATE_SUB(CURDATE(), INTERVAL 2 DAY), 'High grade step-ladder fever', 'Enteric Fever', 'Started IV Ceftriaxone');

-- ----------------------------------------------------------------------------
-- 11. PRESCRIPTIONS (18) & PRESCRIPTION_MEDICINE (M:N Junction)
-- ----------------------------------------------------------------------------
INSERT INTO prescription (record_id, patient_id, doctor_id, prescribed_date, instructions) VALUES
(1, 1, 1, '2026-01-12', 'Take after meals; drink plenty of fluids'),
(3, 3, 2, '2026-01-29', 'Strict cardiac diet and daily morning walk'),
(4, 4, 7, '2026-02-04', 'Apply ointment thinly twice daily'),
(5, 5, 2, '2026-02-16', 'Monitor BP twice daily at home'),
(6, 6, 8, '2026-02-20', 'Complete full 5-day antibiotic course'),
(7, 7, 9, '2026-03-05', 'Low glycemic index diet; 30 min walk'),
(8, 8, 3, '2026-03-18', 'Knee strengthening exercises daily'),
(10, 12, 6, '2026-04-19', 'Take at onset of headache'),
(11, 13, 4, '2026-05-07', 'Keep child hydrated; avoid cold drinks'),
(12, 14, 1, '2026-05-15', 'Take PPI 30 mins before breakfast'),
(14, 17, 11, '2026-06-19', 'Do not skip blood thinners'),
(15, 19, 9, '2026-07-09', 'Repeat HbA1c after 3 months'),
(16, 21, 6, '2026-08-04', 'Regular neuro follow-up'),
(17, 22, 10, '2026-08-12', 'Avoid NSAIDs; hydrate well'),
(18, 24, 1, '2026-08-25', 'Take thyroid tablet on empty stomach'),
(20, 31, 3, '2026-10-25', 'Calcium supplement with lunch'),
(21, 35, 2, '2026-11-17', 'Restrict salt intake < 2g/day'),
(22, 39, 1, '2026-12-01', 'Take ORS after each loose stool');

INSERT INTO prescription_medicine (prescription_id, medicine_id, dosage, duration_days, quantity) VALUES
(1, 1, '1 tab SOS for fever', 5, 10),
(1, 17, '1 cap once daily', 10, 10),
(2, 8, '1 tab after lunch', 30, 30),
(2, 6, '1 tab at bedtime', 30, 30),
(2, 19, '1 tab after lunch', 30, 30),
(3, 15, '1 tab at night', 7, 7),
(3, 24, 'Topical twice daily', 7, 1),
(4, 7, '1 tab morning', 30, 30),
(4, 12, '1 tab evening', 30, 30),
(5, 2, '1 tab twice daily', 5, 10),
(5, 9, '1 tab at bedtime', 5, 5),
(6, 5, '1 tab after dinner', 30, 30),
(7, 10, '1 tab twice daily', 7, 14),
(7, 3, '1 cap before breakfast', 7, 7),
(8, 25, '1 tab at onset', 10, 10),
(9, 4, '1 tab once daily', 5, 5),
(9, 14, '2 puffs SOS', 15, 1),
(10, 3, '1 tab before breakfast', 14, 14),
(10, 18, '1 tab before dinner', 14, 14),
(11, 8, '1 tab daily', 30, 30),
(11, 19, '1 tab daily', 30, 30),
(11, 6, '1 tab at night', 30, 30),
(12, 5, '1 tab twice daily', 30, 60),
(13, 8, '1 tab daily', 30, 30),
(13, 6, '1 tab at bedtime', 30, 30),
(14, 1, '1 tab every 8 hrs', 5, 15),
(14, 23, '1 sachet in 1L water', 5, 5),
(15, 13, '1 tab 6 AM empty stomach', 30, 30),
(16, 16, '1 tab after lunch', 30, 30),
(16, 10, '1 tab twice daily', 5, 10),
(17, 7, '1 tab morning', 30, 30),
(17, 8, '1 tab afternoon', 30, 30),
(18, 21, '1 tab twice daily', 5, 10),
(18, 22, '1 tab SOS nausea', 3, 6),
(18, 23, '1 sachet twice daily', 3, 6);

-- ----------------------------------------------------------------------------
-- 12. PATIENT LAB TESTS (24)
-- ----------------------------------------------------------------------------
INSERT INTO patient_lab_test (patient_id, doctor_id, admission_id, test_id, ordered_date, result_value, status) VALUES
(1, 1, NULL, 1, '2026-01-12', 'WBC 11,800 /uL; Hb 13.8 g/dL', 'Completed'),
(3, 2, 1, 8, '2026-01-25', 'ST-segment depression in V3-V5', 'Completed'),
(3, 2, 1, 4, '2026-01-26', 'Total Cholesterol 242 mg/dL', 'Completed'),
(5, 2, 2, 6, '2026-02-12', 'Creatinine 1.1 mg/dL (Normal)', 'Completed'),
(5, 2, 2, 8, '2026-02-12', 'LVH strain pattern', 'Completed'),
(7, 9, NULL, 2, '2026-03-05', '158 mg/dL (Elevated)', 'Completed'),
(7, 9, NULL, 3, '2026-03-05', '7.6%', 'Completed'),
(8, 3, 3, 1, '2026-03-14', 'Hb 12.4 g/dL; WBC 7200 /uL', 'Completed'),
(11, 2, 4, 8, '2026-04-11', 'Irregularly irregular rhythm', 'Completed'),
(11, 2, 4, 7, '2026-04-12', 'TSH 2.4 mIU/L', 'Completed'),
(13, 4, 5, 9, '2026-05-04', 'Right lower zone consolidation', 'Completed'),
(13, 4, 5, 1, '2026-05-04', 'WBC 15,200 /uL', 'Completed'),
(16, 5, 6, 1, '2026-06-06', 'Hb 11.4 g/dL', 'Completed'),
(17, 11, 7, 4, '2026-06-16', 'LDL 88 mg/dL (Target achieved)', 'Completed'),
(19, 9, NULL, 3, '2026-07-09', '6.8%', 'Completed'),
(21, 6, 8, 4, '2026-07-30', 'Total Cholesterol 218 mg/dL', 'Completed'),
(22, 10, 9, 10, '2026-08-07', 'NS1 Antigen Positive', 'Completed'),
(22, 10, 9, 1, '2026-08-08', 'Platelets 68,000 /uL', 'Completed'),
(24, 1, NULL, 7, '2026-08-25', 'TSH 9.2 mIU/L (High)', 'Completed'),
(28, 2, 11, 8, '2026-09-29', 'Normal Sinus Rhythm', 'Completed'),
(35, 2, 14, 6, '2026-11-13', 'Creatinine 1.4 mg/dL', 'Completed'),
(39, 1, 15, 5, '2026-11-28', 'SGOT 34; Bilirubin 0.9 mg/dL', 'Completed'),
(24, 1, 19, 1, DATE_SUB(CURDATE(), INTERVAL 2 DAY), NULL, 'Pending'),
(37, 11, 21, 8, DATE_SUB(CURDATE(), INTERVAL 1 DAY), NULL, 'Pending');

-- ----------------------------------------------------------------------------
-- 13. BILLS (28 - Across months of 2026 for monthly revenue trends) & PAYMENTS
-- ----------------------------------------------------------------------------
INSERT INTO bill (patient_id, appointment_id, admission_id, bill_date, consultation_fee, room_charges, medicine_charges, lab_charges, discount, total_amount, payment_status) VALUES
(1, 1, NULL, '2026-01-12', 600.00, 0.00, 77.00, 450.00, 0.00, 1127.00, 'Paid'),
(2, 2, NULL, '2026-01-16', 850.00, 0.00, 0.00, 0.00, 0.00, 850.00, 'Paid'),
(3, NULL, 1, '2026-01-29', 1200.00, 34000.00, 654.00, 1350.00, 1000.00, 36204.00, 'Paid'),
(4, 4, NULL, '2026-02-04', 650.00, 0.00, 242.00, 0.00, 0.00, 892.00, 'Paid'),
(5, NULL, 2, '2026-02-16', 1200.00, 19200.00, 516.00, 1400.00, 500.00, 21816.00, 'Paid'),
(6, 6, NULL, '2026-02-20', 750.00, 0.00, 312.50, 0.00, 0.00, 1062.50, 'Paid'),
(7, 7, NULL, '2026-03-05', 550.00, 0.00, 135.00, 900.00, 0.00, 1585.00, 'Paid'),
(8, NULL, 3, '2026-03-18', 900.00, 18000.00, 255.50, 450.00, 600.00, 19005.50, 'Paid'),
(9, 9, NULL, '2026-03-21', 750.00, 0.00, 180.00, 0.00, 0.00, 930.00, 'Paid'),
(11, NULL, 4, '2026-04-15', 1200.00, 34000.00, 420.00, 1250.00, 1000.00, 35870.00, 'Paid'),
(12, 12, NULL, '2026-04-19', 1300.00, 0.00, 155.00, 0.00, 0.00, 1455.00, 'Paid'),
(13, NULL, 5, '2026-05-07', 700.00, 3600.00, 285.00, 1050.00, 0.00, 5635.00, 'Paid'),
(14, 14, NULL, '2026-05-15', 600.00, 0.00, 238.00, 0.00, 0.00, 838.00, 'Paid'),
(16, NULL, 6, '2026-06-10', 850.00, 18400.00, 640.00, 450.00, 500.00, 19840.00, 'Paid'),
(17, NULL, 7, '2026-06-19', 950.00, 8400.00, 654.00, 850.00, 0.00, 10854.00, 'Paid'),
(19, 19, NULL, '2026-07-09', 550.00, 0.00, 270.00, 650.00, 0.00, 1470.00, 'Paid'),
(21, NULL, 8, '2026-08-04', 1300.00, 45000.00, 324.00, 850.00, 1500.00, 45974.00, 'Paid'),
(22, NULL, 9, '2026-08-12', 500.00, 6000.00, 162.50, 1550.00, 0.00, 8212.50, 'Paid'),
(23, NULL, 10, '2026-08-18', 750.00, 7500.00, 220.00, 0.00, 0.00, 8470.00, 'Paid'),
(24, 24, NULL, '2026-08-25', 600.00, 0.00, 84.00, 750.00, 0.00, 1434.00, 'Paid'),
(28, NULL, 11, '2026-10-02', 1200.00, 14400.00, 390.00, 500.00, 500.00, 15990.00, 'Paid'),
(31, NULL, 12, '2026-10-25', 900.00, 6000.00, 380.00, 0.00, 0.00, 7280.00, 'Paid'),
(33, NULL, 13, '2026-11-06', 700.00, 22500.00, 450.00, 900.00, 500.00, 24050.00, 'Paid'),
(35, NULL, 14, '2026-11-17', 1200.00, 34000.00, 474.00, 900.00, 1000.00, 35574.00, 'Partial'),
(39, NULL, 15, '2026-12-01', 600.00, 7500.00, 332.80, 950.00, 0.00, 9382.80, 'Paid'),
(41, 41, NULL, '2026-12-01', 600.00, 0.00, 165.00, 0.00, 0.00, 765.00, 'Pending'),
(10, 46, NULL, DATE_SUB(CURDATE(), INTERVAL 1 DAY), 850.00, 0.00, 120.00, 0.00, 0.00, 970.00, 'Pending'),
(14, 47, NULL, DATE_SUB(CURDATE(), INTERVAL 1 DAY), 600.00, 0.00, 240.00, 0.00, 0.00, 840.00, 'Partial');

INSERT INTO payment (bill_id, received_by_staff_id, payment_date, amount_paid, payment_mode, transaction_ref) VALUES
(1, 2, '2026-01-12 10:30:00', 1127.00, 'UPI', 'UPI260112001'),
(2, 2, '2026-01-16 11:00:00', 850.00, 'Cash', NULL),
(3, 6, '2026-01-29 14:15:00', 36204.00, 'Insurance', 'INS-STAR-8821'),
(4, 2, '2026-02-04 15:00:00', 892.00, 'UPI', 'UPI260204009'),
(5, 6, '2026-02-16 12:20:00', 21816.00, 'Card', 'CARD-HDFC-4410'),
(6, 2, '2026-02-20 16:10:00', 1062.50, 'UPI', 'UPI260220014'),
(7, 2, '2026-03-05 11:45:00', 1585.00, 'Cash', NULL),
(8, 6, '2026-03-18 17:30:00', 19005.50, 'NetBanking', 'NB-ICICI-3190'),
(9, 2, '2026-03-21 16:45:00', 930.00, 'UPI', 'UPI260321022'),
(10, 6, '2026-04-15 13:00:00', 35870.00, 'Insurance', 'INS-HDFC-9912'),
(11, 2, '2026-04-19 13:15:00', 1455.00, 'Card', 'CARD-SBI-1092'),
(12, 2, '2026-05-07 11:10:00', 5635.00, 'UPI', 'UPI260507031'),
(13, 2, '2026-05-15 11:00:00', 838.00, 'Cash', NULL),
(14, 6, '2026-06-10 15:30:00', 19840.00, 'Card', 'CARD-AXIS-7712'),
(15, 6, '2026-06-19 12:40:00', 10854.00, 'UPI', 'UPI260619044'),
(16, 2, '2026-07-09 11:20:00', 1470.00, 'UPI', 'UPI260709051'),
(17, 6, '2026-08-04 16:00:00', 45974.00, 'Insurance', 'INS-BAJAJ-5531'),
(18, 2, '2026-08-12 14:15:00', 8212.50, 'NetBanking', 'NB-SBI-6612'),
(19, 6, '2026-08-18 11:50:00', 8470.00, 'Card', 'CARD-ICICI-3341'),
(20, 2, '2026-08-25 11:45:00', 1434.00, 'UPI', 'UPI260825060'),
(21, 6, '2026-10-02 15:10:00', 15990.00, 'Card', 'CARD-HDFC-8820'),
(22, 6, '2026-10-25 12:30:00', 7280.00, 'Cash', NULL),
(23, 2, '2026-11-06 14:40:00', 24050.00, 'UPI', 'UPI261106071'),
(24, 6, '2026-11-17 16:00:00', 20000.00, 'Card', 'CARD-AXIS-9011'),
(25, 2, '2026-12-01 13:25:00', 9382.80, 'UPI', 'UPI261201085'),
(28, 2, NOW(), 400.00, 'Cash', NULL);
