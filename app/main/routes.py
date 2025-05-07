from flask import render_template, redirect, url_for
from app.main import main
from app.appointment.appointment import get_all_appointments

@main.route('/')
def home():
    # Get the first 5 appointments for homepage display
    appointments = get_all_appointments(limit=5)
    return render_template('home.html', appointments=appointments)

@main.route('/about')
def about():
    return render_template('about.html')

