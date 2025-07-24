-- MSCE Prediction System Database
-- Created for Mzuzu City Secondary Schools
-- Supports Grades 1-9 MSCE grading system

-- Create database
CREATE DATABASE IF NOT EXISTS msce_prediction_system;
USE msce_prediction_system;

-- Drop tables if they exist (for clean setup)
DROP TABLE IF EXISTS reports;
DROP TABLE IF EXISTS predictions;
DROP TABLE IF EXISTS student_performance;
DROP TABLE IF EXISTS students;
DROP TABLE IF EXISTS classes;
DROP TABLE IF EXISTS users;
DROP TABLE IF EXISTS institutions;

-- Create institutions table
CREATE TABLE institutions (
    id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(255) NOT NULL,
    type ENUM('secondary_school', 'ministry', 'admin') NOT NULL,
    location VARCHAR(255),
    contact_email VARCHAR(255),
    contact_phone VARCHAR(20),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

-- Create users table
CREATE TABLE users (
    id INT PRIMARY KEY AUTO_INCREMENT,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    full_name VARCHAR(255) NOT NULL,
    role ENUM('admin', 'headteacher', 'teacher', 'ministry') NOT NULL,
    institution_id INT,
    is_active BOOLEAN DEFAULT TRUE,
    last_login TIMESTAMP NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (institution_id) REFERENCES institutions(id)
);

-- Create classes table
CREATE TABLE classes (
    id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(100) NOT NULL,
    form_level ENUM('Form 1', 'Form 2', 'Form 3', 'Form 4') NOT NULL,
    section VARCHAR(10),
    teacher_id INT,
    institution_id INT NOT NULL,
    academic_year YEAR NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (teacher_id) REFERENCES users(id),
    FOREIGN KEY (institution_id) REFERENCES institutions(id)
);

-- Create students table
CREATE TABLE students (
    id INT PRIMARY KEY AUTO_INCREMENT,
    student_id VARCHAR(50) UNIQUE NOT NULL,
    first_name VARCHAR(100) NOT NULL,
    last_name VARCHAR(100) NOT NULL,
    date_of_birth DATE,
    gender ENUM('Male', 'Female') NOT NULL,
    class_id INT NOT NULL,
    institution_id INT NOT NULL,
    guardian_name VARCHAR(255),
    guardian_phone VARCHAR(20),
    guardian_email VARCHAR(255),
    enrollment_date DATE NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (class_id) REFERENCES classes(id),
    FOREIGN KEY (institution_id) REFERENCES institutions(id)
);

-- Create student_performance table
CREATE TABLE student_performance (
    id INT PRIMARY KEY AUTO_INCREMENT,
    student_id INT NOT NULL,
    subject VARCHAR(100) NOT NULL DEFAULT 'Mathematics',
    form_1_average DECIMAL(5,2),
    form_2_average DECIMAL(5,2),
    form_3_average DECIMAL(5,2),
    form_4_mock_exam DECIMAL(5,2),
    attendance_rate DECIMAL(5,2),
    socioeconomic_status ENUM('low', 'medium', 'high'),
    current_average DECIMAL(5,2),
    academic_year YEAR NOT NULL,
    term ENUM('Term 1', 'Term 2', 'Term 3') NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (student_id) REFERENCES students(id),
    INDEX idx_student_year_term (student_id, academic_year, term)
);

-- Create predictions table
CREATE TABLE predictions (
    id INT PRIMARY KEY AUTO_INCREMENT,
    student_id INT NOT NULL,
    predicted_marks DECIMAL(5,2) NOT NULL,
    predicted_grade ENUM('1', '2', '3', '4', '5', '6', '7', '8', '9') NOT NULL,
    predicted_remark ENUM('Strong Distinction', 'Weak Distinction', 'Credit', 'Pass', 'Fail') NOT NULL,
    confidence_level DECIMAL(5,2) NOT NULL,
    risk_score DECIMAL(5,2) NOT NULL,
    is_at_risk BOOLEAN GENERATED ALWAYS AS (predicted_grade IN ('7', '8', '9')) STORED,
    model_used VARCHAR(100) NOT NULL DEFAULT 'SVM_RBF',
    prediction_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    academic_year YEAR NOT NULL,
    created_by INT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (student_id) REFERENCES students(id),
    FOREIGN KEY (created_by) REFERENCES users(id),
    INDEX idx_student_year (student_id, academic_year),
    INDEX idx_at_risk (is_at_risk),
    INDEX idx_prediction_date (prediction_date)
);

-- Create reports table
CREATE TABLE reports (
    id INT PRIMARY KEY AUTO_INCREMENT,
    title VARCHAR(255) NOT NULL,
    report_type VARCHAR(100) NOT NULL,
    content TEXT,
    file_path VARCHAR(500),
    generated_by INT NOT NULL,
    institution_id INT,
    academic_year YEAR,
    report_period VARCHAR(100),
    status ENUM('generating', 'completed', 'failed') DEFAULT 'generating',
    is_public BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (generated_by) REFERENCES users(id),
    FOREIGN KEY (institution_id) REFERENCES institutions(id),
    INDEX idx_type_institution (report_type, institution_id),
    INDEX idx_created_date (created_at)
);

-- MySQL schema for MSCE Prediction DB
CREATE TABLE `User` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `username` VARCHAR(64) NOT NULL UNIQUE,
    `password_hash` VARCHAR(128) NOT NULL,
    `role` VARCHAR(20) NOT NULL
);

