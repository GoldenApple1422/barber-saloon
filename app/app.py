from flask import Flask
from config import Config
from flask_login import LoginManager
from models.database import db
from flask_jwt_extended import JWTManager
import os

# Initialize login manager
login_manager = LoginManager()
login_manager.login_view = 'user.login'
login_manager.login_message_category = 'info'

# Initialize JWT manager for API authentication
jwt = JWTManager()

def create_app():
    # Create and configure the app
    app = Flask(__name__)
    app.config.from_object(Config)
    
    # Set secret key
    app.config['SECRET_KEY'] = Config.SECRET_KEY
    
    # Initialize JWT for API
    app.config['JWT_SECRET_KEY'] = Config.SECRET_KEY
    jwt.init_app(app)
    
    # Initialize extensions
    login_manager.init_app(app)
    
    # Register blueprints
    from app.user.routes import user
    from app.main.routes import main
    from app.appointment.routes import appointment
    from app.report.routes import report
    from app.administration import admin
    from app.api import api
    
    app.register_blueprint(user)
    app.register_blueprint(main)
    app.register_blueprint(appointment)
    app.register_blueprint(report)
    app.register_blueprint(admin)
    app.register_blueprint(api, url_prefix='/api')
    
    # Setup user loader for Flask-Login
    from app.user.user import get_user
    
    @login_manager.user_loader
    def load_user(username):
        return get_user(username)
    
    # Create a context processor for templates
    @app.context_processor
    def utility_processor():
        return {
            'current_year': 2025  # Or use datetime.now().year for dynamic year
        }
    
    return app