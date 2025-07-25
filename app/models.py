from . import db
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

class User(UserMixin, db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(255), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    full_name = db.Column(db.String(255), nullable=False)
    role = db.Column(db.Enum('admin', 'headteacher', 'teacher', 'ministry'), nullable=False)
    institution_id = db.Column(db.Integer)
    is_active = db.Column(db.Boolean, default=True)
    last_login = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

class Grade(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.String(32), nullable=False)
    subject = db.Column(db.String(64), nullable=False)
    score = db.Column(db.Float, nullable=False)
    teacher_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

class Report(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    teacher_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    file_path = db.Column(db.String(256), nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

class Institution(db.Model):
    __tablename__ = 'institutions'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(255), nullable=False)
    type = db.Column(db.String(50), nullable=False)
    location = db.Column(db.String(255), nullable=False)
    contact_email = db.Column(db.String(255), nullable=False)
    contact_phone = db.Column(db.String(50), nullable=False)

class Class(db.Model):
    __tablename__ = 'classes'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(255), nullable=False)
    form_level = db.Column(db.String(50), nullable=False)
    section = db.Column(db.String(10), nullable=False)
    teacher_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    institution_id = db.Column(db.Integer, db.ForeignKey('institutions.id'))
    academic_year = db.Column(db.Integer, nullable=False) 

class StudentPerformance(db.Model):
    __tablename__ = 'student_performance'
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, nullable=False)
    subject = db.Column(db.String(100), nullable=False, default='Mathematics')
    form_1_average = db.Column(db.Numeric(5,2))
    form_2_average = db.Column(db.Numeric(5,2))
    form_3_average = db.Column(db.Numeric(5,2))
    form_4_mock_exam = db.Column(db.Numeric(5,2))
    attendance_rate = db.Column(db.Numeric(5,2))
    socioeconomic_status = db.Column(db.Enum('low', 'medium', 'high'))
    current_average = db.Column(db.Numeric(5,2))
    academic_year = db.Column(db.Integer, nullable=False)
    term = db.Column(db.Enum('Term 1', 'Term 2', 'Term 3'), nullable=False)
    created_at = db.Column(db.DateTime, default=db.func.current_timestamp())
    updated_at = db.Column(db.DateTime, default=db.func.current_timestamp(), onupdate=db.func.current_timestamp())

class Prediction(db.Model):
    __tablename__ = 'predictions'
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, nullable=False)
    predicted_marks = db.Column(db.Numeric(5,2), nullable=False)
    predicted_grade = db.Column(db.Enum('1', '2', '3', '4', '5', '6', '7', '8', '9'), nullable=False)
    predicted_remark = db.Column(db.Enum('Strong Distinction', 'Weak Distinction', 'Credit', 'Pass', 'Fail'), nullable=False)
    confidence_level = db.Column(db.Numeric(5,2), nullable=False)
    risk_score = db.Column(db.Numeric(5,2), nullable=False)
    is_at_risk = db.Column(db.Boolean)
    model_used = db.Column(db.String(100), nullable=False, default='SVM_RBF')
    prediction_date = db.Column(db.DateTime, default=db.func.current_timestamp())
    academic_year = db.Column(db.Integer, nullable=False)
    created_by = db.Column(db.Integer, nullable=False)
    created_at = db.Column(db.DateTime, default=db.func.current_timestamp()) 