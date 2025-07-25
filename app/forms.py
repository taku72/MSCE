from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, SelectField, FloatField, FileField
from wtforms.validators import DataRequired, Length, Email

class LoginForm(FlaskForm):
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired()])
    submit = SubmitField('Login')

class CreateUserForm(FlaskForm):
    email = StringField('Email', validators=[DataRequired(), Email()])
    full_name = StringField('Full Name', validators=[DataRequired(), Length(min=3, max=255)])
    password = PasswordField('Password', validators=[DataRequired()])
    role = SelectField('Role', choices=[('teacher', 'Teacher'), ('headteacher', 'Headteacher')], validators=[DataRequired()])
    submit = SubmitField('Create User')

class GradeUploadForm(FlaskForm):
    csv_file = FileField('CSV File')
    submit = SubmitField('Upload CSV')

class IndividualGradeForm(FlaskForm):
    student_id = StringField('Student ID', validators=[DataRequired()])
    subject = StringField('Subject', validators=[DataRequired()])
    score = FloatField('Score', validators=[DataRequired()])
    submit = SubmitField('Add Grade')

class PredictPerformanceForm(FlaskForm):
    student_id = SelectField('Select Student', validators=[DataRequired()], choices=[])
    model_name = SelectField('Model', choices=[
        ('xgboost_model.pkl', 'XGBoost'),
        ('random_forest_classifier_model(1).pkl', 'Random Forest'),
        ('svm_(rbf_kernel)_model(1).pkl', 'SVM (RBF Kernel)'),
        ('decision_tree_regressor_model_tuned.pkl', 'Decision Tree'),
        ('rff_model.pkl', 'Random Forest (Alt)')
    ], validators=[DataRequired()])
    submit = SubmitField('Predict')

class InstitutionForm(FlaskForm):
    name = StringField('Name', validators=[DataRequired(), Length(max=255)])
    type = StringField('Type', validators=[DataRequired(), Length(max=50)])
    location = StringField('Location', validators=[DataRequired(), Length(max=255)])
    contact_email = StringField('Contact Email', validators=[DataRequired(), Email(), Length(max=255)])
    contact_phone = StringField('Contact Phone', validators=[DataRequired(), Length(max=50)])
    submit = SubmitField('Save Institution')

class ClassForm(FlaskForm):
    name = StringField('Name', validators=[DataRequired(), Length(max=255)])
    form_level = StringField('Form Level', validators=[DataRequired(), Length(max=50)])
    section = StringField('Section', validators=[DataRequired(), Length(max=10)])
    teacher_id = SelectField('Teacher', coerce=int, validators=[DataRequired()])
    institution_id = SelectField('Institution', coerce=int, validators=[DataRequired()])
    academic_year = StringField('Academic Year', validators=[DataRequired()])
    submit = SubmitField('Save Class')

class StudentPerformanceForm(FlaskForm):
    student_id = SelectField('Student', coerce=int, validators=[DataRequired()])
    subject = StringField('Subject', default='Mathematics', validators=[DataRequired(), Length(max=100)])
    form_1_average = FloatField('Form 1 Average', validators=[DataRequired()])
    form_2_average = FloatField('Form 2 Average', validators=[DataRequired()])
    form_3_average = FloatField('Form 3 Average', validators=[DataRequired()])
    form_4_mock_exam = FloatField('Form 4 Mock Exam', validators=[DataRequired()])
    attendance_rate = FloatField('Attendance Rate', validators=[DataRequired()])
    socioeconomic_status = SelectField('Socioeconomic Status', choices=[('low', 'Low'), ('medium', 'Medium'), ('high', 'High')], validators=[DataRequired()])
    current_average = FloatField('Current Average', validators=[DataRequired()])
    academic_year = StringField('Academic Year', validators=[DataRequired()])
    term = SelectField('Term', choices=[('Term 1', 'Term 1'), ('Term 2', 'Term 2'), ('Term 3', 'Term 3')], validators=[DataRequired()])
    submit = SubmitField('Save Performance') 