from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, IntegerField, SubmitField, SelectField, BooleanField
from wtforms.validators import DataRequired, Length, Email, EqualTo, URL, Optional

#-------------------------------
class Login(FlaskForm):
    username = StringField('Username', validators=[
        DataRequired(),
        Length(min=3, max=50, message="DO not let it passed 50 ok?!?!?!")
    ])
    
    password = PasswordField('Password', validators=[
        DataRequired()
    ])
    
    submit = SubmitField('Login')

#-------------------------------
class Register(FlaskForm):
    username = StringField('Username', validators=[
        DataRequired(),
        Length(min=3, max=50, message="DO not let it passed 50 ok?!?!?!")
    ])
    
    email = StringField('Email', validators=[
        DataRequired(),
        Email(),
        Length(max=100, message="DO not let it passed 100 ok?!?!?!")
    ])
    
    password = PasswordField('Password', validators=[
        DataRequired(),
        Length(min=6, message="DO not let it passed 6 ok?!?!?!")
    ])
    
    confirm_password = PasswordField('Confirm Password', validators=[
        DataRequired(),
        EqualTo('password', message='must match')
    ])
    
    user_type = SelectField('User Type', choices=[
        ('Client', 'Client'),
        ('Professional', 'Professional')
    ], validators=[Optional()])
    
    profile_pic = StringField('Profile Picture URL', validators=[
        Optional(),
        URL(message="Must be a valid URL"),
        Length(max=255, message="DO not let it passed 255 ok?!?!?!")
    ])
    
    submit = SubmitField('Sign Up')

#-------------------------------
class Profile(FlaskForm):
    email = StringField('Email', validators=[
        DataRequired(),
        Email(),
        Length(max=100, message="DO not let it passed 100 ok?!?!?!")
    ])
    
    password = PasswordField('New Password', validators=[
        Optional(),
        Length(min=6, message="DO not let it passed 6 ok?!?!?!")
    ])
    
    confirm_password = PasswordField('Confirm New Password', validators=[
        Optional(),
        EqualTo('password', message='must match')
    ])
    
    user_type = SelectField('User Type', choices=[
        ('regular', 'Regular User'),
        ('premium', 'Premium User'),
        ('business', 'Business Account')
    ], validators=[Optional()])
    
    profile_pic = StringField('Profile Picture URL', validators=[
        Optional(),
        URL(message="Must be a valid URL"),
        Length(max=255, message="DO not let it passed 255 ok?!?!?!")
    ])
    
    submit = SubmitField('Update')