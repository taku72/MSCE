from flask import Blueprint, render_template, redirect, url_for, flash, request, send_file
from flask_login import login_user, logout_user, login_required, current_user
from . import db, login_manager
from .models import User, Grade, Report
from .forms import LoginForm, CreateUserForm, GradeUploadForm, IndividualGradeForm, PredictPerformanceForm
from .utils import load_model, predict_with_model, save_report
import pandas as pd
import os

bp = Blueprint('main', __name__)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# --- Authentication ---
@bp.route('/', methods=['GET', 'POST'])
@bp.route('/login', methods=['GET', 'POST'])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        if user and user.check_password(form.password.data):
            login_user(user)
            flash('Logged in successfully.', 'success')
            if user.role == 'admin':
                return redirect(url_for('main.admin_dashboard'))
            elif user.role == 'teacher':
                return redirect(url_for('main.teacher_dashboard'))
            elif user.role == 'headteacher':
                return redirect(url_for('main.headteacher_dashboard'))
        else:
            flash('Invalid email or password.', 'danger')
    return render_template('login.html', form=form)

@bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Logged out.', 'info')
    return redirect(url_for('main.login'))

# --- Admin ---
@bp.route('/admin', methods=['GET', 'POST'])
@login_required
def admin_dashboard():
    if current_user.role != 'admin':
        flash('Access denied.', 'danger')
        return redirect(url_for('main.login'))
    form = CreateUserForm()
    if form.validate_on_submit():
        if User.query.filter_by(email=form.email.data).first():
            flash('Email already exists.', 'danger')
        else:
            user = User(email=form.email.data, full_name=form.full_name.data, role=form.role.data)
            user.set_password(form.password.data)
            db.session.add(user)
            db.session.commit()
            flash(f'{form.role.data.capitalize()} created.', 'success')
    return render_template('admin_dashboard.html', form=form)

# --- Teacher ---
@bp.route('/teacher', methods=['GET', 'POST'])
@login_required
def teacher_dashboard():
    if current_user.role != 'teacher':
        flash('Access denied.', 'danger')
        return redirect(url_for('main.login'))
    upload_form = GradeUploadForm()
    indiv_form = IndividualGradeForm()
    # Fetch grades for this teacher
    grades = Grade.query.filter_by(teacher_id=current_user.id).order_by(Grade.timestamp.desc()).all()
    if upload_form.validate_on_submit() and upload_form.csv_file.data:
        try:
            df = pd.read_csv(upload_form.csv_file.data)
            for _, row in df.iterrows():
                grade = Grade(student_id=row['student_id'], subject=row['subject'], score=row['score'], teacher_id=current_user.id)
                db.session.add(grade)
            db.session.commit()
            flash('Grades uploaded successfully.', 'success')
        except Exception as e:
            flash(f'Error uploading CSV: {str(e)}', 'danger')
    if indiv_form.validate_on_submit() and indiv_form.student_id.data:
        try:
            grade = Grade(student_id=indiv_form.student_id.data, subject=indiv_form.subject.data, score=indiv_form.score.data, teacher_id=current_user.id)
            db.session.add(grade)
            db.session.commit()
            flash('Grade added.', 'success')
        except Exception as e:
            flash(f'Error adding grade: {str(e)}', 'danger')
    return render_template('teacher_dashboard.html', upload_form=upload_form, indiv_form=indiv_form, grades=grades)

@bp.route('/teacher/report', methods=['GET', 'POST'])
@login_required
def generate_report():
    if current_user.role != 'teacher':
        flash('Access denied.', 'danger')
        return redirect(url_for('main.login'))
    grades = Grade.query.filter_by(teacher_id=current_user.id).all()
    if not grades:
        flash('No grades to generate report.', 'warning')
        return redirect(url_for('main.teacher_dashboard'))
    df = pd.DataFrame([{ 'student_id': g.student_id, 'subject': g.subject, 'score': g.score } for g in grades])
    try:
        model = load_model('xgboost_model.pkl')  # Example: use xgboost
        df['prediction'] = predict_with_model(model, df[['score']])
        file_path = save_report(df, current_user.id)
        report = Report(teacher_id=current_user.id, file_path=file_path)
        db.session.add(report)
        db.session.commit()
        flash('Report generated.', 'success')
        return send_file(file_path, as_attachment=True)
    except Exception as e:
        flash(f'Error generating report: {str(e)}', 'danger')
        return redirect(url_for('main.teacher_dashboard'))

@bp.route('/teacher/predict', methods=['GET', 'POST'])
@login_required
def predict_performance():
    if current_user.role != 'teacher':
        flash('Access denied.', 'danger')
        return redirect(url_for('main.login'))
    # Get all students this teacher has graded
    student_ids = db.session.query(Grade.student_id).filter_by(teacher_id=current_user.id).distinct().all()
    student_choices = [(sid[0], sid[0]) for sid in student_ids]
    form = PredictPerformanceForm()
    form.student_id.choices = student_choices
    prediction = None
    selected_student = None
    grades = []
    if form.validate_on_submit():
        selected_student = form.student_id.data
        model_name = form.model_name.data
        # Fetch all grades for this student by this teacher
        grades = Grade.query.filter_by(student_id=selected_student, teacher_id=current_user.id).order_by(Grade.timestamp).all()
        if not grades:
            flash('No grades found for this student.', 'warning')
        else:
            # Prepare data for prediction (e.g., use scores as features)
            import numpy as np
            X = np.array([[g.score] for g in grades])
            try:
                model = load_model(model_name)
                pred = predict_with_model(model, X)
                prediction = pred[-1] if hasattr(pred, '__getitem__') else pred
            except Exception as e:
                flash(f'Prediction error: {str(e)}', 'danger')
    return render_template('predict_performance.html', form=form, prediction=prediction, grades=grades, selected_student=selected_student)

# --- Headteacher ---
@bp.route('/headteacher', methods=['GET'])
@login_required
def headteacher_dashboard():
    if current_user.role != 'headteacher':
        flash('Access denied.', 'danger')
        return redirect(url_for('main.login'))
    reports = Report.query.all()
    return render_template('headteacher_dashboard.html', reports=reports)

@bp.route('/headteacher/report/<int:report_id>')
@login_required
def download_report(report_id):
    if current_user.role != 'headteacher':
        flash('Access denied.', 'danger')
        return redirect(url_for('main.login'))
    report = Report.query.get_or_404(report_id)
    return send_file(report.file_path, as_attachment=True) 