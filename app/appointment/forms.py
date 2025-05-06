from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, IntegerField, SubmitField, SelectField, DateTimeField
from wtforms.validators import DataRequired, Length, Optional, NumberRange
from datetime import datetime, timedelta

from wtforms.validators import ValidationError

def validate_future_date(form, field):
    if field.data <= datetime.now():
        raise ValidationError('Appointment date must be in the future')

class AppointmentForm(FlaskForm):
    professional_id = SelectField('Professional', validators=[
        DataRequired()
    ], coerce=int)
    
    service_type = StringField('Service Type', validators=[
        DataRequired(),
        Length(max=100, message="Service type cannot exceed 100 characters!!")
    ])
    
    appointment_date = DateTimeField('Appointment Date and Time', 
                                format='%Y-%m-%d %H:%M',
                                validators=[DataRequired(), validate_future_date])
    
    duration = IntegerField('Duration (minutes)', validators=[
        DataRequired(),
        NumberRange(min=15, max=240, message="Duration should be between 15 and 240 minutes!!")
    ])
    
    notes = TextAreaField('Notes', validators=[
        Optional(),
        Length(max=500, message="Notes cannot exceed 500 characters!!")
    ])
    
    submit = SubmitField('Book Appointment')

class UpdateAppointmentForm(FlaskForm):
    service_type = StringField('Service Type', validators=[
        DataRequired(),
        Length(max=100, message="Service type cannot exceed 100 characters!!")
    ])
    
    appointment_date = DateTimeField('Appointment Date and Time', 
                                format='%Y-%m-%d %H:%M',
                                validators=[DataRequired(), validate_future_date])
    
    duration = IntegerField('Duration (minutes)', validators=[
        DataRequired(),
        NumberRange(min=15, max=240, message="Duration must be between 15 and 240 minutes!!")
    ])
    
    status = SelectField('Status', choices=[
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled')
    ], validators=[DataRequired()])
    
    notes = TextAreaField('Notes', validators=[
        Optional(),
        Length(max=500, message="Notes cannot exceed 500 characters!!")
    ])
    
    submit = SubmitField('Update Appointment')