from flask import Flask
from config import Config
from flask_login import LoginManager
from models.database import db
from flask_jwt_extended import JWTManager
import os


login_manager = LoginManager()
login_manager.login_view = 'user.login'
login_manager.login_message_category = 'info'

jwt = JWTManager()

def create_app():
    
    app = Flask(__name__)
    app.config.from_object(Config)
    
    app.config['SECRET_KEY'] = Config.SECRET_KEY
    

    app.config['JWT_SECRET_KEY'] = Config.SECRET_KEY
    jwt.init_app(app)
    
   
    login_manager.init_app(app)
    
   
    from app.user.routes import user
    from app.main.routes import main
    from app.appointment.routes import appointment
    from app.report.routes import report
    from app.administration import admin
    from app.api.__init__ import api
    from app.user.user import get_user
    
    app.register_blueprint(api, url_prefix='/api')
    app.register_blueprint(user)
    app.register_blueprint(main)
    app.register_blueprint(appointment)
    app.register_blueprint(report)
    app.register_blueprint(admin)
    
    
    
    
    @login_manager.user_loader
    def load_user(username):
        return get_user(username)
    
    return app