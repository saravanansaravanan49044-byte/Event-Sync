
import os
import qrcode

from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    flash
)

from config import Config
from database import db

app = Flask(__name__)
app.config.from_object(Config)
app.secret_key = "eventsync-secret-key"

db.init_app(app)

from models.workshop import Workshop
from models.attendance import Attendance


QR_FOLDER = os.path.join("static", "qr_codes")
os.makedirs(QR_FOLDER, exist_ok=True)


with app.app_context():
    db.create_all()


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/workshops")
def workshops():
    all_workshops = Workshop.query.all()

    return render_template(
        "workshops.html",
        workshops=all_workshops
    )


@app.route("/dashboard")
def dashboard():

    all_workshops = Workshop.query.all()

    total_workshops = Workshop.query.count()

    total_participants = db.session.query(
        db.func.sum(Workshop.registered_count)
    ).scalar() or 0

    total_attendance = Attendance.query.count()

    attendance_counts = {}
    attendance_records = {}

    for workshop in all_workshops:

        records = Attendance.query.filter_by(
            workshop_id=workshop.id
        ).all()

        attendance_counts[workshop.id] = len(records)
        attendance_records[workshop.id] = records

    return render_template(
        "dashboard.html",
        workshops=all_workshops,
        total_workshops=total_workshops,
        total_participants=total_participants,
        total_attendance=total_attendance,
        attendance_counts=attendance_counts,
        attendance_records=attendance_records
    )


@app.route("/add-workshop", methods=["GET", "POST"])
def add_workshop():

    if request.method == "POST":

        new_workshop = Workshop(
            title=request.form["title"],
            description=request.form["description"],
            date=request.form["date"],
            venue=request.form["venue"],
            capacity=int(request.form["capacity"])
        )

        db.session.add(new_workshop)
        db.session.commit()

        flash("Workshop added successfully!", "success")

        return redirect(url_for("workshops"))

    return render_template("add_workshop.html")


@app.route("/register/<int:workshop_id>", methods=["POST"])
def register(workshop_id):

    workshop = db.session.get(Workshop, workshop_id)

    if workshop is None:

        flash("Workshop not found!", "error")

    elif workshop.registered_count >= workshop.capacity:

        flash("Sorry! Workshop is full.", "error")

    else:

        workshop.registered_count += 1
        db.session.commit()

        flash("Registration successful!", "success")

    return redirect(url_for("workshops"))


@app.route("/qr/<int:workshop_id>")
def generate_qr(workshop_id):

    workshop = db.session.get(Workshop, workshop_id)

    if workshop is None:
        return "Workshop not found!", 404

    # Automatically use the current website address
    checkin_url = (
        request.host_url.rstrip("/")
        + url_for("check_in", workshop_id=workshop.id)
    )

    qr_image = qrcode.make(checkin_url)

    qr_filename = f"workshop_{workshop.id}.png"

    qr_path = os.path.join(
        QR_FOLDER,
        qr_filename
    )

    qr_image.save(qr_path)

    return render_template(
        "qr_code.html",
        workshop=workshop,
        qr_filename=qr_filename
    )


@app.route("/check-in/<int:workshop_id>", methods=["GET", "POST"])
def check_in(workshop_id):

    workshop = db.session.get(Workshop, workshop_id)

    if workshop is None:
        return "Workshop not found!", 404

    if request.method == "POST":

        name = request.form.get(
            "participant_name", ""
        ).strip()

        email = request.form.get(
            "email", ""
        ).strip()

        if not name or not email:

            flash(
                "Please enter your name and email.",
                "error"
            )

            return redirect(
                url_for("check_in", workshop_id=workshop.id)
            )

        existing = Attendance.query.filter_by(
            workshop_id=workshop.id,
            email=email
        ).first()

        if existing:

            flash(
                "Attendance already marked!",
                "info"
            )

        else:

            attendance = Attendance(
                workshop_id=workshop.id,
                participant_name=name,
                email=email
            )

            db.session.add(attendance)
            db.session.commit()

            flash(
                "Attendance marked successfully!",
                "success"
            )

        return redirect(
            url_for("check_in", workshop_id=workshop.id)
        )

    records = Attendance.query.filter_by(
        workshop_id=workshop.id
    ).all()

    return render_template(
        "check_in.html",
        workshop=workshop,
        records=records
    )


if __name__ == "__main__":

    app.run(
        host="0.0.0.0",
        port=5000,
        debug=True
    )
