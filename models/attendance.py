from database import db
from datetime import datetime


class Attendance(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    workshop_id = db.Column(db.Integer, nullable=False)
    participant_name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(150), nullable=False)
    check_in_time = db.Column(db.DateTime, default=datetime.utcnow)