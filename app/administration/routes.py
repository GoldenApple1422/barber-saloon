from flask import render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app.administration import admin
from app.administration.forms import UserManagementForm, AppointmentManagementForm, AdminLogFilterForm, UserFilterForm, AppointmentFilterForm, ReportFilterForm
from models.database import db
from app.user.user import User
from datetime import datetime
from functools import wraps

# Admin access decorators
def admin_required(fn):
    @wraps(fn)
    @login_required
    def decorated_view(*args, **kwargs):
        if not current_user.is_admin:
            flash('Admin access required.', 'danger')
            return redirect(url_for('main.home'))
        return fn(*args, **kwargs)
    return decorated_view

def admin_user_required(fn):
    @wraps(fn)
    @login_required
    def decorated_view(*args, **kwargs):
        if not current_user.is_admin or (current_user.admin_type != 'Admin_user' and current_user.admin_type != 'Admin_super'):
            flash('User management admin access required.', 'danger')
            return redirect(url_for('admin.dashboard'))
        return fn(*args, **kwargs)
    return decorated_view

def admin_appoint_required(fn):
    @wraps(fn)
    @login_required
    def decorated_view(*args, **kwargs):
        if not current_user.is_admin or (current_user.admin_type != 'Admin_Appoint' and current_user.admin_type != 'Admin_super'):
            flash('Appointment management admin access required.', 'danger')
            return redirect(url_for('admin.dashboard'))
        return fn(*args, **kwargs)
    return decorated_view

def admin_super_required(fn):
    @wraps(fn)
    @login_required
    def decorated_view(*args, **kwargs):
        if not current_user.is_admin or current_user.admin_type != 'Admin_super':
            flash('Superuser access required.', 'danger')
            return redirect(url_for('admin.dashboard'))
        return fn(*args, **kwargs)
    return decorated_view

# Dashboard route
@admin.route('/dashboard')
@admin_required
def dashboard():
    # Get stats for the dashboard based on admin type
    cursor = db.get_cursor()
    
    # User stats - only for Admin_user and Admin_super
    user_count = 0
    client_count = 0
    professional_count = 0
    admin_count = 0
    
    if current_user.admin_type in ['Admin_user', 'Admin_super']:
        cursor.execute("SELECT COUNT(*) FROM users")
        user_count = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM users WHERE user_type = 'Client'")
        client_count = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM users WHERE user_type = 'Professional'")
        professional_count = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM users WHERE is_admin = TRUE")
        admin_count = cursor.fetchone()[0]
    
    # Appointment stats - only for Admin_Appoint and Admin_super
    appointment_count = 0
    pending_count = 0
    completed_count = 0
    
    if current_user.admin_type in ['Admin_Appoint', 'Admin_super']:
        cursor.execute("SELECT COUNT(*) FROM appointments")
        appointment_count = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM appointments WHERE status = 'pending'")
        pending_count = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM appointments WHERE status = 'completed'")
        completed_count = cursor.fetchone()[0]
    
    # Report stats - only for Admin_Appoint and Admin_super
    report_count = 0
    if current_user.admin_type in ['Admin_Appoint', 'Admin_super']:
        cursor.execute("SELECT COUNT(*) FROM reports")
        report_count = cursor.fetchone()[0]
    
    # Recent activities for Admin_super
    recent_logs = []
    if current_user.admin_type == 'Admin_super':
        cursor.execute("""
            SELECT al.id, u.username, al.action, al.target_type, al.target_id, al.details, al.created_at 
            FROM admin_logs al 
            JOIN users u ON al.admin_id = u.id 
            ORDER BY al.created_at DESC 
            LIMIT 5
        """)
        recent_logs = cursor.fetchall()
    
    return render_template('admin/dashboard.html', 
                          title='Admin Dashboard',
                          admin_type=current_user.admin_type,
                          user_count=user_count,
                          client_count=client_count,
                          professional_count=professional_count,
                          admin_count=admin_count,
                          appointment_count=appointment_count,
                          pending_count=pending_count,
                          completed_count=completed_count,
                          report_count=report_count,
                          recent_logs=recent_logs)

