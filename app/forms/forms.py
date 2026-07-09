from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, BooleanField, SubmitField
from wtforms.validators import DataRequired, Email, Length, EqualTo, ValidationError, Optional, URL
from app.models import User

class RegistrationForm(FlaskForm):
    username = StringField('Username', validators=[
        DataRequired(message="Username is required."),
        Length(min=3, max=64, message="Username must be between 3 and 64 characters.")
    ])
    email = StringField('Email Address', validators=[
        DataRequired(message="Email is required."),
        Email(message="Please enter a valid email address."),
        Length(max=120, message="Email must be less than 120 characters.")
    ])
    password = PasswordField('Master Password', validators=[
        DataRequired(message="Master Password is required."),
        Length(min=8, message="Master Password must be at least 8 characters long.")
    ])
    confirm_password = PasswordField('Confirm Master Password', validators=[
        DataRequired(message="Please confirm your password."),
        EqualTo('password', message="Passwords must match.")
    ])
    submit = SubmitField('Create Account')
    
    def validate_username(self, username):
        user = User.query.filter_by(username=username.data.strip()).first()
        if user:
            raise ValidationError('Username is already registered.')
            
    def validate_email(self, email):
        user = User.query.filter_by(email=email.data.strip().lower()).first()
        if user:
            raise ValidationError('Email address is already registered.')

class LoginForm(FlaskForm):
    email = StringField('Email Address', validators=[
        DataRequired(message="Email is required."),
        Email(message="Please enter a valid email address.")
    ])
    password = PasswordField('Password', validators=[
        DataRequired(message="Password is required.")
    ])
    remember = BooleanField('Remember Me')
    submit = SubmitField('Log In')

class SavedCredentialForm(FlaskForm):
    title = StringField('Service Name (e.g., GitHub, Google)', validators=[
        DataRequired(message="Service title is required."),
        Length(max=100, message="Title must be under 100 characters.")
    ])
    url = StringField('Website URL (Optional)', validators=[
        Optional(),
        Length(max=200, message="URL must be under 200 characters.")
    ])
    username = StringField('Username / Email', validators=[
        DataRequired(message="Username or email for the service is required."),
        Length(max=100, message="Username must be under 100 characters.")
    ])
    password = PasswordField('Service Password', validators=[
        DataRequired(message="Password is required."),
        Length(max=200, message="Password must be under 200 characters.")
    ])
    submit = SubmitField('Save to Vault')
