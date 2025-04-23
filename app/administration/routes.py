from flask import render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app.administration import admin
from app.administration.forms import UserManagementForm, AppointmentManagementForm, AdminLogFilterForm
from app.models.database import db
from app.user.user import User
from datetime import datetime

# Admin access decorator
def admin_required(fn):
    @login_required
    def decorated_view(*args, **kwargs):
        if not current_user.is_admin:
            flash('Admin access required.', 'danger')
            return redirect(url_for('main.home'))
        return fn(*args, **kwargs)
    decorated_view.__name__ = fn.__name__
    return decorated_view

# Dashboard route
@admin.route('/dashboard')
@admin_required
def dashboard():
    return render_template('admin/dashboard.html', 
                          title='Admin Dashboard')

# User management routes
@admin.route('/users')
@admin_required
def manage_users():
    # Get all users from the database
    cursor = db.get_cursor()
    cursor.execute("SELECT * FROM users ORDER BY id")
    users_data = cursor.fetchall()
    
    users = []
    for user_data in users_data:
        user = {
            'id': user_data[0],
            'username': user_data[1],
            'email': user_data[2],
            'user_type': user_data[4],
            'is_admin': user_data[5],
            'admin_type': user_data[6],
            'profile_pic': user_data[7],
            'is_flagged': user_data[8],
            'is_warned': user_data[9]
        }
        users.append(user)
    
    return render_template('admin/user_management.html', 
                          title='User Management',
                          users=users)

@admin.route('/users/<int:user_id>/edit', methods=['GET', 'POST'])
@admin_required
def edit_user(user_id):
    # Get user from database
    cursor = db.get_cursor()
    cursor.execute("SELECT * FROM users WHERE id = %s", (user_id,))
    user_data = cursor.fetchone()
    
    if not user_data:
        flash('User not found.', 'danger')
        return redirect(url_for('admin.manage_users'))
    
    form = UserManagementForm()
    
    if request.method == 'GET':
        # Populate form with user data
        form.username.data = user_data[1]
        form.email.data = user_data[2]
        form.user_type.data = user_data[4]
        form.is_admin.data = user_data[5]
        form.admin_type.data = user_data[6]
        form.is_flagged.data = user_data[8]
        form.is_warned.data = user_data[9]
    
    if form.validate_on_submit():
        # Update user in database
        cursor.execute("""
            UPDATE users 
            SET username = %s, email = %s, user_type = %s, 
                is_admin = %s, admin_type = %s, is_flagged = %s, is_warned = %s,
                updated_at = %s
            WHERE id = %s
        """, (
            form.username.data,
            form.email.data,
            form.user_type.data,
            form.is_admin.data,
            form.admin_type.data,
            form.is_flagged.data,
            form.is_warned.data,
            datetime.now(),
            user_id
        ))
        
        # Log the admin action
        log_admin_action('edit_user', 'user', user_id)
        
        flash('User updated successfully!', 'success')
        return redirect(url_for('admin.manage_users'))
    
    return render_template('admin/edit_user.html', 
                          title='Edit User',
                          form=form,
                          user_id=user_id)

@admin.route('/users/<int:user_id>/flag', methods=['POST'])
@admin_required
def flag_user(user_id):
    # Flag a user account
    cursor = db.get_cursor()
    cursor.execute("UPDATE users SET is_flagged = TRUE, updated_at = %s WHERE id = %s", 
                  (datetime.now(), user_id))
    
    # Log the admin action
    log_admin_action('flag_user', 'user', user_id)
    
    flash('User has been flagged.', 'success')
    return redirect(url_for('admin.manage_users'))

@admin.route('/users/<int:user_id>/warn', methods=['POST'])
@admin_required
def warn_user(user_id):
    # Warn a user account
    cursor = db.get_cursor()
    cursor.execute("UPDATE users SET is_warned = TRUE, updated_at = %s WHERE id = %s", 
                  (datetime.now(), user_id))
    
    # Log the admin action
    log_admin_action('warn_user', 'user', user_id)
    
    flash('User has been warned.', 'success')
    return redirect(url_for('admin.manage_users'))

@admin.route('/users/<int:user_id>/delete', methods=['POST'])
@admin_required
def delete_user(user_id):
    # Check if superuser
    if current_user.admin_type != 'Admin_super':
        flash('Only superusers can delete user accounts.', 'danger')
        return redirect(url_for('admin.manage_users'))
    
    # Delete a user account
    cursor = db.get_cursor()
    cursor.execute("DELETE FROM users WHERE id = %s", (user_id,))
    
    # Log the admin action
    log_admin_action('delete_user', 'user', user_id)
    
    flash('User has been deleted.', 'success')
    return redirect(url_for('admin.manage_users'))

# Appointment management routes
@admin.route('/appointments')
@admin_required
def manage_appointments():
    # Get all appointments from the database
    cursor = db.get_cursor()
    cursor.execute("""
        SELECT a.*, c.username as client_name, p.username as professional_name 
        FROM appointments a 
        JOIN users c ON a.client_id = c.id 
        JOIN users p ON a.professional_id = p.id 
        ORDER BY a.datetime
    """)
    appointments = cursor.fetchall()
    
    return render_template('admin/appointment_management.html', 
                          title='Appointment Management',
                          appointments=appointments)