# User management routes
@admin.route('/users')
@admin_user_required
def manage_users():
    # Create and initialize the filter form
    form = UserFilterForm()
    
    # Get all users from the database
    cursor = db.get_cursor()
    
    # Base query
    query = "SELECT * FROM users"
    query_params = []
    
    # Apply filters
    where_clauses = []
    
    # Admin_user can only manage regular members
    if current_user.admin_type == 'Admin_user':
        where_clauses.append("is_admin = FALSE")
    
    # Add filters from form
    if request.args.get('username'):
        where_clauses.append("username ILIKE %s")
        query_params.append(f"%{request.args.get('username')}%")
    
    if request.args.get('email'):
        where_clauses.append("email ILIKE %s")
        query_params.append(f"%{request.args.get('email')}%")
    
    if request.args.get('user_type') and request.args.get('user_type') != '':
        where_clauses.append("user_type = %s")
        query_params.append(request.args.get('user_type'))
    
    if request.args.get('is_admin') and request.args.get('is_admin') != '':
        where_clauses.append("is_admin = %s")
        query_params.append(request.args.get('is_admin') == 'true')
    
    if request.args.get('admin_type') and request.args.get('admin_type') != '':
        where_clauses.append("admin_type = %s")
        query_params.append(request.args.get('admin_type'))
    
    if request.args.get('is_flagged') and request.args.get('is_flagged') != '':
        where_clauses.append("is_flagged = %s")
        query_params.append(request.args.get('is_flagged') == 'true')
    
    if request.args.get('is_warned') and request.args.get('is_warned') != '':
        where_clauses.append("is_warned = %s")
        query_params.append(request.args.get('is_warned') == 'true')
    
    # Build the final query
    if where_clauses:
        query += " WHERE " + " AND ".join(where_clauses)
    
    query += " ORDER BY id"
    
    # Execute the query
    cursor.execute(query, query_params)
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
                          users=users,
                          admin_type=current_user.admin_type,
                          form=form)

@admin.route('/users/<int:user_id>/edit', methods=['GET', 'POST'])
@admin_user_required
def edit_user(user_id):
    # Get user from database
    cursor = db.get_cursor()
    cursor.execute("SELECT * FROM users WHERE id = %s", (user_id,))
    user_data = cursor.fetchone()
    
    if not user_data:
        flash('User not found.', 'danger')
        return redirect(url_for('admin.manage_users'))
    
    # Admin_user can only edit non-admin users
    if current_user.admin_type == 'Admin_user' and user_data[5]:  # is_admin
        flash('You do not have permission to edit admin users.', 'danger')
        return redirect(url_for('admin.manage_users'))
    
    form = UserManagementForm()
    
    # Admin_super can change admin status, Admin_user cannot
    if current_user.admin_type != 'Admin_super':
        del form.is_admin
        del form.admin_type
    
    if request.method == 'GET':
        # Populate form with user data
        form.username.data = user_data[1]
        form.email.data = user_data[2]
        form.user_type.data = user_data[4]
        if current_user.admin_type == 'Admin_super':
            form.is_admin.data = user_data[5]
            form.admin_type.data = user_data[6]
        form.is_flagged.data = user_data[8]
        form.is_warned.data = user_data[9]
    
    if form.validate_on_submit():
        # Prepare update data
        update_data = {
            'username': form.username.data,
            'email': form.email.data,
            'user_type': form.user_type.data,
            'is_flagged': form.is_flagged.data,
            'is_warned': form.is_warned.data,
            'updated_at': datetime.now()
        }
        
        # Add admin fields if superuser
        if current_user.admin_type == 'Admin_super':
            update_data['is_admin'] = form.is_admin.data
            update_data['admin_type'] = form.admin_type.data if form.is_admin.data else None
        
        # Build SQL query
        fields = []
        values = []
        for key, value in update_data.items():
            fields.append(f"{key} = %s")
            values.append(value)
            
        # Add user_id at the end for the WHERE clause
        values.append(user_id)
        
        sql = f"UPDATE users SET {', '.join(fields)} WHERE id = %s"
        cursor.execute(sql, values)
        
        # Log the admin action
        log_admin_action('edit_user', 'user', user_id)
        
        flash('User updated successfully!', 'success')
        return redirect(url_for('admin.manage_users'))
    
    return render_template('admin/edit_user.html', 
                          title='Edit User',
                          form=form,
                          user_id=user_id,
                          admin_type=current_user.admin_type)

