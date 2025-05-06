from models.database import db
from datetime import datetime

class Appointment:
    """Appointment class for structured appointment data"""
    def __init__(self, id, client_id, professional_id, service_type, datetime, duration, 
                 status, notes, created_at, updated_at, client_name=None, professional_name=None):
        self.id = id
        self.client_id = client_id
        self.professional_id = professional_id
        self.service_type = service_type
        self.datetime = datetime
        self.duration = duration
        self.status = status
        self.notes = notes
        self.created_at = created_at
        self.updated_at = updated_at
        self.client_name = client_name
        self.professional_name = professional_name

def create_appointment(client_id, professional_id, service_type, datetime_obj, duration, notes=None):
    try:
        with db.db_conn().cursor() as cursor:
            sql = """
            INSERT INTO appointments (client_id, professional_id, service_type, datetime, duration, status, notes)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            RETURNING id
            """
            cursor.execute(sql, (client_id, professional_id, service_type, datetime_obj, duration, "pending", notes))
            
            appointment_id = cursor.fetchone()[0]
            db.db_conn().commit()
            return appointment_id
    except Exception as e:
        db.db_conn().rollback()
        print(f"Error creating appointment: {e}")
        return None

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
    
    if user_type == 'Client':
        sql = """
        SELECT a.id, a.client_id, a.professional_id, a.service_type, a.datetime, a.duration, 
               a.status, a.notes, a.created_at, a.updated_at, u.username as professional_name
        FROM appointments a
        JOIN users u ON a.professional_id = u.id
        WHERE a.client_id = %s
        ORDER BY a.datetime DESC
        """
        cursor.execute(sql, (user_id,))
    elif user_type == 'Professional':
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
        
        if len(row) > 10:
            if user_type == 'Client':
                appointment['professional_name'] = row[10]
            else:
                appointment['client_name'] = row[10]
                
        appointments.append(appointment)
    
    return appointments

def update_appointment(appointment_id, service_type=None, datetime_obj=None, duration=None, status=None, notes=None):
    cursor = db.get_cursor()
    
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
    
    # if theres no fields to update, return early
    if not update_parts:
        return False
    
    # to complete the query
    sql = f"""
    UPDATE appointments
    SET {", ".join(update_parts)}
    WHERE id = %s
    """
    
    # add an appointment_id to params
    params.append(appointment_id)
    
    cursor.execute(sql, params)
    return True

def delete_appointment(appointment_id):
    try:
        cursor = db.get_cursor()
        
        # first i wanna check if there are any reports or comments associated with this appointment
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
        
        # if theres no other related records, delete the appointment
        sql = "DELETE FROM appointments WHERE id = %s"
        cursor.execute(sql, (appointment_id,))
        db.db_conn().commit()
        
        return True
    
    except Exception as e:
        db.db_conn().rollback()
        print(f"Error deleting appointment: {e}")
        return False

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

def get_all_appointments(limit=None):
    """Get all appointments from the database"""
    try:
        with db.db_conn().cursor() as cursor:
            query = """
                SELECT a.*, c.username as client_name, p.username as professional_name 
                FROM appointments a
                JOIN users c ON a.client_id = c.id
                JOIN users p ON a.professional_id = p.id
                ORDER BY a.datetime DESC
            """
            if limit:
                query += f" LIMIT {int(limit)}"
            
            cursor.execute(query)
            appointments = cursor.fetchall()
            
            result = []
            for appt in appointments:
                appointment = Appointment(
                    id=appt[0],
                    client_id=appt[1],
                    professional_id=appt[2],
                    service_type=appt[3],
                    datetime=appt[4],
                    duration=appt[5],
                    status=appt[6],
                    notes=appt[7],
                    created_at=appt[8],
                    updated_at=appt[9],
                    client_name=appt[10],
                    professional_name=appt[11]
                )
                result.append(appointment)
            return result
    except Exception as e:
        print(f"Error getting appointments: {e}")
        return []

def get_appointments_paginated(page=1, per_page=10, service_type=None, status=None):
    """Get paginated appointments with optional filtering"""
    try:
        with db.db_conn().cursor() as cursor:
            # Count total appointments for pagination
            count_query = """
                SELECT COUNT(*) FROM appointments a
                JOIN users c ON a.client_id = c.id
                JOIN users p ON a.professional_id = p.id
                WHERE 1=1
            """
            
            # Main query for data
            query = """
                SELECT a.*, c.username as client_name, p.username as professional_name 
                FROM appointments a
                JOIN users c ON a.client_id = c.id
                JOIN users p ON a.professional_id = p.id
                WHERE 1=1
            """
            
            params = []
            
            # Add filters if provided
            if service_type:
                count_query += " AND a.service_type = %s"
                query += " AND a.service_type = %s"
                params.append(service_type)
                
            if status:
                count_query += " AND a.status = %s"
                query += " AND a.status = %s"
                params.append(status)
            
            # Get total count
            cursor.execute(count_query, params)
            total = cursor.fetchone()[0]
            
            # Add pagination
            query += " ORDER BY a.datetime DESC LIMIT %s OFFSET %s"
            offset = (page - 1) * per_page
            params.extend([per_page, offset])
            
            cursor.execute(query, params)
            appointments = cursor.fetchall()
            
            result = []
            for appt in appointments:
                appointment = Appointment(
                    id=appt[0],
                    client_id=appt[1],
                    professional_id=appt[2],
                    service_type=appt[3],
                    datetime=appt[4],
                    duration=appt[5],
                    status=appt[6],
                    notes=appt[7],
                    created_at=appt[8],
                    updated_at=appt[9],
                    client_name=appt[10],
                    professional_name=appt[11]
                )
                result.append(appointment)
                
            # Calculate pagination info
            total_pages = (total + per_page - 1) // per_page
            has_next = page < total_pages
            has_prev = page > 1
            
            return {
                'appointments': result,
                'total': total,
                'page': page,
                'per_page': per_page,
                'total_pages': total_pages,
                'has_next': has_next,
                'has_prev': has_prev
            }
    except Exception as e:
        print(f"Error getting paginated appointments: {e}")
        return {
            'appointments': [],
            'total': 0,
            'page': page,
            'per_page': per_page,
            'total_pages': 0,
            'has_next': False,
            'has_prev': False
        }