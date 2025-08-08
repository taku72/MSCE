from flask import Blueprint, render_template, redirect, url_for, flash, request, send_file, abort, current_app
from flask_login import login_user, logout_user, login_required, current_user
from . import db, login_manager
from .models import User, Grade, Report, Institution, Class, StudentPerformance, Prediction
from .forms import LoginForm, CreateUserForm, GradeUploadForm, IndividualGradeForm, PredictPerformanceForm, InstitutionForm, ClassForm, StudentPerformanceForm
from .utils import load_model, predict_with_model, save_report
import pandas as pd
import os
import joblib
from sqlalchemy import text, or_
from flask_wtf import FlaskForm
from wtforms import StringField, SubmitField, DateField, SelectField
from wtforms.validators import DataRequired
import csv
from datetime import datetime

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
    
    # System statistics
    total_users = User.query.count()
    total_teachers = User.query.filter_by(role='teacher').count()
    total_headteachers = User.query.filter_by(role='headteacher').count()
    total_students = db.session.execute(text('SELECT COUNT(*) FROM students')).scalar() or 0
    total_predictions = Prediction.query.count()
    total_institutions = Institution.query.count()
    total_classes = Class.query.count()
    total_performance_records = StudentPerformance.query.count()
    
    # Recent activity
    recent_users = User.query.order_by(User.created_at.desc()).limit(5).all()
    recent_predictions = Prediction.query.order_by(Prediction.prediction_date.desc()).limit(5).all()
    
    form = CreateUserForm()
    if form.validate_on_submit():
        if User.query.filter_by(email=form.email.data).first():
            flash('Email already exists.', 'danger')
        else:
            user = User(email=form.email.data, full_name=form.full_name.data, role=form.role.data)
            user.set_password(form.password.data)
            db.session.add(user)
            db.session.commit()
            flash(f'{form.role.data.capitalize()} created successfully.', 'success')
            return redirect(url_for('main.admin_dashboard'))
    
    return render_template('admin_dashboard.html', 
                         form=form,
                         total_users=total_users,
                         total_teachers=total_teachers,
                         total_headteachers=total_headteachers,
                         total_students=total_students,
                         total_predictions=total_predictions,
                         total_institutions=total_institutions,
                         total_classes=total_classes,
                         total_performance_records=total_performance_records,
                         recent_users=recent_users,
                         recent_predictions=recent_predictions)

@bp.route('/admin/users')
@login_required
def admin_users():
    if current_user.role != 'admin':
        flash('Access denied.', 'danger')
        return redirect(url_for('main.login'))
    
    users = User.query.order_by(User.created_at.desc()).all()
    return render_template('admin_users.html', users=users)

@bp.route('/admin/users/delete/<int:user_id>', methods=['POST'])
@login_required
def delete_user(user_id):
    if current_user.role != 'admin':
        flash('Access denied.', 'danger')
        return redirect(url_for('main.login'))
    
    user = User.query.get_or_404(user_id)
    if user.id == current_user.id:
        flash('You cannot delete your own account.', 'danger')
    else:
        db.session.delete(user)
        db.session.commit()
        flash(f'User {user.full_name} deleted successfully.', 'success')
    
    return redirect(url_for('main.admin_users'))

@bp.route('/admin/users/toggle/<int:user_id>', methods=['POST'])
@login_required
def toggle_user_status(user_id):
    if current_user.role != 'admin':
        flash('Access denied.', 'danger')
        return redirect(url_for('main.login'))
    
    user = User.query.get_or_404(user_id)
    if user.id == current_user.id:
        flash('You cannot deactivate your own account.', 'danger')
    else:
        user.is_active = not user.is_active
        db.session.commit()
        status = 'activated' if user.is_active else 'deactivated'
        flash(f'User {user.full_name} {status} successfully.', 'success')
    
    return redirect(url_for('main.admin_users'))

@bp.route('/admin/database')
@login_required
def admin_database():
    if current_user.role != 'admin':
        flash('Access denied.', 'danger')
        return redirect(url_for('main.login'))
    
    # Database statistics
    table_stats = {}
    tables = ['users', 'institutions', 'classes', 'students', 'student_performance', 'predictions', 'reports', 'grades']
    
    for table in tables:
        try:
            count = db.session.execute(text(f'SELECT COUNT(*) FROM {table}')).scalar()
            table_stats[table] = count
        except:
            table_stats[table] = 0
    
    return render_template('admin_database.html', table_stats=table_stats)