@admin.route('/users/<int:user_id>/flag', methods=['POST'])
@admin_user_required
def flag_user(user_id):
    # Check if user can be flagged
    cursor = db.get_cursor()
    cursor.execute("SELECT is_admin FROM users WHERE id = %s", (user_id,))
    user_data = cursor.fetchone()
    
    if not user_data:
        flash('User not found.', 'danger')
        return redirect(url_for('admin.manage_users'))
    
    # Admin_user cannot flag admin users
    if current_user.admin_type == 'Admin_user' and user_data[0]:
        flash('You do not have permission to flag admin users.', 'danger')
        return redirect(url_for('admin.manage_users'))
    
    # Flag a user account
    cursor.execute("UPDATE users SET is_flagged = TRUE, updated_at = %s WHERE id = %s", 
                  (datetime.now(), user_id))
    
    # Log the admin action
    log_admin_action('flag_user', 'user', user_id)
    
    flash('User has been flagged.', 'success')
    return redirect(url_for('admin.manage_users'))

@admin.route('/users/<int:user_id>/warn', methods=['POST'])
@admin_user_required
def warn_user(user_id):
    # Check if user can be warned
    cursor = db.get_cursor()
    cursor.execute("SELECT is_admin FROM users WHERE id = %s", (user_id,))
    user_data = cursor.fetchone()
    
    if not user_data:
        flash('User not found.', 'danger')
        return redirect(url_for('admin.manage_users'))
    
    # Admin_user cannot warn admin users
    if current_user.admin_type == 'Admin_user' and user_data[0]:
        flash('You do not have permission to warn admin users.', 'danger')
        return redirect(url_for('admin.manage_users'))
    
    # Warn a user account
    cursor.execute("UPDATE users SET is_warned = TRUE, updated_at = %s WHERE id = %s", 
                  (datetime.now(), user_id))
    
    # Log the admin action
    log_admin_action('warn_user', 'user', user_id)
    
    flash('User has been warned.', 'success')
    return redirect(url_for('admin.manage_users'))

@admin.route('/users/<int:user_id>/delete', methods=['POST'])
@admin_super_required
def delete_user(user_id):
    # Check if the user has any appointments before deleting
    cursor = db.get_cursor()
    
    # Check for appointments where the user is a professional
    cursor.execute("SELECT COUNT(*) FROM appointments WHERE professional_id = %s", (user_id,))
    professional_appointments = cursor.fetchone()[0]
    
    # Check for appointments where the user is a client
    cursor.execute("SELECT COUNT(*) FROM appointments WHERE client_id = %s", (user_id,))
    client_appointments = cursor.fetchone()[0]
    
    if professional_appointments > 0 or client_appointments > 0:
        if professional_appointments > 0:
            flash(f'Cannot delete user: They have {professional_appointments} appointments as a professional. Please delete or reassign these appointments first.', 'danger')
        if client_appointments > 0:
            flash(f'Cannot delete user: They have {client_appointments} appointments as a client. Please delete or reassign these appointments first.', 'danger')
        return redirect(url_for('admin.manage_users'))
    
    try:
        # Delete the user account if there are no appointments
        cursor.execute("DELETE FROM users WHERE id = %s", (user_id,))
        
        # Log the admin action
        log_admin_action('delete_user', 'user', user_id)
        
        flash('User has been deleted.', 'success')
    except Exception as e:
        flash(f'Error deleting user: {str(e)}', 'danger')
        db.get_connection().rollback()
    
    return redirect(url_for('admin.manage_users'))