CREATE TABLE `Grade` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `student_id` VARCHAR(32) NOT NULL,
    `subject` VARCHAR(64) NOT NULL,
    `score` FLOAT NOT NULL,
    `teacher_id` INT,
    `timestamp` DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (`teacher_id`) REFERENCES `User`(`id`) ON DELETE SET NULL
);

CREATE TABLE `Report` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `teacher_id` INT,
    `file_path` VARCHAR(256) NOT NULL,
    `timestamp` DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (`teacher_id`) REFERENCES `User`(`id`) ON DELETE SET NULL
);

-- Insert sample institutions (Mzuzu City Secondary Schools)
INSERT INTO institutions (name, type, location, contact_email, contact_phone) VALUES
('Katoto Secondary School', 'secondary_school', 'Mzuzu City, Northern Region', 'katoto@msceprediction.mw', '+265 1 234 567'),
('Luwinga Secondary School', 'secondary_school', 'Mzuzu City, Northern Region', 'luwinga@msceprediction.mw', '+265 1 234 568'),
('Ministry of Education', 'ministry', 'Lilongwe, Central Region', 'ministry@education.gov.mw', '+265 1 789 000'),
('System Administration', 'admin', 'Mzuzu City, Northern Region', 'admin@msceprediction.mw', '+265 1 555 000');

-- Insert default user credentials
-- Note: All passwords are hashed using PHP password_hash() function
-- Default passwords: admin123, head123, teacher123, ministry123

INSERT INTO users (email, password_hash, full_name, role, institution_id, is_active) VALUES
-- System Administrator
('admin@msceprediction.mw', '$2y$10$92IXUNpkjO0rOQ5byMi.Ye4oKoEa3Ro9llC/.og/at2.uheWG/igi', 'System Administrator', 'admin', 4, TRUE),

-- Katoto Secondary School Users
('katoto.head@msceprediction.mw', '$2y$10$92IXUNpkjO0rOQ5byMi.Ye4oKoEa3Ro9llC/.og/at2.uheWG/igi', 'Katoto Head Teacher', 'headteacher', 1, TRUE),
('katoto.math@msceprediction.mw', '$2y$10$92IXUNpkjO0rOQ5byMi.Ye4oKoEa3Ro9llC/.og/at2.uheWG/igi', 'Katoto Mathematics Teacher', 'teacher', 1, TRUE),

-- Luwinga Secondary School Users
('luwinga.head@msceprediction.mw', '$2y$10$92IXUNpkjO0rOQ5byMi.Ye4oKoEa3Ro9llC/.og/at2.uheWG/igi', 'Luwinga Head Teacher', 'headteacher', 2, TRUE),
('luwinga.math@msceprediction.mw', '$2y$10$92IXUNpkjO0rOQ5byMi.Ye4oKoEa3Ro9llC/.og/at2.uheWG/igi', 'Luwinga Mathematics Teacher', 'teacher', 2, TRUE),

-- Ministry of Education Representative
('ministry@education.gov.mw', '$2y$10$92IXUNpkjO0rOQ5byMi.Ye4oKoEa3Ro9llC/.og/at2.uheWG/igi', 'Ministry Education Representative', 'ministry', 3, TRUE);

-- Insert sample classes for both schools
INSERT INTO classes (name, form_level, section, institution_id, academic_year) VALUES
-- Katoto Secondary School Classes
('Form 1A', 'Form 1', 'A', 1, 2024),
('Form 1B', 'Form 1', 'B', 1, 2024),
('Form 2A', 'Form 2', 'A', 1, 2024),
('Form 2B', 'Form 2', 'B', 1, 2024),
('Form 3A', 'Form 3', 'A', 1, 2024),
('Form 3B', 'Form 3', 'B', 1, 2024),
('Form 4A', 'Form 4', 'A', 1, 2024),
('Form 4B', 'Form 4', 'B', 1, 2024),

-- Luwinga Secondary School Classes
('Form 1A', 'Form 1', 'A', 2, 2024),
('Form 1B', 'Form 1', 'B', 2, 2024),
('Form 2A', 'Form 2', 'A', 2, 2024),
('Form 2B', 'Form 2', 'B', 2, 2024),
('Form 3A', 'Form 3', 'A', 2, 2024),
('Form 3B', 'Form 3', 'B', 2, 2024),
('Form 4A', 'Form 4', 'A', 2, 2024),
('Form 4B', 'Form 4', 'B', 2, 2024);
