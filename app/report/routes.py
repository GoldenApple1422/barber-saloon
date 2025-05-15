from flask import render_template, redirect, url_for, flash
from app.report.form import ReportForm, UpdateReportForm
from app.report.report import * 
from app.user.user import *
from app.appointment.appointment import *
from flask_login import login_required, current_user
from app.report.__init__ import report
import pdb
# >>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>
#shows all reports, only admin
@report.route("/reports")
@login_required
def reports_view():
    if not current_user.is_admin:
        flash('You cannot access these reports', 'warning')
        return redirect(url_for('main.home'))
    reports = get_all_reports()
    return render_template("reports.html", reports = reports)
# >>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>
#shows one report with appoint id
@report.route("/report/<appoint_id>", methods=['GET', 'POST'])
@login_required
def report_view(appoint_id):
    report = get_report(appoint_id)
    if not report:
        flash('Report does not exist')
        return redirect(url_for('main.home'))
    appointment = get_appointment(appoint_id)
    
        
    user_data = get_user_data()
    if not can_access_report(current_user, user_data, appointment):
        flash('You cannot access this report', 'warning')
        return redirect(url_for('main.home'))
    return render_template('report.html', report = report, is_admin = current_user.is_admin, is_professional = current_user.id == appointment['professional_id'])

#returns true if user can access report
def can_access_report(current_user, user_data, appointment):
    if current_user.is_admin:
        return True
    is_client = user_data[0] == appointment['client_id']
    is_professional = user_data[0] == appointment['professional_id']
    return is_client or is_professional

#gets the current user data
def get_user_data():
    cursor = db.get_cursor()
    sql = "SELECT * FROM users WHERE username = %s"
    cursor.execute(sql, (current_user.username,))
    return cursor.fetchone()

# >>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>
#Add a report form
@report.route('/add_report/<appoint_id>', methods=['GET', 'POST'])
@login_required
def add_report_view(appoint_id):
    form = ReportForm()
    condition = f'appointment_id = {appoint_id}'
    report = get_report(condition)
    if report:
        flash('Report already exists', 'warning')
        return redirect(url_for('report.report_view', appoint_id = appoint_id)) 
    
    user_data = get_user_data()
    appointment = get_appointment(appoint_id)
    if not can_access_report(current_user, user_data, appointment):
        flash('You cannot add a report to this appointment', 'warning')
        return redirect(url_for('main.home'))
    
    if form.validate_on_submit():
        report = Report(None, appoint_id, current_user.id, form.content.data, form.rating.data, 'No respone Yet', None, None)
        appoint_id = add_report(report)
        return redirect(url_for('report.report_view', appoint_id = appoint_id))
    return render_template('add_report.html', form = form)

# >>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>
#Delete a report associated to an appointment
@report.route("/report/<appoint_id>/delete", methods=['POST'])
@login_required
def delete_appointment_report(appoint_id):
    report = get_report(appoint_id)
    if not report:
        flash('Report does not exist')
        return redirect(url_for('main.home'))
    appointment = get_appointment(appoint_id)
    
    user_data = get_user_data()

    if not can_access_report(current_user, user_data, appointment):
        flash('You cannot access this report', 'warning')
        return redirect(url_for('main.home'))
    
    delete_report(report)
    flash('Report Deleted', 'success')
    return redirect(url_for('appointment.view_appointment', appointment_id = appoint_id))

# >>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>
#Update reports content, rating, or response if professional 
@report.route('/report/<appoint_id>/update', methods=['GET', 'POST'])
@login_required
def update_report_view(appoint_id):
    report = get_report(appoint_id)
    if not report:
        flash('Report does not exist')
        return redirect(url_for('main.home'))
    appointment = get_appointment(appoint_id)
    user_data = get_user_data()

    if not can_access_report(current_user, user_data, appointment):
        flash('You cannot access this report', 'warning')
        return redirect(url_for('main.home'))
    
    form = UpdateReportForm()
    form.rating.data = report._rating
    if form.validate_on_submit():
        response = form.response.data
        content = form.content.data
        rating = form.rating.data
        if response is None or not response:
            response = report._response
        if content is None or not content:
            content = report._content
        if rating is None or not rating:
            rating = report._rating
        update_report(content,rating, response, report._id)
        flash('Updated report', 'success')
        return render_template('report.html', report = get_report(appoint_id), is_admin = current_user.is_admin, is_professional = current_user.id == appointment['professional_id'] )
    return render_template('update_report.html', form=form, report=report,is_admin = current_user.is_admin, is_professional = current_user.id == appointment['professional_id'])

