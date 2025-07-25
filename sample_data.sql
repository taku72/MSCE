-- Sample Data for MSCE Prediction System
-- Insert sample data for testing and demonstration

USE msce_prediction_system;

-- Insert institutions (Mzuzu City schools)
INSERT INTO institutions (name, type, location, contact_email, contact_phone) VALUES
('Mzuzu Secondary School', 'secondary_school', 'Mzuzu City', 'admin@mzuzusecondary.edu.mw', '+265-1-320-123'),
('Katoto Secondary School', 'secondary_school', 'Katoto, Mzuzu', 'info@katotosecondary.edu.mw', '+265-1-320-456'),
('Luwinga Secondary School', 'secondary_school', 'Luwinga, Mzuzu', 'contact@luwingasecondary.edu.mw', '+265-1-320-789'),
('Mzuzu Government Secondary School', 'secondary_school', 'Mzuzu City', 'office@mzuzugovt.edu.mw', '+265-1-320-321'),
('Mzuzu International Academy', 'secondary_school', 'Mzuzu City', 'admissions@mzuzuacademy.edu.mw', '+265-1-320-654'),
('Ministry of Education, Science and Technology', 'ministry', 'Lilongwe', 'info@education.gov.mw', '+265-1-789-000'),
('MSCE Prediction System', 'admin', 'System Wide', 'admin@msceprediction.mw', '+265-1-000-000');

-- Insert users
INSERT INTO users (email, password_hash, full_name, role, institution_id) VALUES
-- Admin users
('admin@msceprediction.mw', '$2y$10$example_hash_1', 'System Administrator', 'admin', 7),

-- Ministry users
('ministry@education.gov.mw', '$2y$10$example_hash_2', 'Dr. Grace Mkandawire', 'ministry', 6),

-- Head teachers
('headteacher@mzuzusecondary.edu.mw', '$2y$10$example_hash_3', 'Mr. Patrick Banda', 'headteacher', 1),
('headteacher@katotosecondary.edu.mw', '$2y$10$example_hash_4', 'Mrs. Mercy Phiri', 'headteacher', 2),
('headteacher@luwingasecondary.edu.mw', '$2y$10$example_hash_5', 'Mr. Emmanuel Mwale', 'headteacher', 3),

-- Teachers
('teacher1@mzuzusecondary.edu.mw', '$2y$10$example_hash_6', 'Ms. Thandiwe Tembo', 'teacher', 1),
('teacher2@mzuzusecondary.edu.mw', '$2y$10$example_hash_7', 'Mr. Kondwani Chirwa', 'teacher', 1),
('teacher1@katotosecondary.edu.mw', '$2y$10$example_hash_8', 'Mrs. Chimwemwe Nyirenda', 'teacher', 2),
('teacher1@luwingasecondary.edu.mw', '$2y$10$example_hash_9', 'Mr. Dalitso Mvula', 'teacher', 3);

-- Insert classes
INSERT INTO classes (name, form_level, section, teacher_id, institution_id, academic_year) VALUES
-- Mzuzu Secondary School classes
('Form 4A', 'Form 4', 'A', 6, 1, 2024),
('Form 4B', 'Form 4', 'B', 7, 1, 2024),
('Form 4C', 'Form 4', 'C', 6, 1, 2024),

-- Katoto Secondary School classes
('Form 4A', 'Form 4', 'A', 8, 2, 2024),
('Form 4B', 'Form 4', 'B', 8, 2, 2024),

-- Luwinga Secondary School classes
('Form 4A', 'Form 4', 'A', 9, 3, 2024),
('Form 4B', 'Form 4', 'B', 9, 3, 2024);

-- Insert students
INSERT INTO students (student_id, first_name, last_name, date_of_birth, gender, class_id, institution_id, guardian_name, guardian_phone, enrollment_date) VALUES
-- Mzuzu Secondary School students
('MSS001', 'Chisomo', 'Banda', '2007-03-15', 'Female', 1, 1, 'Mr. Joseph Banda', '+265-999-123-456', '2021-01-15'),
('MSS002', 'Mphatso', 'Chisale', '2007-05-22', 'Male', 1, 1, 'Mrs. Grace Chisale', '+265-999-234-567', '2021-01-15'),
('MSS003', 'Chimwemwe', 'Gondwe', '2007-01-10', 'Female', 1, 1, 'Mr. Peter Gondwe', '+265-999-345-678', '2021-01-15'),
('MSS045', 'Thandiwe', 'Phiri', '2007-07-08', 'Female', 1, 1, 'Mrs. Mary Phiri', '+265-999-456-789', '2021-01-15'),
('MSS078', 'Kondwani', 'Mwale', '2007-04-18', 'Male', 2, 1, 'Mr. James Mwale', '+265-999-567-890', '2021-01-15'),
('MSS004', 'Dalitso', 'Mbewe', '2007-06-25', 'Male', 2, 1, 'Mrs. Ruth Mbewe', '+265-999-678-901', '2021-01-15'),