@bp.route('/admin/database/backup', methods=['POST'])
@login_required
def backup_database():
    if current_user.role != 'admin':
        flash('Access denied.', 'danger')
        return redirect(url_for('main.login'))
    
    try:
        # Create backup directory
        backup_dir = os.path.join(current_app.root_path, '..', 'backups')
        os.makedirs(backup_dir, exist_ok=True)
        
        # Generate backup filename with timestamp
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        backup_file = os.path.join(backup_dir, f'backup_{timestamp}.sql')
        
        # For now, just create a backup info file
        with open(backup_file, 'w') as f:
            f.write(f"-- MSCE Prediction System Backup\n")
            f.write(f"-- Created: {datetime.now()}\n")
            f.write(f"-- Tables: users, institutions, classes, students, student_performance, predictions, reports, grades\n")
        
        flash('Database backup initiated successfully.', 'success')
    except Exception as e:
        flash(f'Backup failed: {str(e)}', 'danger')
    
    return redirect(url_for('main.admin_database'))

# --- Teacher ---
@bp.route('/teacher', methods=['GET', 'POST'])
@login_required
def teacher_dashboard():
    if current_user.role != 'teacher':
        flash('Access denied.', 'danger')
        return redirect(url_for('main.login'))
    # Stats
    num_students = db.session.execute(text('SELECT COUNT(*) FROM students')).scalar()
    num_predictions = Prediction.query.filter_by(created_by=current_user.id).count()
    num_performance = StudentPerformance.query.count()
    return render_template('teacher_dashboard.html', num_students=num_students, num_predictions=num_predictions, num_performance=num_performance)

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
    # Get all students with performance records and show their names
    students = db.session.execute(
        text('SELECT DISTINCT s.id, s.first_name, s.last_name FROM students s '
             'JOIN student_performance sp ON s.id = sp.student_id')
    ).fetchall()
    student_choices = [(s.id, f"{s.first_name} {s.last_name} (ID: {s.id})") for s in students]
    form = PredictPerformanceForm()
    form.student_id.choices = student_choices
    prediction = None
    selected_student = None
    grades = []
    probabilities = None
    feature_importances = None
    perf_fields = [
        'form_1_average', 'form_2_average', 'form_3_average', 'form_4_mock_exam', 'attendance_rate'
    ]
    model_fields = [
        'score_1', 'score_2', 'score_3', 'score_4', 'score_5'
    ]
    score_fields = model_fields
    if form.validate_on_submit():
        selected_student = form.student_id.data
        model_name = form.model_name.data
        # Fetch the latest student_performance record for this student
        perf = StudentPerformance.query.filter_by(student_id=selected_student).order_by(StudentPerformance.created_at.desc()).first()
        if not perf:
            flash('No performance data found for this student.', 'warning')
        else:
            X = pd.DataFrame([[getattr(perf, f) for f in perf_fields]], columns=model_fields)
            try:
                model = load_model(model_name)
                if 'svm' in model_name.lower() or 'knn' in model_name.lower() or 'logreg' in model_name.lower():
                    scaler = joblib.load('models/standard_scaler.pkl')
                    X_scaled = scaler.transform(X)
                    pred = model.predict(X_scaled)
                    probabilities = model.predict_proba(X_scaled)[0] if hasattr(model, 'predict_proba') else None
                elif 'xgboost' in model_name.lower():
                    pred = model.predict(X) + 1
                    probabilities = model.predict_proba(X)[0] if hasattr(model, 'predict_proba') else None
                else:
                    pred = model.predict(X)
                    probabilities = model.predict_proba(X)[0] if hasattr(model, 'predict_proba') else None
                prediction = pred[-1] if hasattr(pred, '__getitem__') else pred
                feature_importances = model.feature_importances_ if hasattr(model, 'feature_importances_') else None
                # Insert prediction into predictions table
                pred_grade = str(int(round(float(prediction))))
                pred_remark = (
                    'Strong Distinction' if pred_grade == '1' else
                    'Weak Distinction' if pred_grade == '2' else
                    'Credit' if pred_grade in ['3', '4', '5'] else
                    'Pass' if pred_grade in ['6', '7'] else
                    'Fail'
                )
                confidence = float(max(probabilities)) * 100 if probabilities is not None else 0.0
                risk_score = 100.0 if pred_grade in ['7', '8', '9'] else 0.0
                is_at_risk = pred_grade in ['7', '8', '9']
                new_pred = Prediction(
                    student_id=selected_student,
                    predicted_marks=prediction,
                    predicted_grade=pred_grade,
                    predicted_remark=pred_remark,
                    confidence_level=confidence,
                    risk_score=risk_score,
                    is_at_risk=is_at_risk,
                    model_used=model_name,
                    academic_year=perf.academic_year,
                    created_by=current_user.id
                )
                db.session.add(new_pred)
                db.session.commit()
            except Exception as e:
                flash(f'Prediction error: {str(e)}', 'danger')
                probabilities = None
                feature_importances = None
    return render_template('predict_performance.html', form=form, prediction=prediction, grades=grades, selected_student=selected_student, probabilities=probabilities, feature_importances=feature_importances, score_fields=score_fields, zip=zip)

