from flask_wtf import FlaskForm
from wtforms import StringField, SubmitField, IntegerField, SelectField
from wtforms.validators import DataRequired, Length, NumberRange

class ReportForm(FlaskForm):
    content = StringField('Content', validators=[DataRequired(), Length(min=1, max=300, message="Maximum length of report content is 500, minium is 1" )])
    rating = IntegerField('Rating', validators=[DataRequired(),NumberRange(min=1, max=10)])
    submit = SubmitField('Report')

# class ResponseReportForm(FlaskForm):
#     response = StringField('Response', validators=[DataRequired(), Length(min=1, max=300, message="Maximum length of report response is 500, minium is 1" )])
#     submit = SubmitField('Respond')


class UpdateReportForm(FlaskForm):
    content = StringField('Content', validators=[DataRequired(), Length(min=1, max=300, message="Maximum length of report content is 500, minium is 1" )])
    rating = IntegerField('Rating', validators=[DataRequired(),NumberRange(min=1, max=10)])
    response = StringField('Response', validators=[DataRequired(), Length(min=1, max=300, message="Maximum length of report content is 500, minium is 1" )])
    submit = SubmitField('Update')