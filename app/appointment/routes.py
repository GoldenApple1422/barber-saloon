from flask import Blueprint, render_template, redirect, url_for, flash, request, abort
from flask_login import login_required, current_user
from app.appointment.forms import AppointmentForm, UpdateAppointmentForm
from app.appointment.appointment import (create_appointment, get_appointment, get_user_appointments,
                              update_appointment, delete_appointment, get_professionals)
from app.user.user import get_user
from models.database import db  # Added the missing import
from datetime import datetime

appointment = Blueprint('appointment', __name__, template_folder='templates')

@appointment.route('/appointments')  # Added the missing route decorator
@login_required
def list_appointments():
    user_type = current_user.user_type
    cursor = db.get_cursor()
    cursor.execute("SELECT id FROM users WHERE username = %s", (current_user.id,))
    user_id = cursor.fetchone()[0]  # Get the numeric ID
    
    appointments = get_user_appointments(user_id, user_type)
    return render_template('appointments.html', appointments=appointments)

@appointment.route('/appointment/new', methods=['GET', 'POST'])
@login_required
def create_new_appointment():
    # check to allow only the clients to create appointments
    if current_user.user_type != 'Client':
        flash('Only clients can book appointments', 'warning')
        return redirect(url_for('appointment.list_appointments'))
    
    form = AppointmentForm()
    
    # to get the list of professionals
    professionals = get_professionals()
    if not professionals:
        flash('No professionals available for booking.', 'warning')
        return redirect(url_for('appointment.list_appointments'))
    
    form.professional_id.choices = [(p['id'], p['username']) for p in professionals]
    
    if form.validate_on_submit():
        # get user ID from username
        cursor = db.get_cursor()
        cursor.execute("SELECT id FROM users WHERE username = %s", (current_user.id,))
        user_id = cursor.fetchone()[0]
        
        appointment_id = create_appointment(
            client_id=user_id,  # use numeric ID instead of username
            professional_id=form.professional_id.data,
            service_type=form.service_type.data,
            datetime_obj=form.appointment_date.data,
            duration=form.duration.data,
            notes=form.notes.data
        )
        
        flash('Appointment booked successfully!', 'success')
        return redirect(url_for('appointment.list_appointments'))
    
    return render_template('create_appointment.html', form=form)

@appointment.route('/appointment/<int:appointment_id>')
@login_required
def view_appointment(appointment_id):
    appointment_data = get_appointment(appointment_id)
    
    if not appointment_data:
        flash('Appointment not found', 'danger')
        return redirect(url_for('appointment.list_appointments'))
    
    # check if user is authorized to view this appointment
    # get user ID from username
    cursor = db.get_cursor()
    cursor.execute("SELECT id FROM users WHERE username = %s", (current_user.id,))
    user_id = cursor.fetchone()[0]
    
    if user_id != appointment_data['client_id'] and user_id != appointment_data['professional_id'] and not current_user.is_admin:
        flash('You are not authorized to view this appointment', 'danger')
        return redirect(url_for('appointment.list_appointments'))
    
    # get client and professional info - use username lookup instead of ID
    cursor = db.get_cursor()
    cursor.execute("SELECT username FROM users WHERE id = %s", (appointment_data['client_id'],))
    client_username = cursor.fetchone()[0]
    client = get_user(client_username)
    
    cursor.execute("SELECT username FROM users WHERE id = %s", (appointment_data['professional_id'],))
    professional_username = cursor.fetchone()[0]
    professional = get_user(professional_username)
    
    show_report_button = False
    
    if user_id == appointment_data['client_id']:  # Only the client can create a report
        # check if report already exists
        cursor = db.get_cursor()
        cursor.execute("SELECT COUNT(*) FROM reports WHERE appointment_id = %s", (appointment_id,))
        report_count = cursor.fetchone()[0]
        show_report_button = (report_count == 0)  # Show button if no report exists
    
    return render_template('view_appointment.html', 
                           appointment=appointment_data,
                           client=client,
                           professional=professional,
                           show_report_button=show_report_button)

@appointment.route('/appointment/<int:appointment_id>/update', methods=['GET', 'POST'])
@login_required
def update_existing_appointment(appointment_id):
    appointment_data = get_appointment(appointment_id)
    
    if not appointment_data:
        flash('Appointment not found', 'danger')
        return redirect(url_for('appointment.list_appointments'))
    
    # Get user ID from username
    cursor = db.get_cursor()
    cursor.execute("SELECT id FROM users WHERE username = %s", (current_user.id,))
    user_id = cursor.fetchone()[0]
    
    # this is to check if user is authorized to update this appointment
    if user_id != appointment_data['client_id'] and user_id != appointment_data['professional_id'] and not current_user.is_admin:
        flash('You are not authorized to update this appointment', 'danger')
        return redirect(url_for('appointment.list_appointments'))
    
    form = UpdateAppointmentForm()
    
    if request.method == 'GET':
        form.service_type.data = appointment_data['service_type']
        form.appointment_date.data = appointment_data['datetime']
        form.duration.data = appointment_data['duration']
        form.status.data = appointment_data['status']
        form.notes.data = appointment_data['notes']
    
    if form.validate_on_submit():
        success = update_appointment(
            appointment_id=appointment_id,
            service_type=form.service_type.data,
            datetime_obj=form.appointment_date.data,
            duration=form.duration.data,
            status=form.status.data,
            notes=form.notes.data
        )
        
        if success:
            flash('Appointment updated successfully!', 'success')
            return redirect(url_for('appointment.view_appointment', appointment_id=appointment_id))
        else:
            flash('Error updating appointment', 'danger')
    
    return render_template('update_appointment.html', form=form, appointment=appointment_data)

@appointment.route('/appointment/<int:appointment_id>/delete', methods=['POST'])
@login_required
def delete_existing_appointment(appointment_id):
    appointment_data = get_appointment(appointment_id)
    
    if not appointment_data:
        flash('Appointment not found', 'danger')
        return redirect(url_for('appointment.list_appointments'))
    
    # Get user ID from username
    cursor = db.get_cursor()
    cursor.execute("SELECT id FROM users WHERE username = %s", (current_user.id,))
    user_id = cursor.fetchone()[0]
    
    # this is to check if user is authorized to delete this appointment
    if user_id != appointment_data['client_id'] and not current_user.is_admin:
        flash('You are not authorized to delete this appointment', 'danger')
        return redirect(url_for('appointment.list_appointments'))
    
    # now this is to check if appointment status allows deletion (can't delete completed appointments)
    if appointment_data['status'].lower() == 'completed':
        flash('Completed appointments cannot be deleted', 'warning')
        return redirect(url_for('appointment.view_appointment', appointment_id=appointment_id))
    
    success = delete_appointment(appointment_id)
    
    if success:
        flash('Appointment deleted successfully!', 'success')
        return redirect(url_for('appointment.list_appointments'))
    else:
        flash('Cannot delete appointment with associated reports or comments', 'danger')
        return redirect(url_for('appointment.view_appointment', appointment_id=appointment_id))

@appointment.route('/appointments/search')
@login_required
def search_appointments():
    query = request.args.get('query', '')
    status = request.args.get('status', '')
    
    # maybe some implementation for search to be added here
    return redirect(url_for('appointment.list_appointments'))