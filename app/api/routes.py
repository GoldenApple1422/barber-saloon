from app.appointment.appointment import *
from app.user.user import *
from flask import jsonify, request, render_template
from models.database import db
from __init__ import api
from flask_jwt_extended import jwt_required, get_jwt_identity
# >>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>
@api.route("/")
def documentation():
    return render_template("api_doc.html")
# >>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>
@api.route("/appointments", methods=['GET'])
@jwt_required()
def list_appointments():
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
@api.route("/appointments/<id>", methods=['GET'])
@jwt_required()
def list_appointment(id):
    appointments = get_appointment(id)
    if not appointments or len(appointments) == 0:
        return jsonify ({'error': 'no appointments'}), 404
    return jsonify(appointments), 200
# >>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>
@api.route("/users", methods = ['GET'])
@jwt_required()
def list_users():
    users = get_all_users()
    if not users or len(users) == 0:
        return jsonify ({'error': 'no users'}), 404
    return jsonify(users), 200
# >>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>
@api.route("/users/<username>", methods = ['GET'])
@jwt_required()
def list_user(username):
    user = get_user(username)
    if not user:
        return jsonify ({'error': 'no user'}), 404
    return jsonify(user), 200
