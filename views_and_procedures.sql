-- Views and Stored Procedures for MSCE Prediction System
-- Useful database views and procedures for common operations

USE msce_prediction_system;

-- Create view for student details with predictions
CREATE OR REPLACE VIEW student_prediction_view AS
SELECT 
    s.id,
    s.student_id,
    CONCAT(s.first_name, ' ', s.last_name) AS full_name,
    s.gender,
    c.name AS class_name,
    c.form_level,
    i.name AS institution_name,
    sp.current_average,
    sp.attendance_rate,
    sp.socioeconomic_status,
    p.predicted_marks,
    p.predicted_grade,
    p.predicted_remark,
    p.confidence_level,
    p.risk_score,
    p.is_at_risk,
    p.model_used,
    p.prediction_date
FROM students s
LEFT JOIN classes c ON s.class_id = c.id
LEFT JOIN institutions i ON s.institution_id = i.id
LEFT JOIN student_performance sp ON s.id = sp.student_id 
    AND sp.academic_year = YEAR(CURDATE())
    AND sp.term = 'Term 3'
LEFT JOIN predictions p ON s.id = p.student_id 
    AND p.academic_year = YEAR(CURDATE())
WHERE s.is_active = TRUE;

-- Create view for at-risk students summary
CREATE OR REPLACE VIEW at_risk_students_view AS
SELECT 
    i.name AS institution_name,
    COUNT(spv.id) AS total_students,
    SUM(CASE WHEN spv.is_at_risk = TRUE THEN 1 ELSE 0 END) AS at_risk_count,
    ROUND(
        (SUM(CASE WHEN spv.is_at_risk = TRUE THEN 1 ELSE 0 END) / COUNT(spv.id)) * 100, 
        2
    ) AS at_risk_percentage,
    AVG(spv.predicted_marks) AS avg_predicted_marks
FROM student_prediction_view spv
JOIN institutions i ON spv.institution_name = i.name
GROUP BY i.name;

-- Create view for grade distribution
CREATE OR REPLACE VIEW grade_distribution_view AS
SELECT 
    i.name AS institution_name,
    p.predicted_grade,
    p.predicted_remark,
    COUNT(*) AS student_count,
    ROUND((COUNT(*) / total.total_students) * 100, 2) AS percentage
FROM predictions p
JOIN students s ON p.student_id = s.id
JOIN institutions i ON s.institution_id = i.id
JOIN (
    SELECT 
        s2.institution_id,
        COUNT(*) AS total_students
    FROM predictions p2
    JOIN students s2 ON p2.student_id = s2.id
    WHERE p2.academic_year = YEAR(CURDATE())
    GROUP BY s2.institution_id
) total ON s.institution_id = total.institution_id
WHERE p.academic_year = YEAR(CURDATE())
GROUP BY i.name, p.predicted_grade, p.predicted_remark, total.total_students
ORDER BY i.name, p.predicted_grade;

-- Create view for teacher dashboard
CREATE OR REPLACE VIEW teacher_dashboard_view AS
SELECT 
    u.id AS teacher_id,
    u.full_name AS teacher_name,
    i.name AS institution_name,
    c.name AS class_name,
    COUNT(s.id) AS total_students,
    SUM(CASE WHEN p.is_at_risk = TRUE THEN 1 ELSE 0 END) AS at_risk_students,
    AVG(sp.current_average) AS class_average,
    AVG(p.predicted_marks) AS predicted_average
FROM users u
JOIN classes c ON u.id = c.teacher_id
JOIN institutions i ON u.institution_id = i.id
JOIN students s ON c.id = s.class_id
LEFT JOIN student_performance sp ON s.id = sp.student_id 
    AND sp.academic_year = YEAR(CURDATE())
LEFT JOIN predictions p ON s.id = p.student_id 
    AND p.academic_year = YEAR(CURDATE())
WHERE u.role = 'teacher' AND s.is_active = TRUE
GROUP BY u.id, u.full_name, i.name, c.name;

-- Stored procedure to get students by risk level
DELIMITER //
CREATE PROCEDURE GetStudentsByRiskLevel(
    IN p_institution_id INT,
    IN p_risk_level ENUM('at_risk', 'safe', 'all')
)
BEGIN
    IF p_risk_level = 'at_risk' THEN
        SELECT * FROM student_prediction_view 
        WHERE institution_name = (SELECT name FROM institutions WHERE id = p_institution_id)
        AND is_at_risk = TRUE
        ORDER BY risk_score DESC;
    ELSEIF p_risk_level = 'safe' THEN
        SELECT * FROM student_prediction_view 
        WHERE institution_name = (SELECT name FROM institutions WHERE id = p_institution_id)
        AND is_at_risk = FALSE
        ORDER BY predicted_marks DESC;
    ELSE
        SELECT * FROM student_prediction_view 
        WHERE institution_name = (SELECT name FROM institutions WHERE id = p_institution_id)
        ORDER BY is_at_risk DESC, risk_score DESC;
    END IF;
