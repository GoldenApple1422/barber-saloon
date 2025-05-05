import os;
import secrets


class Config:
    SECRET_KEY = secrets.token_hex(16)
    HOST = os.environ.get('DataHost') or 'dc303.dawsoncollege.qc.ca'
    NAME = os.environ.get('DataName') or 'salontown'
    USER = os.environ.get('DataUser') or '2231939'
    PASSWORD = os.environ.get('DataPass') or ''
    PORT = 5432
