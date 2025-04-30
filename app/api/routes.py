from app.appointment.appointment import *
from flask import jsonify, request, render_template
from models.database import db
from __init__ import api

# >>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>
@api.route("/")
def documentation():
    return render_template("api_doc.html")
# >>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>
@api.route("/appointments", methods=['GET'])
def get_appointments():
    appointments = []
    query = "select * from appointments"
    with db.get_cursor() as curr:
        try:
            curr.execute(query)
            appointments_data = curr.fetchall()
        except Exception as e:
            return jsonify ({'error': e}), 404
    for appt in appointments_data:
        appointment = {
            'id': appt[0],
            'client_id': appt[1],
            'professional_id': appt[2],
            'service_type': appt[3],
            'datetime': appt[4],
            'duration': appt[5],
            'status': appt[6],
            'notes': appt[7],
            'created_at': appt[8],
            'updated_at': appt[9]
        }
        appointments.append(appointment)
    if len(appointments) == 0:
        return jsonify ({'error': 'no appointments'}), 404
    return jsonify(appointments), 200

# >>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>
@api.route("/appointments/<id>")
def get_appointments():
    pass
# >>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>
@api.route("/appointment/<id>")
def get_appointments():
    pass
