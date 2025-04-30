from models.database import db

class Report():
    def __init__(self, id, appointment_id, author_id, content, rating, response, created_at, updated_at):
        self._id = id
        self._appointment_id = appointment_id
        self._author_id = author_id
        self._content = content
        self._rating = rating
        self._response = response
        self._created_at = created_at
        self._updated_at = updated_at

# >>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>
def get_all_reports():
    query = f'Select * from reports'
    reports = []
    with db.get_cursor() as curr:
        try:
            res = curr.execute(query)
            for report_data in curr.fetchall():
                report = Report()
                report._id = report_data[0]
                report._appointment_id = report_data[1]
                report._author_id = report_data[2]
                report._content = report_data[3]
                report._rating = report_data[4]
                report._response = report_data[5]
                report._created_at = report_data[6]
                report._updated_at = report_data[7]
                reports.append(report)
        except Exception as e:
            print(e)
# >>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>
# Condition must be formatted as for strings "id='{id}'"
def get_report(condition):
    query = f'Select * from reports where {condition}'
    with db.get_cursor() as curr:
        try:
            res = curr.execute(query)
            report_data = curr.fetchone()
            report = Report()
            report._id = report_data[0]
            report._appointment_id = report_data[1]
            report._author_id = report_data[2]
            report._content = report_data[3]
            report._rating = report_data[4]
            report._response = report_data[5]
            report._created_at = report_data[6]
            report._updated_at = report_data[7]
            return report 
        except Exception as e:
            print(e)
# >>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>
def add_report(report):
    columns = 'appointment_id, author_id, content, rating, response'
    query = f'INSERT INTO reports ({columns}) VALUES (%s, %s, %s, %s, %s)'
    values = (
        report._appointment_id,
        report._author_id,
        report._content,
        report._rating,
        report._response
    )
    with db.get_cursor() as curr:
        try:
            curr.execute(query, values)
            db.__connection.commit()
            return 0
        except Exception as e:
            print(f"Error inserting into reports: {e}")
            db.__connection.rollback()  # Rollback in case of failure
            return e.args[0]
# >>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>
def delete_report(report):
    query = "delete from reports where id = %s"
    with db.get_cursor() as curr:
        try:
            curr.execute(query, (report._id))
            db.__connection.commit()
            return 0
        except Exception as e:
            print(f"Error deleting reports: {e}")
            db.__connection.rollback()  # Rollback in case of failure
            return e.args[0]
# >>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>
def update_report(content, rating, response, id):
    query = "update reports set content = %s, rating = %s, response = %s, updated_at = CURRENT_TIMESTAMP where id = %s"
    values = (content, rating, response, id)
    with db.get_cursor() as curr:
        try:
            curr.execute(query, values)
            return 0
        except Exception as e:
            print(e)
            return e.args[0]