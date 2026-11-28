from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileAllowed
from wtforms import StringField, PasswordField, SubmitField
from wtforms.validators import DataRequired, Email, Length, EqualTo


class RegistrationForm(FlaskForm):
    username = StringField(
        'Username',
        validators=[DataRequired(), Length(min=3, max=80)]
    )
    display_name = StringField(
        'Display Name',
        validators=[DataRequired(), Length(min=2, max=120)]
    )
    email = StringField(
        'Email',
        validators=[DataRequired(), Email(), Length(max=120)]
    )
    password = PasswordField(
        'Password',
        validators=[DataRequired(), Length(min=6)]
    )
    confirm_password = PasswordField(
        'Confirm Password',
        validators=[DataRequired(), EqualTo('password', message='Passwords must match.')]
    )
    submit = SubmitField('Register')


class LoginForm(FlaskForm):
    email = StringField(
        'Email',
        validators=[DataRequired(), Email(), Length(max=120)]
    )
    password = PasswordField(
        'Password',
        validators=[DataRequired()]
    )
    submit = SubmitField('Login')


class ProfileForm(FlaskForm):
    display_name = StringField(
        'Display Name',
        validators=[DataRequired(), Length(min=2, max=120)]
    )
    profile_image = FileField(
        'Profile Picture (.jpg, .png, .jpeg)',
        validators=[FileAllowed(['jpg', 'png', 'jpeg'], 'Only .jpg, .png, and .jpeg images are allowed.')]
    )
    submit = SubmitField('Update Profile')