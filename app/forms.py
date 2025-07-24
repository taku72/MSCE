from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, SelectField, FloatField, FileField
from wtforms.validators import DataRequired, Length

class LoginForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired()])
    password = PasswordField('Password', validators=[DataRequired()])
    submit = SubmitField('Login')

class CreateUserForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired(), Length(min=3, max=64)])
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