from flask_wtf import FlaskForm
from wtforms import StringField, BooleanField, SelectField, TextAreaField, DateTimeField, IntegerField, SubmitField
from wtforms.validators import DataRequired, Email, Length, Optional

class UserManagementForm(FlaskForm):
    username = StringField('Username', validators=[
        DataRequired(),
        Length(min=3, max=50)
    ])
    
    email = StringField('Email', validators=[
        DataRequired(),
        Email(),
        Length(max=100)
    ])
    
    user_type = SelectField('User Type', choices=[
        ('Client', 'Client'),
        ('Professional', 'Professional')
    ])
    
    is_admin = BooleanField('Admin Status')
    
    admin_type = SelectField('Admin Type', choices=[
        ('', 'None'),
        ('Admin_user', 'User Admin'),
        ('Admin_Appoint', 'Appointment Admin'),
        ('Admin_super', 'Super Admin')
    ], validators=[Optional()])
    
    is_flagged = BooleanField('Flagged')
    
    is_warned = BooleanField('Warned')
    
    submit = SubmitField('Update User')

class AppointmentManagementForm(FlaskForm):
    client_id = SelectField('Client', coerce=int, validators=[DataRequired()])
    
    professional_id = SelectField('Professional', coerce=int, validators=[DataRequired()])
    
    service_type = SelectField('Service Type', choices=[
        ('Hair Cut', 'Hair Cut'),
        ('Hair Styling', 'Hair Styling'),
        ('Hair Color', 'Hair Color'),
        ('Highlights', 'Highlights'),
        ('Perm', 'Perm'),
    ], validators=[DataRequired()])
    
    datetime = DateTimeField('Date and Time', format='%Y-%m-%d %H:%M', validators=[DataRequired()])
    
    duration = IntegerField('Duration (minutes)', validators=[DataRequired()])
    
    status = SelectField('Status', choices=[
        ('Pending', 'Pending'),
        ('Confirmed', 'Confirmed'),
        ('Completed', 'Completed'),
        ('Cancelled', 'Cancelled')
    ], validators=[DataRequired()])
    
    notes = TextAreaField('Notes', validators=[Optional(), Length(max=500)])
    
    submit = SubmitField('Update Appointment')

class AdminLogFilterForm(FlaskForm):
    admin_id = IntegerField('Admin ID', validators=[Optional()])
    
    action = SelectField('Action', choices=[
        ('', 'All Actions'),
        ('edit_user', 'Edit User'),
        ('flag_user', 'Flag User'),
        ('warn_user', 'Warn User'),
        ('delete_user', 'Delete User'),
        ('edit_appointment', 'Edit Appointment'),
        ('delete_appointment', 'Delete Appointment'),
        ('delete_report', 'Delete Report')
    ], validators=[Optional()])
    
    target_type = SelectField('Target Type', choices=[
        ('', 'All Types'),
        ('user', 'User'),
        ('appointment', 'Appointment'),
        ('report', 'Report')
    ], validators=[Optional()])
    
    submit = SubmitField('Filter')