-- Katoto Secondary School students
('KTS023', 'Blessings', 'Mwanza', '2007-02-14', 'Male', 4, 2, 'Mr. Daniel Mwanza', '+265-999-789-012', '2021-01-15'),
('KTS045', 'Precious', 'Banda', '2007-08-30', 'Female', 4, 2, 'Mrs. Joyce Banda', '+265-999-890-123', '2021-01-15'),

-- Luwinga Secondary School students
('LWS067', 'Mercy', 'Kanyama', '2007-09-12', 'Female', 6, 3, 'Mr. Francis Kanyama', '+265-999-901-234', '2021-01-15'),
('LWS078', 'Emmanuel', 'Chirwa', '2007-11-05', 'Male', 6, 3, 'Mrs. Agnes Ch
irwa', '+265-999-012-345', '2021-01-15');

-- Insert student performance data
INSERT INTO student_performance (student_id, form_1_average, form_2_average, form_3_average, form_4_mock_exam, attendance_rate, socioeconomic_status, current_average, academic_year, term) VALUES
-- At-risk students
(1, 42.0, 44.0, 43.0, 45.0, 85.0, 'low', 45.0, 2024, 'Term 3'),
(4, 35.0, 36.0, 38.0, 38.0, 78.0, 'low', 38.0, 2024, 'Term 3'),
(5, 40.0, 41.0, 42.0, 42.0, 82.0, 'medium', 42.0, 2024, 'Term 3'),
(7, 38.0, 39.0, 41.0, 41.0, 80.0, 'low', 41.0, 2024, 'Term 3'),
(9, 36.0, 37.0, 39.0, 39.0, 75.0, 'low', 39.0, 2024, 'Term 3'),

-- Safe students
(2, 75.0, 76.0, 78.0, 78.0, 95.0, 'medium', 78.0, 2024, 'Term 3'),
(3, 82.0, 84.0, 85.0, 85.0, 98.0, 'high', 85.0, 2024, 'Term 3'),
(6, 68.0, 70.0, 72.0, 72.0, 92.0, 'medium', 72.0, 2024, 'Term 3'),
(8, 80.0, 81.0, 82.0, 82.0, 96.0, 'high', 82.0, 2024, 'Term 3'),
(10, 76.0, 77.0, 79.0, 79.0, 94.0, 'medium', 79.0, 2024, 'Term 3');

-- Insert predictions
INSERT INTO predictions (student_id, predicted_marks, predicted_grade, predicted_remark, confidence_level, risk_score, model_used, academic_year, created_by) VALUES
-- At-risk students predictions
(1, 47.0, '7', 'Pass', 85.0, 85.0, 'SVM_RBF', 2024, 6),
(4, 35.0, '9', 'Fail', 92.0, 92.0, 'SVM_RBF', 2024, 6),
(5, 41.0, '8', 'Pass', 78.0, 78.0, 'Random_Forest', 2024, 7),
(7, 39.0, '9', 'Fail', 87.0, 87.0, 'SVM_RBF', 2024, 8),
(9, 37.0, '9', 'Fail', 91.0, 91.0, 'Neural_Network', 2024, 9),

-- Safe students predictions
(2, 76.0, '2', 'Weak Distinction', 15.0, 15.0, 'SVM_RBF', 2024, 6),
(3, 87.0, '1', 'Strong Distinction', 8.0, 8.0, 'Random_Forest', 2024, 6),
(6, 67.0, '3', 'Credit', 22.0, 22.0, 'Decision_Tree', 2024, 7),
(8, 84.0, '1', 'Strong Distinction', 11.0, 11.0, 'SVM_RBF', 2024, 8),
(10, 77.0, '2', 'Weak Distinction', 16.0, 16.0, 'Neural_Network', 2024, 9);

-- Insert sample reports
INSERT INTO reports (title, report_type, content, generated_by, institution_id, academic_year, report_period, status, is_public) VALUES
('Mzuzu Secondary School Performance Report - November 2024', 'school_performance', 'Comprehensive school performance analysis...', 3, 1, 2024, 'November 2024', 'completed', FALSE),
('National MSCE Prediction Summary - Q3 2024', 'national_summary', 'National level performance summary...', 2, 6, 2024, 'Q3 2024', 'completed', TRUE),
('Class 4A Mathematics Performance - Week 46', 'class_performance', 'Weekly class performance report...', 6, 1, 2024, 'Week 46 2024', 'completed', FALSE),
('System Performance Report - November 2024', 'system_performance', 'Technical system performance metrics...', 1, 7, 2024, 'November 2024', 'completed', FALSE);
