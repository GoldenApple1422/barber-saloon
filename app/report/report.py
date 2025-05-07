from models.database import db
from app.user.user import *
import pdb

class Report():
    # def __init__(self, appoint_id, content, rating, author_id ):
    #     self_appointment_id = appoint_id
    #     self._content = content
    #     self._rating = rating
    #     self._author_id = author_id
    #     self._response = 'No response yet'

    def __init__(self, id, appointment_id, author_id, content, rating, response, created_at, updated_at):
        self._id = id
        self._appointment_id = appointment_id
        self._author_id = author_id
        self._content = content
        self._rating = rating
        self._response = response
        self._created_at = created_at
        self._updated_at = updated_at

    def to_dict(self):
        return {
            "id": self._id,
            "appointment_id": self._appointment_id,
            "author_id": self._author_id,
            "content": self._content,
            "rating": self._rating,
            "response": self._response,
            "created_at": self._created_at,
            "updated_at": self._updated_at
        }

# >>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>
def get_all_reports():
    query = f'Select * from reports'
    reports = []
    with db.get_cursor() as curr:
        try:
            res = curr.execute(query)
            for report_data in curr.fetchall():
                _id = report_data[0]
                _appointment_id = report_data[1]
                _author_id = report_data[2]
                _content = report_data[3]
                _rating = report_data[4]
                _response = report_data[5]
                _created_at = report_data[6]
                _updated_at = report_data[7]
                report = Report(_id, _appointment_id, _author_id, _content, _rating, _response, _created_at, _updated_at)
                reports.append(report)
        except Exception as e:
            print(e)
    return reports
# >>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>
# Condition must be formatted as for strings "id='{id}'"
def get_report(appoint_id):
    query = f'Select * from reports where appointment_id = %s'
    with db.get_cursor() as curr:
        try:
            # pdb.set_trace()
            res = curr.execute(query, (appoint_id,))
            # pdb.set_trace()
            report_data = curr.fetchone()
            # pdb.set_trace()

            _id = report_data[0]
            _appointment_id = report_data[1]
            _author_id = report_data[2]
            _content = report_data[3]
            _rating = report_data[4]
            _response = report_data[5]
            _created_at = report_data[6]
            _updated_at = report_data[7]
            # pdb.set_trace()

            report = Report(_id, _appointment_id, _author_id, _content, _rating, _response, _created_at, _updated_at)
            return report
        except Exception as e:
            print(e)
# >>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>
def add_report(report):
    columns = 'appointment_id, author_id, content, rating, response'
    query = f'INSERT INTO reports ({columns}) VALUES (%s, %s, %s, %s, %s)'
    with db.get_cursor() as curr:
        cursor = db.get_cursor()
        sql = "SELECT * FROM users WHERE username = %s"
        cursor.execute(sql, (report._author_id,))
        
        user_data = cursor.fetchone()
        values = (
            int(report._appointment_id),
            str(user_data[0]),
            str(report._content),
            int(report._rating),
            str(report._response)
        )
    
        # try:
        curr.execute(query, values)
        db.db_conn().commit()
        return report._appointment_id
        # except Exception as e:
            # print(f"Error inserting into reports: {e}")
            # db.db_conn().rollback()  # Rollback in case of failure
            # return e.args[0]
# >>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>
def delete_report(report):
    query = "delete from reports where id = %s"
    with db.get_cursor() as curr:
        try:
            curr.execute(query, (report._id,))
            db.db_conn().commit()
            return 0
        except Exception as e:
            print(f"Error deleting reports: {e}")
            db.db_conn().rollback()  # Rollback in case of failure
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