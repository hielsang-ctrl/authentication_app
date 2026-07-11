from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, EmailField, SubmitField
from wtforms.validators import (
    DataRequired, Email, Length, EqualTo, ValidationError
)
from models import User


# ─────────────────────────────────────────────
#  SIGN UP FORM
# ─────────────────────────────────────────────

class SignUpForm(FlaskForm):
    username = StringField(
        "Username",
        validators=[
            DataRequired(message="Username is required"),
            Length(min=3, max=20, message="Username must be 3–20 characters")
        ]
    )
    email = EmailField(
        "Email",
        validators=[
            DataRequired(message="Email is required"),
            Email(message="Enter a valid email address")
        ]
    )
    password = PasswordField(
        "Password",
        validators=[
            DataRequired(message="Password is required"),
            Length(min=6, message="Password must be at least 6 characters")
        ]
    )
    confirm_password = PasswordField(
        "Confirm Password",
        validators=[
            DataRequired(message="Please confirm your password"),
            EqualTo("password", message="Passwords must match")
        ]
    )
    submit = SubmitField("Create Account")

    # Custom validator — checks if email is already registered
    def validate_email(self, email):
        user = User.query.filter_by(email=email.data).first()
        if user:
            raise ValidationError("This email is already registered. Please log in.")

    # Custom validator — checks if username is already taken
    def validate_username(self, username):
        user = User.query.filter_by(username=username.data).first()
        if user:
            raise ValidationError("This username is already taken.")


# ─────────────────────────────────────────────
#  LOGIN FORM
# ─────────────────────────────────────────────

class LoginForm(FlaskForm):
    email = EmailField(
        "Email",
        validators=[
            DataRequired(message="Email is required"),
            Email(message="Enter a valid email address")
        ]
    )
    password = PasswordField(
        "Password",
        validators=[
            DataRequired(message="Password is required")
        ]
    )
    submit = SubmitField("Login")