@bp.route('/predictions')
@login_required
def predictions():
    if current_user.role != 'teacher':
        abort(403)
    preds = Prediction.query.order_by(Prediction.created_at.desc()).all()
    return render_template('predictions.html', predictions=preds)

@bp.route('/predictions/report', methods=['POST'])
@login_required
def generate_predictions_report():
    if current_user.role != 'teacher':
        abort(403)
    preds = Prediction.query.filter_by(created_by=current_user.id).order_by(Prediction.created_at.desc()).all()
    if not preds:
        flash('No predictions to report.', 'warning')
        return redirect(url_for('main.predictions'))
    # Generate CSV
    import os
    reports_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'reports')
    os.makedirs(reports_dir, exist_ok=True)
    filename = f'predictions_report_teacher_{current_user.id}_{pd.Timestamp.now().strftime("%Y%m%d%H%M%S")}.csv'
    file_path = os.path.join(reports_dir, filename)
    with open(file_path, 'w', newline='') as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(['Student ID', 'Predicted Marks', 'Grade', 'Remark', 'Confidence', 'Risk Score', 'At Risk?', 'Model', 'Year', 'Date'])
        for p in preds:
            writer.writerow([
                p.student_id, p.predicted_marks, p.predicted_grade, p.predicted_remark,
                p.confidence_level, p.risk_score, 'Yes' if p.is_at_risk else 'No',
                p.model_used, p.academic_year, p.created_at.strftime('%Y-%m-%d') if p.created_at else ''
            ])
    # Insert into reports table
    report = Report(teacher_id=current_user.id, file_path=file_path)
    db.session.add(report)
    db.session.commit()
    flash('Predictions report generated.', 'success')
    return redirect(url_for('main.predictions'))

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

@bp.route('/headteacher/reports')
@login_required
def headteacher_reports():
    if current_user.role != 'headteacher':
        abort(403)
    reports = Report.query.order_by(Report.timestamp.desc()).all()
    return render_template('headteacher_reports.html', reports=reports)

@bp.route('/headteacher/reports/download/<int:report_id>')
@login_required
def download_headteacher_report(report_id):
    if current_user.role != 'headteacher':
        abort(403)
    report = Report.query.get_or_404(report_id)
    return send_file(report.file_path, as_attachment=True)