@admin.route('/appointments/<int:appointment_id>/edit', methods=['GET', 'POST'])
@admin_required
def edit_appointment(appointment_id):
    # Get appointment from database
    cursor = db.get_cursor()
    cursor.execute("SELECT * FROM appointments WHERE id = %s", (appointment_id,))
    appointment_data = cursor.fetchone()
    
    if not appointment_data:
        flash('Appointment not found.', 'danger')
        return redirect(url_for('admin.manage_appointments'))
    
    # Get all clients and professionals for the dropdown
    cursor.execute("SELECT id, username FROM users WHERE user_type = 'Client'")
    clients = cursor.fetchall()
    
    cursor.execute("SELECT id, username FROM users WHERE user_type = 'Professional'")
    professionals = cursor.fetchall()
    
    form = AppointmentManagementForm()
    
    # Populate form select fields
    form.client_id.choices = [(c[0], c[1]) for c in clients]
    form.professional_id.choices = [(p[0], p[1]) for p in professionals]
    
    if request.method == 'GET':
        # Populate form with appointment data
        form.client_id.data = appointment_data[1]
        form.professional_id.data = appointment_data[2]
        form.service_type.data = appointment_data[3]
        form.datetime.data = appointment_data[4]
        form.duration.data = appointment_data[5]
        form.status.data = appointment_data[6]
        form.notes.data = appointment_data[7]
    
    if form.validate_on_submit():
        # Update appointment in database
        cursor.execute("""
            UPDATE appointments 
            SET client_id = %s, professional_id = %s, service_type = %s, 
                datetime = %s, duration = %s, status = %s, notes = %s,
                updated_at = %s
            WHERE id = %s
        """, (
            form.client_id.data,
            form.professional_id.data,
            form.service_type.data,
            form.datetime.data,
            form.duration.data,
            form.status.data,
            form.notes.data,
            datetime.now(),
            appointment_id
        ))
        
        # Log the admin action
        log_admin_action('edit_appointment', 'appointment', appointment_id)
        
        flash('Appointment updated successfully!', 'success')
        return redirect(url_for('admin.manage_appointments'))
    
    return render_template('admin/edit_appointment.html', 
                          title='Edit Appointment',
                          form=form,
                          appointment_id=appointment_id)

@admin.route('/appointments/<int:appointment_id>/delete', methods=['POST'])
@admin_required
def delete_appointment(appointment_id):
    # Delete an appointment
    cursor = db.get_cursor()
    cursor.execute("DELETE FROM appointments WHERE id = %s", (appointment_id,))
    
    # Log the admin action
    log_admin_action('delete_appointment', 'appointment', appointment_id)
    
    flash('Appointment has been deleted.', 'success')
    return redirect(url_for('admin.manage_appointments'))

# Report management routes
@admin.route('/reports')
@admin_required
def manage_reports():
    # Get all reports from the database
    cursor = db.get_cursor()
    cursor.execute("""
        SELECT r.*, a.service_type, u.username as author_name
        FROM reports r
        JOIN appointments a ON r.appointment_id = a.id
        JOIN users u ON r.author_id = u.id
        ORDER BY r.created_at DESC
    """)
    reports = cursor.fetchall()
    
    return render_template('admin/report_management.html', 
                          title='Report Management',
                          reports=reports)

@admin.route('/reports/<int:report_id>/delete', methods=['POST'])
@admin_required
def delete_report(report_id):
    # Delete a report
    cursor = db.get_cursor()
    cursor.execute("DELETE FROM reports WHERE id = %s", (report_id,))
    
    # Log the admin action
    log_admin_action('delete_report', 'report', report_id)
    
    flash('Report has been deleted.', 'success')
    return redirect(url_for('admin.manage_reports'))

# Admin logs routes
@admin.route('/logs')
@admin_required
def view_logs():
    # Only superadmins can view logs
    if current_user.admin_type != 'Admin_super':
        flash('Only superusers can view admin logs.', 'danger')
        return redirect(url_for('admin.dashboard'))
    
    form = AdminLogFilterForm(request.args)
    
    # Build the query based on the filters
    query = """
        SELECT l.*, u.username as admin_username
        FROM admin_logs l
        JOIN users u ON l.admin_id = u.id
    """
    params = []
    
    # Apply filters if they provided 
    where_clauses = []
    if form.admin_id.data:
        where_clauses.append("l.admin_id = %s")
        params.append(form.admin_id.data)
    
    if form.action.data:
        where_clauses.append("l.action = %s")
        params.append(form.action.data)
    
    if form.target_type.data:
        where_clauses.append("l.target_type = %s")
        params.append(form.target_type.data)
    
    if where_clauses:
        query += " WHERE " + " AND ".join(where_clauses)
    
    query += " ORDER BY l.created_at DESC"
    
    # Get admin logs from the database
    cursor = db.get_cursor()
    cursor.execute(query, params)
    logs = cursor.fetchall()
    
    return render_template('admin/admin_logs.html', 
                          title='Admin Logs',
                          logs=logs,
                          form=form)

# Helper function to log admin actions
def log_admin_action(action, target_type, target_id, details=None):
    cursor = db.get_cursor()
    cursor.execute("""
        INSERT INTO admin_logs (admin_id, action, target_type, target_id, details, created_at)
        VALUES (%s, %s, %s, %s, %s, %s)
    """, (
        current_user.id,
        action,
        target_type,
        target_id,
        details,
        datetime.now()
    ))