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