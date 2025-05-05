from flask import Flask
from config import Config
from flask_login import LoginManager
from models.database import db
app = Flask(__name__)
def create_app():
   return app