END //
DELIMITER ;

-- Stored procedure to generate institution statistics
DELIMITER //
CREATE PROCEDURE GetInstitutionStatistics(
    IN p_institution_id INT
)
BEGIN
    SELECT 
        i.name AS institution_name,
        COUNT(s.id) AS total_students,
        SUM(CASE WHEN p.is_at_risk = TRUE THEN 1 ELSE 0 END) AS at_risk_students,
        ROUND(AVG(sp.current_average), 2) AS current_average,
        ROUND(AVG(p.predicted_marks), 2) AS predicted_average,
        ROUND(AVG(p.confidence_level), 2) AS avg_confidence,
        SUM(CASE WHEN p.predicted_grade IN ('1', '2') THEN 1 ELSE 0 END) AS distinction_students,
        SUM(CASE WHEN p.predicted_grade IN ('3', '4', '5', '6') THEN 1 ELSE 0 END) AS credit_students,
        SUM(CASE WHEN p.predicted_grade IN ('7', '8') THEN 1 ELSE 0 END) AS pass_students,
        SUM(CASE WHEN p.predicted_grade = '9' THEN 1 ELSE 0 END) AS fail_students
    FROM institutions i
    LEFT JOIN students s ON i.id = s.institution_id AND s.is_active = TRUE
    LEFT JOIN student_performance sp ON s.id = sp.student_id 
        AND sp.academic_year = YEAR(CURDATE())
    LEFT JOIN predictions p ON s.id = p.student_id 
        AND p.academic_year = YEAR(CURDATE())
    WHERE i.id = p_institution_id
    GROUP BY i.id, i.name;
END //
DELIMITER ;

-- Stored procedure to update student prediction
DELIMITER //
CREATE PROCEDURE UpdateStudentPrediction(
    IN p_student_id INT,
    IN p_predicted_marks DECIMAL(5,2),
    IN p_predicted_grade ENUM('1', '2', '3', '4', '5', '6', '7', '8', '9'),
    IN p_predicted_remark ENUM('Strong Distinction', 'Weak Distinction', 'Credit', 'Pass', 'Fail'),
    IN p_confidence_level DECIMAL(5,2),
    IN p_risk_score DECIMAL(5,2),
    IN p_model_used VARCHAR(100),
    IN p_created_by INT
)
BEGIN
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        RESIGNAL;
    END;
    
    START TRANSACTION;
    
    -- Insert new prediction
    INSERT INTO predictions (
        student_id, predicted_marks, predicted_grade, predicted_remark,
        confidence_level, risk_score, model_used, academic_year, created_by
    ) VALUES (
        p_student_id, p_predicted_marks, p_predicted_grade, p_predicted_remark,
        p_confidence_level, p_risk_score, p_model_used, YEAR(CURDATE()), p_created_by
    );
    
    COMMIT;
    
    SELECT 'Prediction updated successfully' AS message;
END //
DELIMITER ;

-- Function to calculate MSCE grade from marks
DELIMITER //
CREATE FUNCTION GetMSCEGrade(marks DECIMAL(5,2)) 
RETURNS ENUM('1', '2', '3', '4', '5', '6', '7', '8', '9')
READS SQL DATA
DETERMINISTIC
BEGIN
    DECLARE grade ENUM('1', '2', '3', '4', '5', '6', '7', '8', '9');
    
    IF marks >= 80 THEN SET grade = '1';
    ELSEIF marks >= 70 THEN SET grade = '2';
    ELSEIF marks >= 65 THEN SET grade = '3';
    ELSEIF marks >= 60 THEN SET grade = '4';
    ELSEIF marks >= 55 THEN SET grade = '5';
    ELSEIF marks >= 50 THEN SET grade = '6';
    ELSEIF marks >= 45 THEN SET grade = '7';
    ELSEIF marks >= 40 THEN SET grade = '8';
    ELSE SET grade = '9';
    END IF;
    
    RETURN grade;
END //
DELIMITER ;

-- Function to get MSCE remark from grade
DELIMITER //
CREATE FUNCTION GetMSCERemark(grade ENUM('1', '2', '3', '4', '5', '6', '7', '8', '9')) 
RETURNS ENUM('Strong Distinction', 'Weak Distinction', 'Credit', 'Pass', 'Fail')
READS SQL DATA
DETERMINISTIC
BEGIN
    DECLARE remark ENUM('Strong Distinction', 'Weak Distinction', 'Credit', 'Pass', 'Fail');
    
    CASE grade
        WHEN '1' THEN SET remark = 'Strong Distinction';
        WHEN '2' THEN SET remark = 'Weak Distinction';
        WHEN '3', '4', '5', '6' THEN SET remark = 'Credit';
        WHEN '7', '8' THEN SET remark = 'Pass';
        WHEN '9' THEN SET remark = 'Fail';
    END CASE;
    
    RETURN remark;
END //
DELIMITER ;
