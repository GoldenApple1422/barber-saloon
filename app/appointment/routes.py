from flask import Blueprint, render_template, redirect, url_for, flash, request, abort
from flask_login import login_required, current_user
from app.appointment.forms import AppointmentForm, UpdateAppointmentForm
from winter2025webdev3project.app.appointment.appointment import (create_appointment, get_appointment, get_user_appointments,
                              update_appointment, delete_appointment, get_professionals)
from models.user import get_user
from datetime import datetime

appointment = Blueprint('appointment', __name__, template_folder='templates')

@appointment.route('/appointments')
@login_required
def list_appointments():
    user_type = current_user.user_type
    appointments = get_user_appointments(current_user.id, user_type)
    return render_template('appointments.html', appointments=appointments)

@appointment.route('/appointment/new', methods=['GET', 'POST'])
@login_required
def create_new_appointment(): # SHOULD REDIRECT TO LIST OF APPOINTMENTS!!!!!!!

    # check to allow only the clients to create appointments
    if current_user.user_type != 'Client':
        flash('Only clients can book appointments', 'warning')
        return redirect(url_for('appointment.list_appointments'))
    
    form = AppointmentForm()
    
    # to get the list of professionals
    professionals = get_professionals()
    form.professional_id.choices = [(p['id'], p['username']) for p in professionals]
    
    if form.validate_on_submit():
        appointment_id = create_appointment(
            client_id=current_user.id,
            professional_id=form.professional_id.data,
            service_type=form.service_type.data,
            datetime_obj=form.appointment_date.data,
            duration=form.duration.data,
            notes=form.notes.data
        )
        
        flash('Appointment booked successfully!', 'success')
        return redirect(url_for('appointment.view_appointment', appointment_id=appointment_id))
    
    return render_template('create_appointment.html', form=form)

@appointment.route('/appointment/<int:appointment_id>')
@login_required
def view_appointment(appointment_id):
    appointment_data = get_appointment(appointment_id)
    
    if not appointment_data:
        flash('Appointment not found', 'danger')
        return redirect(url_for('appointment.list_appointments'))
    
    # Check if user is authorized to view this appointment
    if current_user.id != appointment_data['client_id'] and current_user.id != appointment_data['professional_id'] and not current_user.is_admin:
        flash('You are not authorized to view this appointment', 'danger')
        return redirect(url_for('appointment.list_appointments'))
    
    # Get client and professional info
    client = get_user(appointment_data['client_id'])
    professional = get_user(appointment_data['professional_id'])
    
    return render_template('view_appointment.html', 
                           appointment=appointment_data,
                           client=client,
                           professional=professional)

@appointment.route('/appointment/<int:appointment_id>/update', methods=['GET', 'POST'])
@login_required
def update_existing_appointment(appointment_id):
    appointment_data = get_appointment(appointment_id)
    
    if not appointment_data:
        flash('Appointment not found', 'danger')
        return redirect(url_for('appointment.list_appointments'))
    
    # this is to check if user is authorized to update this appointment
    if current_user.id != appointment_data['client_id'] and current_user.id != appointment_data['professional_id'] and not current_user.is_admin:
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
    
    # this is to check if user is authorized to delete this appointment
    if current_user.id != appointment_data['client_id'] and not current_user.is_admin:
        flash('You are not authorized to delete this appointment', 'danger')
        return redirect(url_for('appointment.list_appointments'))
    
    # now this is to check if appointment status allows deletion (can't delete completed appointments)
    if appointment_data['status'] == 'completed':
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