@bp.route('/institutions')
@login_required
def institutions():
    if current_user.role != 'admin':
        abort(403)
    # Filters and search
    search_query = request.args.get('q', '').strip()
    type_filter = request.args.get('type', '').strip()
    sort = request.args.get('sort', 'name')

    query = Institution.query

    if search_query:
        like = f"%{search_query}%"
        query = query.filter(
            or_(
                Institution.name.ilike(like),
                Institution.location.ilike(like),
                Institution.contact_email.ilike(like),
                Institution.contact_phone.ilike(like),
                Institution.type.ilike(like)
            )
        )

    if type_filter:
        query = query.filter_by(type=type_filter)

    if sort == 'name':
        query = query.order_by(Institution.name.asc())
    elif sort == 'type':
        query = query.order_by(Institution.type.asc(), Institution.name.asc())
    elif sort == 'location':
        query = query.order_by(Institution.location.asc())
    else:
        query = query.order_by(Institution.name.asc())

    institutions = query.all()

    # Distinct types for filter dropdown
    distinct_types = [t[0] for t in db.session.query(Institution.type).distinct().all() if t[0]]

    return render_template(
        'institutions.html',
        institutions=institutions,
        q=search_query,
        selected_type=type_filter,
        distinct_types=distinct_types,
        sort=sort,
        total=len(institutions)
    )

@bp.route('/institutions/add', methods=['GET', 'POST'])
@login_required
def add_institution():
    if current_user.role != 'admin':
        abort(403)
    form = InstitutionForm()
    if form.validate_on_submit():
        inst = Institution(
            name=form.name.data,
            type=form.type.data,
            location=form.location.data,
            contact_email=form.contact_email.data,
            contact_phone=form.contact_phone.data
        )
        db.session.add(inst)
        db.session.commit()
        flash('Institution added.', 'success')
        return redirect(url_for('main.institutions'))
    return render_template('institution_form.html', form=form, action='Add')

@bp.route('/institutions/edit/<int:inst_id>', methods=['GET', 'POST'])
@login_required
def edit_institution(inst_id):
    if current_user.role != 'admin':
        abort(403)
    inst = Institution.query.get_or_404(inst_id)
    form = InstitutionForm(obj=inst)
    if form.validate_on_submit():
        inst.name = form.name.data
        inst.type = form.type.data
        inst.location = form.location.data
        inst.contact_email = form.contact_email.data
        inst.contact_phone = form.contact_phone.data
        db.session.commit()
        flash('Institution updated.', 'success')
        return redirect(url_for('main.institutions'))
    return render_template('institution_form.html', form=form, action='Edit')

@bp.route('/institutions/delete/<int:inst_id>', methods=['POST'])
@login_required
def delete_institution(inst_id):
    if current_user.role != 'admin':
        abort(403)
    inst = Institution.query.get_or_404(inst_id)
    db.session.delete(inst)
    db.session.commit()
    flash('Institution deleted.', 'success')
    return redirect(url_for('main.institutions'))

@bp.route('/classes')
@login_required
def classes():
    if current_user.role not in ['admin', 'headteacher']:
        abort(403)
    classes = Class.query.all()
    return render_template('classes.html', classes=classes)

@bp.route('/classes/add', methods=['GET', 'POST'])
@login_required
def add_class():
    if current_user.role not in ['admin', 'headteacher']:
        abort(403)
    form = ClassForm()
    # Populate teacher and institution choices
    form.teacher_id.choices = [(u.id, u.full_name) for u in User.query.filter_by(role='teacher').all()]
    form.institution_id.choices = [(i.id, i.name) for i in Institution.query.all()]
    if form.validate_on_submit():
        cls = Class(
            name=form.name.data,
            form_level=form.form_level.data,
            section=form.section.data,
            teacher_id=form.teacher_id.data,
            institution_id=form.institution_id.data,
            academic_year=form.academic_year.data
        )
        db.session.add(cls)
        db.session.commit()
        flash('Class added.', 'success')
        return redirect(url_for('main.classes'))
    return render_template('class_form.html', form=form, action='Add')

@bp.route('/classes/edit/<int:class_id>', methods=['GET', 'POST'])
@login_required
def edit_class(class_id):
    if current_user.role not in ['admin', 'headteacher']:
        abort(403)
    cls = Class.query.get_or_404(class_id)
    form = ClassForm(obj=cls)
    form.teacher_id.choices = [(u.id, u.full_name) for u in User.query.filter_by(role='teacher').all()]
    form.institution_id.choices = [(i.id, i.name) for i in Institution.query.all()]
    if form.validate_on_submit():
        cls.name = form.name.data
        cls.form_level = form.form_level.data
        cls.section = form.section.data
        cls.teacher_id = form.teacher_id.data
        cls.institution_id = form.institution_id.data
        cls.academic_year = form.academic_year.data
        db.session.commit()
        flash('Class updated.', 'success')
        return redirect(url_for('main.classes'))
    return render_template('class_form.html', form=form, action='Edit')