# Appointment management routes
@admin.route('/appointments')
@admin_appoint_required
def manage_appointments():
    # Create and initialize the filter form
    form = AppointmentFilterForm()
    
    # Get all appointments from the database
    cursor = db.get_cursor()
    
    # Get all clients and professionals for the dropdown filters
    cursor.execute("SELECT id, username FROM users WHERE user_type = 'Client'")
    clients = cursor.fetchall()
    form.client_id.choices = [('', 'All Clients')] + [(str(c[0]), c[1]) for c in clients]
    
    cursor.execute("SELECT id, username FROM users WHERE user_type = 'Professional'")
    professionals = cursor.fetchall()
    form.professional_id.choices = [('', 'All Professionals')] + [(str(p[0]), p[1]) for p in professionals]
    
    # Base query
    query = """
        SELECT a.*, c.username as client_name, p.username as professional_name 
        FROM appointments a 
        JOIN users c ON a.client_id = c.id 
        JOIN users p ON a.professional_id = p.id 
    """
    query_params = []
    
    # Apply filters
    where_clauses = []
    
    if request.args.get('client_id') and request.args.get('client_id') != '':
        where_clauses.append("a.client_id = %s")
        query_params.append(request.args.get('client_id'))
    
    if request.args.get('professional_id') and request.args.get('professional_id') != '':
        where_clauses.append("a.professional_id = %s")
        query_params.append(request.args.get('professional_id'))
    
    if request.args.get('service_type') and request.args.get('service_type') != '':
        where_clauses.append("a.service_type = %s")
        query_params.append(request.args.get('service_type'))
    
    if request.args.get('status') and request.args.get('status') != '':
        where_clauses.append("a.status = %s")
        query_params.append(request.args.get('status'))
    
    if request.args.get('date_from'):
        where_clauses.append("a.datetime::date >= %s")
        query_params.append(request.args.get('date_from'))
    
    if request.args.get('date_to'):
        where_clauses.append("a.datetime::date <= %s")
        query_params.append(request.args.get('date_to'))
    
    # Build the final query
    if where_clauses:
        query += " WHERE " + " AND ".join(where_clauses)
    
    query += " ORDER BY a.datetime"
    
    # Execute the query
    cursor.execute(query, query_params)
    appointments = cursor.fetchall()
    
    return render_template('admin/appointment_management.html', 
                          title='Appointment Management',
                          appointments=appointments,
                          admin_type=current_user.admin_type,
                          form=form)

@admin.route('/appointments/<int:appointment_id>/edit', methods=['GET', 'POST'])
@admin_appoint_required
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
                          appointment_id=appointment_id,
                          admin_type=current_user.admin_type)

@admin.route('/appointments/<int:appointment_id>/delete', methods=['POST'])
@admin_appoint_required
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
@admin_appoint_required
def manage_reports():
    # Create and initialize the filter form
    form = ReportFilterForm()
    
    # Get all reports from the database
    cursor = db.get_cursor()
    
    # Get all users for the author dropdown filter
    cursor.execute("SELECT id, username FROM users")
    users = cursor.fetchall()
    form.author_id.choices = [('', 'All Authors')] + [(str(u[0]), u[1]) for u in users]
    
    # Get all appointments for the appointment dropdown filter
    cursor.execute("SELECT id, service_type FROM appointments")
    appointments = cursor.fetchall()
    form.appointment_id.choices = [('', 'All Appointments')] + [(str(a[0]), f"#{a[0]} - {a[1]}") for a in appointments]
    
    # Base query
    query = """
        SELECT r.*, a.service_type, u.username as author_name 
        FROM reports r 
        JOIN appointments a ON r.appointment_id = a.id 
        JOIN users u ON r.author_id = u.id 
    """
    query_params = []
    
    # Apply filters
    where_clauses = []
    
    if request.args.get('author_id') and request.args.get('author_id') != '':
        where_clauses.append("r.author_id = %s")
        query_params.append(request.args.get('author_id'))
    
    if request.args.get('appointment_id') and request.args.get('appointment_id') != '':
        where_clauses.append("r.appointment_id = %s")
        query_params.append(request.args.get('appointment_id'))
    
    if request.args.get('rating') and request.args.get('rating') != '':
        where_clauses.append("r.rating = %s")
        query_params.append(request.args.get('rating'))
    
    if request.args.get('date_from'):
        where_clauses.append("r.created_at::date >= %s")
        query_params.append(request.args.get('date_from'))
    
    if request.args.get('date_to'):
        where_clauses.append("r.created_at::date <= %s")
        query_params.append(request.args.get('date_to'))
    
    # Build the final query
    if where_clauses:
        query += " WHERE " + " AND ".join(where_clauses)
    
    query += " ORDER BY r.created_at DESC"
    
    # Execute the query
    cursor.execute(query, query_params)
    reports = cursor.fetchall()
    
    return render_template('admin/report_management.html', 
                          title='Report Management',
                          reports=reports,
                          admin_type=current_user.admin_type,
                          form=form)

