
from database import db


class Workshop(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    title = db.Column(db.String(150), nullable=False)

    description = db.Column(db.Text)

    date = db.Column(db.String(50), nullable=False)

    venue = db.Column(db.String(150), nullable=False)

    capacity = db.Column(db.Integer, nullable=False)

    registered_count = db.Column(db.Integer, default=0)

    def __repr__(self):
        return f"<Workshop {self.title}>"