@bp.route('/performance')
@login_required
def performance():
    if current_user.role != 'teacher':
        abort(403)
    # Show only this teacher's students' performance
    performances = StudentPerformance.query.all()  # Optionally filter by teacher's students
    return render_template('performance.html', performances=performances)

@bp.route('/performance/add', methods=['GET', 'POST'])
@login_required
def add_performance():
    if current_user.role != 'teacher':
        abort(403)
    form = StudentPerformanceForm()
    # Populate student choices (optionally filter by teacher's class)
    students = db.session.execute(text('SELECT id, first_name, last_name FROM students')).fetchall()
    form.student_id.choices = [(s.id, f"{s.first_name} {s.last_name}") for s in students]
    if form.validate_on_submit():
        perf = StudentPerformance(
            student_id=form.student_id.data,
            subject=form.subject.data,
            form_1_average=form.form_1_average.data,
            form_2_average=form.form_2_average.data,
            form_3_average=form.form_3_average.data,
            form_4_mock_exam=form.form_4_mock_exam.data,
            attendance_rate=form.attendance_rate.data,
            socioeconomic_status=form.socioeconomic_status.data,
            current_average=form.current_average.data,
            academic_year=form.academic_year.data,
            term=form.term.data
        )
        db.session.add(perf)
        db.session.commit()
        flash('Student performance added.', 'success')
        return redirect(url_for('main.performance'))
    return render_template('performance_form.html', form=form, action='Add')

class AddStudentForm(FlaskForm):
    student_id = StringField('Student ID', validators=[DataRequired()])
    first_name = StringField('First Name', validators=[DataRequired()])
    last_name = StringField('Last Name', validators=[DataRequired()])
    date_of_birth = DateField('Date of Birth', format='%Y-%m-%d', validators=[DataRequired()])
    gender = SelectField('Gender', choices=[('Male', 'Male'), ('Female', 'Female')], validators=[DataRequired()])
    class_id = SelectField('Class', coerce=int, validators=[DataRequired()])
    institution_id = SelectField('Institution', coerce=int, validators=[DataRequired()])
    guardian_name = StringField('Guardian Name', validators=[DataRequired()])
    guardian_phone = StringField('Guardian Phone', validators=[DataRequired()])
    enrollment_date = DateField('Enrollment Date', format='%Y-%m-%d', validators=[DataRequired()])
    submit = SubmitField('Add Student')

@bp.route('/students')
@login_required
def students():
    if current_user.role != 'teacher':
        abort(403)
    students = db.session.execute(text('SELECT * FROM students')).fetchall()
    return render_template('students.html', students=students)

@bp.route('/students/add', methods=['GET', 'POST'])
@login_required
def add_student():
    if current_user.role != 'teacher':
        abort(403)
    form = AddStudentForm()
    # Populate class and institution choices
    classes = Class.query.all()
    form.class_id.choices = [(c.id, c.name) for c in classes]
    institutions = Institution.query.all()
    form.institution_id.choices = [(i.id, i.name) for i in institutions]
    if form.validate_on_submit():
        db.session.execute(text('''
            INSERT INTO students (student_id, first_name, last_name, date_of_birth, gender, class_id, institution_id, guardian_name, guardian_phone, enrollment_date)
            VALUES (:student_id, :first_name, :last_name, :date_of_birth, :gender, :class_id, :institution_id, :guardian_name, :guardian_phone, :enrollment_date)
        '''), {
            'student_id': form.student_id.data,
            'first_name': form.first_name.data,
            'last_name': form.last_name.data,
            'date_of_birth': form.date_of_birth.data,
            'gender': form.gender.data,
            'class_id': form.class_id.data,
            'institution_id': form.institution_id.data,
            'guardian_name': form.guardian_name.data,
            'guardian_phone': form.guardian_phone.data,
            'enrollment_date': form.enrollment_date.data
        })
        db.session.commit()
        flash('Student added successfully.', 'success')
        return redirect(url_for('main.students'))
    return render_template('student_form.html', form=form, action='Add') 