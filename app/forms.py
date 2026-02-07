"""WTForms for user input validation."""
from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, PasswordField, BooleanField, SelectField, SubmitField
from wtforms.validators import DataRequired, Email, EqualTo, Length, ValidationError, Optional
from app.models import User, Post


class LoginForm(FlaskForm):
    """Form for user login."""
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired()])
    remember_me = BooleanField('Remember Me')
    submit = SubmitField('Login')


class RegistrationForm(FlaskForm):
    """Form for user registration."""
    username = StringField('Username', validators=[
        DataRequired(),
        Length(min=3, max=80, message='Username must be between 3 and 80 characters.')
    ])
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[
        DataRequired(),
        Length(min=8, message='Password must be at least 8 characters long.')
    ])
    confirm_password = PasswordField('Confirm Password', validators=[
        DataRequired(),
        EqualTo('password', message='Passwords must match.')
    ])
    submit = SubmitField('Register')
    
    def validate_username(self, username: StringField) -> None:
        """Validate that username is unique."""
        user = User.query.filter_by(username=username.data).first()
        if user:
            raise ValidationError('Username already taken. Please choose a different one.')
    
    def validate_email(self, email: StringField) -> None:
        """Validate that email is unique."""
        user = User.query.filter_by(email=email.data).first()
        if user:
            raise ValidationError('Email already registered. Please use a different email or login.')


class PasswordResetRequestForm(FlaskForm):
    """Form for requesting password reset."""
    email = StringField('Email', validators=[DataRequired(), Email()])
    submit = SubmitField('Request Password Reset')
    
    def validate_email(self, email: StringField) -> None:
        """Validate that email exists in database."""
        user = User.query.filter_by(email=email.data).first()
        if not user:
            raise ValidationError('No account found with this email address.')


class PasswordResetForm(FlaskForm):
    """Form for resetting password."""
    password = PasswordField('New Password', validators=[
        DataRequired(),
        Length(min=8, message='Password must be at least 8 characters long.')
    ])
    confirm_password = PasswordField('Confirm New Password', validators=[
        DataRequired(),
        EqualTo('password', message='Passwords must match.')
    ])
    submit = SubmitField('Reset Password')


class PostForm(FlaskForm):
    """Form for creating/editing posts."""
    title = StringField('Title', validators=[
        DataRequired(),
        Length(max=200, message='Title must be less than 200 characters.')
    ])
    content = TextAreaField('Content', validators=[DataRequired()])
    excerpt = TextAreaField('Excerpt', validators=[
        Optional(),
        Length(max=500, message='Excerpt must be less than 500 characters.')
    ])
    status = SelectField('Status', choices=[
        ('draft', 'Draft'),
        ('published', 'Published'),
        ('archived', 'Archived')
    ], validators=[DataRequired()])
    tags = StringField('Tags (comma-separated)', validators=[Optional()])
    submit = SubmitField('Save Post')


class CommentForm(FlaskForm):
    """Form for creating comments."""
    content = TextAreaField('Comment', validators=[
        DataRequired(),
        Length(min=1, max=1000, message='Comment must be between 1 and 1000 characters.')
    ])
    submit = SubmitField('Post Comment')


class ProfileEditForm(FlaskForm):
    """Form for editing user profile."""
    username = StringField('Username', validators=[
        DataRequired(),
        Length(min=3, max=80, message='Username must be between 3 and 80 characters.')
    ])
    bio = TextAreaField('Bio', validators=[
        Optional(),
        Length(max=500, message='Bio must be less than 500 characters.')
    ])
    submit = SubmitField('Update Profile')
    
    def __init__(self, original_username: str, *args, **kwargs):
        """Initialize form with original username for validation.
        
        Args:
            original_username: Current username of the user
        """
        super(ProfileEditForm, self).__init__(*args, **kwargs)
        self.original_username = original_username
    
    def validate_username(self, username: StringField) -> None:
        """Validate that username is unique if changed."""
        if username.data != self.original_username:
            user = User.query.filter_by(username=username.data).first()
            if user:
                raise ValidationError('Username already taken. Please choose a different one.')
