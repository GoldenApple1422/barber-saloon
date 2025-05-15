from app.appointment.appointment import *
from app.user.user import *
from app.report.report import *
from flask import jsonify, request, render_template
from models.database import db
from . import api_bp
from flask_jwt_extended import jwt_required, get_jwt_identity
from flask_login import login_required
# >>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>
#documentation page
@api_bp.route("/documentation")
@login_required
def documentation():
    return render_template("api_doc.html")

# >>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>
#all appointments in json format
@api_bp.route("/appointments", methods=['GET'])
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
#specific appointment
@api_bp.route("/appointments/<id>", methods=['GET'])
@jwt_required()
def list_appointment(id):
    appointments = get_appointment(id)
    if not appointments or len(appointments) == 0:
        return jsonify ({'error': 'no appointments'}), 404
    return jsonify(appointments), 200
# >>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>
#All users in json format
@api_bp.route("/users", methods = ['GET'])
@jwt_required()
def list_users():
    users_data = get_all_users()
    users = []
    if not users_data or len(users_data) == 0:
        return jsonify ({'error': 'no users'}), 404
    for use in users_data:
        user = {
            'username': use.username,
            'email': use.email,
            'password': use.hash,
            'user_type': use.user_type,
            'is_admin': use.is_admin,
            'admin_type': use.admin_type,
            'profile_pic': use.profile_pic,
            'is_flagged': use.is_flagged,
            'is_warned': use.is_warned,
            'created_at': use.created_at,
            'updated_at': use.updated_at
        }
        users.append(user) 

    return jsonify(users), 200
# >>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>
#Specific user by username
@api_bp.route("/users/<username>", methods = ['GET'])
@jwt_required()
def list_user(username):
    use = get_user(username)
    if not use:
        return jsonify ({'error': 'no user'}), 404
    user = {
            'username': use.username,
            'email': use.email,
            'password': use.hash,
            'user_type': use.user_type,
            'is_admin': use.is_admin,
            'admin_type': use.admin_type,
            'profile_pic': use.profile_pic,
            'is_flagged': use.is_flagged,
            'is_warned': use.is_warned,
            'created_at': use.created_at,
            'updated_at': use.updated_at
        }
    return jsonify(user), 200
# >>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>
#All reports in json format
@api_bp.route("/reports", methods = ['GET'])
@jwt_required()
def list_reports():
    reports = []
    repor = get_all_reports()
    if not repor or len(repor) == 0:
        return jsonify ({'error': 'no reports'}), 404
    for repo in repor:
        report = repo.to_dict()
        reports.append(report)
    return jsonify(reports), 200