@admin.route('/reports/<int:report_id>/delete', methods=['POST'])
@admin_appoint_required
def delete_report(report_id):
    # Delete a report
    cursor = db.get_cursor()
    cursor.execute("DELETE FROM reports WHERE id = %s", (report_id,))
    
    # Log the admin action
    log_admin_action('delete_report', 'report', report_id)
    
    flash('Report has been deleted.', 'success')
    return redirect(url_for('admin.manage_reports'))

# Admin logs
@admin.route('/logs')
@admin_super_required
def view_logs():
    # Only superadmins can view logs
    cursor = db.get_cursor()
    
    # Filter options
    form = AdminLogFilterForm()
    
    # Base query
    query = """
        SELECT al.id, u.username, al.action, al.target_type, al.target_id, al.details, al.created_at 
        FROM admin_logs al 
        JOIN users u ON al.admin_id = u.id 
    """
    query_params = []
    
    # Apply filters
    where_clauses = []
    
    if request.args.get('admin_id'):
        where_clauses.append("al.admin_id = %s")
        query_params.append(request.args.get('admin_id'))
    
    if request.args.get('action'):
        where_clauses.append("al.action = %s")
        query_params.append(request.args.get('action'))
    
    if request.args.get('target_type'):
        where_clauses.append("al.target_type = %s")
        query_params.append(request.args.get('target_type'))
    
    if request.args.get('date_from'):
        where_clauses.append("al.created_at >= %s")
        query_params.append(request.args.get('date_from'))
    
    if request.args.get('date_to'):
        where_clauses.append("al.created_at <= %s")
        query_params.append(request.args.get('date_to'))
    
    if where_clauses:
        query += " WHERE " + " AND ".join(where_clauses)
    
    query += " ORDER BY al.created_at DESC"
    
    cursor.execute(query, query_params)
    logs = cursor.fetchall()
    
    # Populate admin dropdown
    cursor.execute("SELECT id, username FROM users WHERE is_admin = TRUE")
    admins = cursor.fetchall()
    form.admin_id.choices = [('', 'All Admins')] + [(a[0], a[1]) for a in admins]
    
    return render_template('admin/admin_logs.html', 
                          title='Admin Logs',
                          logs=logs,
                          form=form,
                          admin_type=current_user.admin_type)

def log_admin_action(action, target_type, target_id, details=None):
    """Log an admin action in the database"""
    cursor = db.get_cursor()
    connection = db.get_connection()
    
    # Get the admin_id directly from current_user
    # Use ID from User instance properly
    if hasattr(current_user, 'id') and isinstance(current_user.id, int):
        admin_id = current_user.id
    else:
        # Fallback: Look up the user ID from database
        lookup_cursor = db.get_cursor()
        lookup_cursor.execute("SELECT id FROM users WHERE username = %s", (current_user.username,))
        admin_id = lookup_cursor.fetchone()[0]
    
    try:
        cursor.execute("""
            INSERT INTO admin_logs (admin_id, action, target_type, target_id, details, created_at)
            VALUES (%s, %s, %s, %s, %s, %s)
        """, (
            admin_id,
            action,
            target_type,
            target_id,
            details,
            datetime.now()
        ))
        connection.commit()
    except Exception as e:
        # Log error but don't crash the application
        print(f"Error logging admin action: {e}")
        connection.rollback()