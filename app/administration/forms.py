"""
Forms for the administration section of the application.
Contains form classes for managing users, appointments, reports, and filtering data.
"""
from flask_wtf import FlaskForm
from wtforms import StringField, BooleanField, SelectField, TextAreaField, DateTimeField, IntegerField, SubmitField, DateField
from wtforms.validators import DataRequired, Email, Length, Optional

class UserManagementForm(FlaskForm):
    """
    Form for administrators to create or update user information.
    Handles user profile data, permissions, and status flags.
    """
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
    """
    Form for administrators to create or update appointment information.
    Handles scheduling, service details, and appointment status.
    """
    client_id = SelectField('Client', coerce=int, validators=[DataRequired()])
    
    professional_id = SelectField('Professional', coerce=int, validators=[DataRequired()])
    
    service_type = SelectField('Service Type', choices=[
        ('Hair Cut', 'Hair Cut'),
        ('Hair Styling', 'Hair Styling'),
        ('Hair Color', 'Hair Color'),
        ('Highlights', 'Highlights'),
        ('Perm', 'Perm'),
        ('Fade', 'Fade'),
    ], validators=[DataRequired()])
    
    datetime = DateTimeField('Date and Time', format='%Y-%m-%d %H:%M', validators=[DataRequired()])
    
    duration = IntegerField('Duration (minutes)', validators=[DataRequired()])
    
    status = SelectField('Status', choices=[
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled')
    ], validators=[DataRequired()])
    
    notes = TextAreaField('Notes', validators=[Optional(), Length(max=500)])
    
    submit = SubmitField('Update Appointment')

class AdminLogFilterForm(FlaskForm):
    """
    Form for filtering admin activity logs.
    Allows administrators to search logs by admin, action type, target and date range.
    """
    admin_id = SelectField('Admin', coerce=str, validators=[Optional()])
    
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
    
    date_from = DateField('From Date', format='%Y-%m-%d', validators=[Optional()])
    
    date_to = DateField('To Date', format='%Y-%m-%d', validators=[Optional()])
    
    submit = SubmitField('Filter')

class UserFilterForm(FlaskForm):
    """
    Form for filtering users in the admin dashboard.
    Allows administrators to search users by various attributes and statuses.
    """
    username = StringField('Username', validators=[Optional()])
    
    email = StringField('Email', validators=[Optional()])
    
    user_type = SelectField('User Type', choices=[
        ('', 'All Types'),
        ('Client', 'Client'),
        ('Professional', 'Professional')
    ], validators=[Optional()])
    
    is_admin = SelectField('Admin Status', choices=[
        ('', 'All Users'),
        ('true', 'Admin Users'),
        ('false', 'Regular Users')
    ], validators=[Optional()])
    
    admin_type = SelectField('Admin Type', choices=[
        ('', 'All Admin Types'),
        ('Admin_user', 'User Admin'),
        ('Admin_Appoint', 'Appointment Admin'),
        ('Admin_super', 'Super Admin')
    ], validators=[Optional()])
    
    is_flagged = SelectField('Flagged Status', choices=[
        ('', 'All Users'),
        ('true', 'Flagged'),
        ('false', 'Not Flagged')
    ], validators=[Optional()])
    
    is_warned = SelectField('Warning Status', choices=[
        ('', 'All Users'),
        ('true', 'Warned'),
        ('false', 'Not Warned')
    ], validators=[Optional()])
    
    submit = SubmitField('Filter')

class AppointmentFilterForm(FlaskForm):
    """
    Form for filtering appointments in the admin dashboard.
    Allows searching by client, professional, service type, status and date range.
    """
    client_id = SelectField('Client', coerce=str, validators=[Optional()])
    
    professional_id = SelectField('Professional', coerce=str, validators=[Optional()])
    
    service_type = SelectField('Service Type', choices=[
        ('', 'All Services'),
        ('Hair Cut', 'Hair Cut'),
        ('Hair Styling', 'Hair Styling'),
        ('Hair Color', 'Hair Color'),
        ('Highlights', 'Highlights'),
        ('Perm', 'Perm'),
        ('Fade', 'Fade'),
    ], validators=[Optional()])
    
    status = SelectField('Status', choices=[
        ('', 'All Statuses'),
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled')
    ], validators=[Optional()])
    
    date_from = DateField('From Date', format='%Y-%m-%d', validators=[Optional()])
    
    date_to = DateField('To Date', format='%Y-%m-%d', validators=[Optional()])
    
    submit = SubmitField('Filter')

class ReportFilterForm(FlaskForm):
    """
    Form for filtering reports/reviews in the admin dashboard.
    Allows searching by author, appointment, rating and date range.
    """
    author_id = SelectField('Author', coerce=str, validators=[Optional()])
    
    appointment_id = SelectField('Appointment', coerce=str, validators=[Optional()])
    
    rating = SelectField('Rating', choices=[
        ('', 'All Ratings'),
        ('1', '1 Star'),
        ('2', '2 Stars'),
        ('3', '3 Stars'),
        ('4', '4 Stars'),
        ('5', '5 Stars')
    ], validators=[Optional()])
    
    date_from = DateField('From Date', format='%Y-%m-%d', validators=[Optional()])
    
    date_to = DateField('To Date', format='%Y-%m-%d', validators=[Optional()])
    
    submit = SubmitField('Filter')