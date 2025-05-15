from app.user.user import *
from flask import jsonify, request
from . import api_bp
from datetime import timedelta
from flask_jwt_extended import create_access_token
# >>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>
#returns a access token
@api_bp.route("/login", methods=['POST'])
def api_login():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')
    user = get_user(username)
    if not user or not user.check_password(password):
        return jsonify({"msg": "Incorrect username or password"}), 401
    access_token = create_access_token(
        identity=str(user.username),  
        expires_delta=timedelta(hours=1)
    )
    return jsonify(response='login successful', access_token=access_token), 200