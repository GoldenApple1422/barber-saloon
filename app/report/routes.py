from flask import render_template, redirect, url_for, flash
from app.report.form import ReportForm, UpdateReportForm
from app.report.report import * 
from app.appointment.appointment import *
from flask_login import login_required, current_user
from app.report.__init__ import report
# >>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>

@report.route("/reports")
@login_required
def reports_view():
    if not current_user.is_admin:
        flash('You cannot access these reports', 'warning')
        return redirect(url_for('main.home'))
    reports = get_all_reports()
    return render_template("reports.html", reports = reports)
# >>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>

@report.route("/report/<id>", methods=['GET', 'POST'])
@login_required
def report_view(id):
    condition = f'appointment_id = {id}'
    report = get_report(condition)
    appointment = get_appointment(id)
    if (current_user.id != report._author_id or current_user.id != appointment['client_id'] or current_user.id != appointment['professional_id']) and not current_user.is_admin:
        flash('You cannot access this report', 'warning')
        return redirect(url_for('main.home'))
    form = UpdateReportForm()
    if not report:
        abort(404, description = f"oops report {id} does not exist" )
    if form.validate_on_submit():
        update_report(form.content.data,form.rating.data, form.response.data, report._id)
        flash('Added response', 'success')
        return render_template('report.html')
    return render_template('report.html', report = report, form = form)

# >>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>
@report.route('/add_report/<appoint_id>', methods=['GET', 'POST'])
@login_required
def add_report_view(appoint_id):
    form = ReportForm()
    condition = f'appointment_id = {appoint_id}'
    report = get_report(condition)
    if report:
        flash('Report already exists', 'warning')
        return redirect(url_for('report.report_view', id = appoint_id)) 
    if form.validate_on_submit():
        report = Report()
        report._appointment_id = appoint_id
        report._content = form.content.data
        report._rating = form.rating.data
        report._author_id = current_user.id
        report._response = 'No response yet'
        add_report(report)
        return redirect(url_for('report.report_view', id = report._appointment_id))
    return render_template('add_report.html', form = form)


