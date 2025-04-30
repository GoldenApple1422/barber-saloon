from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, IntegerField, SubmitField, SelectField, BooleanField, RadioField, FloatField
from wtforms.validators import DataRequired, Length, Email, EqualTo, URL, Optional, NumberRange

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
        ('client', 'Client'),
        ('professional', 'Professional')
    ], validators=[Optional()])

    specialty = StringField('Specialty', validators=[
        Optional(),
        Length(max=100, message="DO not let it passed 100 ok?!?!?!")
    ])
    
    hourly_rate = FloatField('Hourly Rate ($)', validators=[
        Optional(),
        NumberRange(min=0, message="Rate cannot be negative")
    ])
    
    profile_pic = StringField('Profile Picture URL', validators=[
        Optional(),
        URL(message="Must be a valid URL"),
        Length(max=255, message="DO not let it passed 255 ok?!?!?!")
    ])
    
    submit = SubmitField('Update')



    #+===============________________________________________________

class RegisterProfessional(FlaskForm):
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
        
        specialty = StringField('Your Specialty', validators=[
            DataRequired(),
            Length(max=100, message="DO not let it passed 100 ok?!?!?!")
        ])
        
        hourly_rate = FloatField('Your Hourly Rate ($)', validators=[
            DataRequired(),
            NumberRange(min=0, message="DO not let it passed 100 ok?!?!?!")
        ])
        
        profile_pic = StringField('Profile Picture URL', validators=[
            Optional(),
            URL(message="Must be a valid URL"),
            Length(max=255, message="DO not let it passed 255 ok?!?!?!")
        ])
        
        submit = SubmitField('Sign up')

    