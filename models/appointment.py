from models.database import db
from datetime import datetime

def create_appointment(client_id, professional_id, service_type, datetime_obj, duration, notes=None):
    cursor = db.get_cursor()
    
    sql = """
    INSERT INTO appointments (client_id, professional_id, service_type, datetime, duration, status, notes)
    VALUES (%s, %s, %s, %s, %s, %s, %s)
    RETURNING id
    """
    cursor.execute(sql, (client_id, professional_id, service_type, datetime_obj, duration, "pending", notes))
    
    appointment_id = cursor.fetchone()[0]
    return appointment_id

def get_appointment(appointment_id):
    cursor = db.get_cursor()
    sql = """
    SELECT id, client_id, professional_id, service_type, datetime, duration, status, notes, 
           created_at, updated_at
    FROM appointments 
    WHERE id = %s
    """
    cursor.execute(sql, (appointment_id,))
    
    appointment_data = cursor.fetchone()
    if not appointment_data:
        return None
    
    return {
        'id': appointment_data[0],
        'client_id': appointment_data[1],
        'professional_id': appointment_data[2],
        'service_type': appointment_data[3],
        'datetime': appointment_data[4],
        'duration': appointment_data[5],
        'status': appointment_data[6],
        'notes': appointment_data[7],
        'created_at': appointment_data[8],
        'updated_at': appointment_data[9]
    }

def get_user_appointments(user_id, user_type=None):
    cursor = db.get_cursor()
    
    if user_type == 'client':
        sql = """
        SELECT a.id, a.client_id, a.professional_id, a.service_type, a.datetime, a.duration, 
               a.status, a.notes, a.created_at, a.updated_at, u.username as professional_name
        FROM appointments a
        JOIN users u ON a.professional_id = u.id
        WHERE a.client_id = %s
        ORDER BY a.datetime DESC
        """
        cursor.execute(sql, (user_id,))
    elif user_type == 'professional':
        sql = """
        SELECT a.id, a.client_id, a.professional_id, a.service_type, a.datetime, a.duration, 
               a.status, a.notes, a.created_at, a.updated_at, u.username as client_name
        FROM appointments a
        JOIN users u ON a.client_id = u.id
        WHERE a.professional_id = %s
        ORDER BY a.datetime DESC
        """
        cursor.execute(sql, (user_id,))
    else:
        sql = """
        SELECT a.id, a.client_id, a.professional_id, a.service_type, a.datetime, a.duration, 
               a.status, a.notes, a.created_at, a.updated_at
        FROM appointments a
        WHERE a.client_id = %s OR a.professional_id = %s
        ORDER BY a.datetime DESC
        """
        cursor.execute(sql, (user_id, user_id))
    
    appointments = []
    for row in cursor.fetchall():
        appointment = {
            'id': row[0],
            'client_id': row[1],
            'professional_id': row[2],
            'service_type': row[3],
            'datetime': row[4],
            'duration': row[5],
            'status': row[6],
            'notes': row[7],
            'created_at': row[8],
            'updated_at': row[9]
        }
        
        # Add the other party's name if it was included in the query
        if len(row) > 10:
            if user_type == 'client':
                appointment['professional_name'] = row[10]
            else:
                appointment['client_name'] = row[10]
                
        appointments.append(appointment)
    
    return appointments

def update_appointment(appointment_id, service_type=None, datetime_obj=None, duration=None, status=None, notes=None):
    cursor = db.get_cursor()
    
    # Build the update query dynamically based on which fields are provided
    update_parts = []
    params = []
    
    if service_type is not None:
        update_parts.append("service_type = %s")
        params.append(service_type)
    
    if datetime_obj is not None:
        update_parts.append("datetime = %s")
        params.append(datetime_obj)
    
    if duration is not None:
        update_parts.append("duration = %s")
        params.append(duration)
    
    if status is not None:
        update_parts.append("status = %s")
        params.append(status)
    
    if notes is not None:
        update_parts.append("notes = %s")
        params.append(notes)
    
    # Add updated_at timestamp
    update_parts.append("updated_at = %s")
    params.append(datetime.now())
    
    # If no fields to update, return early
    if not update_parts:
        return False
    
    # Complete the query
    sql = f"""
    UPDATE appointments
    SET {", ".join(update_parts)}
    WHERE id = %s
    """
    
    # Add appointment_id to params
    params.append(appointment_id)
    
    cursor.execute(sql, params)
    return True

def delete_appointment(appointment_id):
    cursor = db.get_cursor()
    
    # First check if there are any reports or comments associated with this appointment
    sql = "SELECT COUNT(*) FROM reports WHERE appointment_id = %s"
    cursor.execute(sql, (appointment_id,))
    report_count = cursor.fetchone()[0]
    
    if report_count > 0:
        return False
    
    sql = "SELECT COUNT(*) FROM comments WHERE appointment_id = %s"
    cursor.execute(sql, (appointment_id,))
    comment_count = cursor.fetchone()[0]
    
    if comment_count > 0:
        return False
    
    # If no related records, delete the appointment
    sql = "DELETE FROM appointments WHERE id = %s"
    cursor.execute(sql, (appointment_id,))
    
    return True

def get_professionals():
    cursor = db.get_cursor()
    sql = """
    SELECT id, username
    FROM users
    WHERE user_type = 'Professional'
    ORDER BY username
    """
    cursor.execute(sql)
    
    professionals = []
    for row in cursor.fetchall():
        professionals.append({
            'id': row[0],
            'username': row[1]
        })
    
    return professionals