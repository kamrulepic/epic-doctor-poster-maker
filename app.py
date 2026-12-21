
import os
from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import text

db = SQLAlchemy()


# DOCTOR DATABASE MODEL
class Doctor(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    doctor_name = db.Column(db.String(200), nullable=False)
    degree = db.Column(db.String(300))
    specialist = db.Column(db.String(200))
    designation = db.Column(db.String(200))

    hospital_name = db.Column(db.String(250))
    chamber_address = db.Column(db.Text)

    mobile = db.Column(db.String(30))
    email = db.Column(db.String(150))

    profile_image = db.Column(db.String(500))

    is_active = db.Column(db.Boolean, default=True)

    created_at = db.Column(
        db.DateTime,
        server_default=db.func.now()
    )


# DEPARTMENT DATABASE MODEL
class Department(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    department_name = db.Column(
        db.String(200),
        unique=True,
        nullable=False
    )

    description = db.Column(db.Text)

    is_active = db.Column(
        db.Boolean,
        default=True
    )

    created_at = db.Column(
        db.DateTime,
        server_default=db.func.now()
    )

# BRANCH DATABASE MODEL
class Branch(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    branch_name = db.Column(
        db.String(200),
        unique=True,
        nullable=False
    )

    branch_code = db.Column(
        db.String(50),
        unique=True
    )

    address = db.Column(db.Text)

    mobile = db.Column(db.String(30))

    email = db.Column(db.String(150))

    is_active = db.Column(
        db.Boolean,
        default=True
    )

    created_at = db.Column(
        db.DateTime,
        server_default=db.func.now()
    )

# CHAMBER SCHEDULE DATABASE MODEL
class ChamberSchedule(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    doctor_id = db.Column(
        db.Integer,
        db.ForeignKey("doctor.id"),
        nullable=False
    )

    branch_id = db.Column(
        db.Integer,
        db.ForeignKey("branch.id"),
        nullable=False
    )

    chamber_day = db.Column(
        db.String(30),
        nullable=False
    )

    start_time = db.Column(
        db.String(20),
        nullable=False
    )

    end_time = db.Column(
        db.String(20),
        nullable=False
    )

    appointment_contact = db.Column(db.String(100))

    notes = db.Column(db.Text)

    is_active = db.Column(
        db.Boolean,
        default=True
    )

    created_at = db.Column(
        db.DateTime,
        server_default=db.func.now()
    )

def create_app():
    app = Flask(__name__)

    database_url = os.environ.get("DATABASE_URL")

    if database_url:
        if database_url.startswith("postgres://"):
            database_url = database_url.replace(
                "postgres://",
                "postgresql+psycopg://",
                1
            )
        elif database_url.startswith("postgresql://"):
            database_url = database_url.replace(
                "postgresql://",
                "postgresql+psycopg://",
                1
            )

    app.config["SQLALCHEMY_DATABASE_URI"] = (
        database_url or "sqlite:///epic_poster.db"
    )

    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    app.config["SECRET_KEY"] = os.environ.get(
        "SECRET_KEY",
        "change-this-secret-key"
    )

    db.init_app(app)

    # CREATE DATABASE TABLES
    with app.app_context():
        db.create_all()

    @app.route("/")
    def home():
        return render_template("index.html")

    @app.route("/health")
    def health():
        return {"status": "healthy"}

    @app.route("/db-check")
    def db_check():
        try:
            with db.engine.connect() as connection:
                connection.execute(text("SELECT 1"))

            return {
                "status": "success",
                "database": "connected"
            }

        except Exception:
            app.logger.exception("Database connection failed")

            return {
                "status": "error",
                "message": "Database connection failed. Check server logs."
            }, 500

    @app.route("/doctors/add", methods=["GET", "POST"])
    def add_doctor():
        if request.method == "POST":
            doctor = Doctor(
                doctor_name=request.form.get(
                    "doctor_name", ""
                ).strip(),
                degree=request.form.get("degree", "").strip(),
                specialist=request.form.get("specialist", "").strip(),
                designation=request.form.get("designation", "").strip(),
                hospital_name=request.form.get(
                    "hospital_name", ""
                ).strip(),
                chamber_address=request.form.get(
                    "chamber_address", ""
                ).strip(),
                mobile=request.form.get("mobile", "").strip(),
                email=request.form.get("email", "").strip()
            )

            if not doctor.doctor_name:
                return "Doctor name is required", 400

            try:
                db.session.add(doctor)
                db.session.commit()
                return "Doctor saved successfully!"

            except Exception:
                db.session.rollback()
                app.logger.exception("Doctor save failed")
                return "Could not save doctor. Please check server logs.", 500

        return render_template("doctor_add.html")

    # DOCTOR LIST
    @app.route("/doctors")
    def doctor_list():
        doctors = Doctor.query.order_by(
            Doctor.id.desc()
        ).all()

        return render_template(
            "doctor_list.html",
            doctors=doctors
        )

    
    # EDIT DOCTOR
    @app.route("/doctors/<int:doctor_id>/edit", methods=["GET", "POST"])
    def edit_doctor(doctor_id):
        doctor = db.get_or_404(Doctor, doctor_id)

        if request.method == "POST":
            doctor.doctor_name = request.form.get("doctor_name", "").strip()
            doctor.degree = request.form.get("degree", "").strip()
            doctor.specialist = request.form.get("specialist", "").strip()
            doctor.designation = request.form.get("designation", "").strip()
            doctor.hospital_name = request.form.get("hospital_name", "").strip()
            doctor.chamber_address = request.form.get("chamber_address", "").strip()
            doctor.mobile = request.form.get("mobile", "").strip()
            doctor.email = request.form.get("email", "").strip()

            if not doctor.doctor_name:
                return "Doctor name is required", 400

            try:
                db.session.commit()
                return redirect(url_for("doctor_list"))
            except Exception:
                db.session.rollback()
                app.logger.exception("Doctor update failed")
                return "Could not update doctor. Please check server logs.", 500

        return render_template("doctor_edit.html", doctor=doctor)


    # DELETE DOCTOR
    @app.route("/doctors/<int:doctor_id>/delete", methods=["POST"])
    def delete_doctor(doctor_id):
        doctor = db.get_or_404(Doctor, doctor_id)

        try:
            db.session.delete(doctor)
            db.session.commit()
            return redirect(url_for("doctor_list"))
        except Exception:
            db.session.rollback()
            app.logger.exception("Doctor delete failed")
            return "Could not delete doctor. Please check server logs.", 500

    
    # DEPARTMENT LIST
    @app.route("/departments")
    def department_list():
        departments = Department.query.order_by(
            Department.department_name.asc()
        ).all()

        return render_template(
            "department_list.html",
            departments=departments
        )

    # ADD DEPARTMENT
    @app.route("/departments/add", methods=["GET", "POST"])
    def add_department():
        if request.method == "POST":
            department_name = request.form.get(
                "department_name", ""
            ).strip()

            description = request.form.get(
                "description", ""
            ).strip()

            if not department_name:
                return "Department name is required", 400

            existing = Department.query.filter_by(
                department_name=department_name
            ).first()

            if existing:
                return "This department already exists.", 400

            try:
                department = Department(
                    department_name=department_name,
                    description=description
                )

                db.session.add(department)
                db.session.commit()

                return redirect(url_for("department_list"))

            except Exception:
                db.session.rollback()
                app.logger.exception("Department save failed")
                return "Could not save department. Please check server logs.", 500

        return render_template("department_add.html")

        # BRANCH LIST
    @app.route("/branches")
    def branch_list():
        branches = Branch.query.order_by(
            Branch.branch_name.asc()
        ).all()

        return render_template(
            "branch_list.html",
            branches=branches
        )

    # ADD BRANCH
    @app.route("/branches/add", methods=["GET", "POST"])
    def add_branch():
        if request.method == "POST":
            branch_name = request.form.get(
                "branch_name", ""
            ).strip()

            branch_code = request.form.get(
                "branch_code", ""
            ).strip()

            address = request.form.get(
                "address", ""
            ).strip()

            mobile = request.form.get(
                "mobile", ""
            ).strip()

            email = request.form.get(
                "email", ""
            ).strip()

            if not branch_name:
                return "Branch name is required", 400

            existing = Branch.query.filter_by(
                branch_name=branch_name
            ).first()

            if existing:
                return "This branch already exists.", 400

            if branch_code:
                existing_code = Branch.query.filter_by(
                    branch_code=branch_code
                ).first()

                if existing_code:
                    return "This branch code already exists.", 400

            try:
                branch = Branch(
                    branch_name=branch_name,
                    branch_code=branch_code or None,
                    address=address,
                    mobile=mobile,
                    email=email
                )

                db.session.add(branch)
                db.session.commit()

                return redirect(url_for("branch_list"))

            except Exception:
                db.session.rollback()
                app.logger.exception("Branch save failed")
                return "Could not save branch. Please check server logs.", 500

        return render_template("branch_add.html")

        # EDIT BRANCH
    @app.route("/branches/<int:branch_id>/edit", methods=["GET", "POST"])
    def edit_branch(branch_id):
        branch = db.get_or_404(Branch, branch_id)

        if request.method == "POST":
            branch_name = request.form.get(
                "branch_name", ""
            ).strip()

            branch_code = request.form.get(
                "branch_code", ""
            ).strip()

            address = request.form.get(
                "address", ""
            ).strip()

            mobile = request.form.get(
                "mobile", ""
            ).strip()

            email = request.form.get(
                "email", ""
            ).strip()

            if not branch_name:
                return "Branch name is required", 400

            existing = Branch.query.filter(
                Branch.branch_name == branch_name,
                Branch.id != branch_id
            ).first()

            if existing:
                return "This branch already exists.", 400

            if branch_code:
                existing_code = Branch.query.filter(
                    Branch.branch_code == branch_code,
                    Branch.id != branch_id
                ).first()

                if existing_code:
                    return "This branch code already exists.", 400

            try:
                branch.branch_name = branch_name
                branch.branch_code = branch_code or None
                branch.address = address
                branch.mobile = mobile
                branch.email = email

                db.session.commit()

                return redirect(url_for("branch_list"))

            except Exception:
                db.session.rollback()
                app.logger.exception("Branch update failed")
                return "Could not update branch.", 500

        return render_template(
            "branch_edit.html",
            branch=branch
        )

    # DELETE BRANCH
    @app.route("/branches/<int:branch_id>/delete", methods=["POST"])
    def delete_branch(branch_id):
        branch = db.get_or_404(Branch, branch_id)

        try:
            db.session.delete(branch)
            db.session.commit()

            return redirect(url_for("branch_list"))

        except Exception:
            db.session.rollback()
            app.logger.exception("Branch delete failed")
            return "Could not delete branch.", 500

    

    # CHAMBER SCHEDULE LIST
    @app.route("/schedules")
    def schedule_list():
        schedules = ChamberSchedule.query.order_by(
            ChamberSchedule.id.desc()
        ).all()

        return render_template(
            "schedule_list.html",
            schedules=schedules,
            Doctor=Doctor,
            Branch=Branch
        )

    # ADD CHAMBER SCHEDULE
    @app.route("/schedules/add", methods=["GET", "POST"])
    def add_schedule():
        doctors = Doctor.query.filter_by(
            is_active=True
        ).order_by(Doctor.doctor_name).all()

        branches = Branch.query.filter_by(
            is_active=True
        ).order_by(Branch.branch_name).all()

        if request.method == "POST":
            doctor_id = request.form.get("doctor_id")
            branch_id = request.form.get("branch_id")
            chamber_day = request.form.get("chamber_day")
            start_time = request.form.get("start_time")
            end_time = request.form.get("end_time")

            if not all([
                doctor_id,
                branch_id,
                chamber_day,
                start_time,
                end_time
            ]):
                return "সব প্রয়োজনীয় তথ্য পূরণ করুন।"

            schedule = ChamberSchedule(
                doctor_id=int(doctor_id),
                branch_id=int(branch_id),
                chamber_day=chamber_day,
                start_time=start_time,
                end_time=end_time,
                appointment_contact=request.form.get(
                    "appointment_contact"
                ),
                notes=request.form.get("notes"),
                is_active=True
            )

            db.session.add(schedule)
            db.session.commit()

            return redirect(url_for("schedule_list"))

        return render_template(
            "schedule_add.html",
            doctors=doctors,
            branches=branches
        )

    
    # EDIT CHAMBER SCHEDULE
    @app.route("/schedules/<int:schedule_id>/edit", methods=["GET", "POST"])
    def edit_schedule(schedule_id):
        schedule = db.get_or_404(ChamberSchedule, schedule_id)

        doctors = Doctor.query.filter_by(
            is_active=True
        ).order_by(Doctor.doctor_name).all()

        branches = Branch.query.filter_by(
            is_active=True
        ).order_by(Branch.branch_name).all()

        if request.method == "POST":
            doctor_id = request.form.get("doctor_id")
            branch_id = request.form.get("branch_id")
            chamber_day = request.form.get("chamber_day")
            start_time = request.form.get("start_time")
            end_time = request.form.get("end_time")

            if not all([
                doctor_id,
                branch_id,
                chamber_day,
                start_time,
                end_time
            ]):
                return "সব প্রয়োজনীয় তথ্য পূরণ করুন।"

            schedule.doctor_id = int(doctor_id)
            schedule.branch_id = int(branch_id)
            schedule.chamber_day = chamber_day
            schedule.start_time = start_time
            schedule.end_time = end_time
            schedule.appointment_contact = request.form.get(
                "appointment_contact"
            )
            schedule.notes = request.form.get("notes")

            db.session.commit()

            return redirect(url_for("schedule_list"))

        return render_template(
            "schedule_edit.html",
            schedule=schedule,
            doctors=doctors,
            branches=branches
        )

    # DELETE CHAMBER SCHEDULE
    @app.route("/schedules/<int:schedule_id>/delete", methods=["POST"])
    def delete_schedule(schedule_id):
        schedule = db.get_or_404(ChamberSchedule, schedule_id)

        db.session.delete(schedule)
        db.session.commit()

        return redirect(url_for("schedule_list"))
    
    
    # POSTER DESIGNER
    @app.route("/designer")
    def poster_designer():
        doctors = Doctor.query.filter_by(
            is_active=True
        ).order_by(Doctor.doctor_name).all()

        departments = Department.query.filter_by(
            is_active=True
        ).order_by(Department.department_name).all()

        schedules = ChamberSchedule.query.filter_by(
            is_active=True
        ).all()

        schedule_data = {}

        for schedule in schedules:
            branch = Branch.query.get(schedule.branch_id)

            schedule_data.setdefault(
                schedule.doctor_id, []
            ).append({
                "branch": branch.branch_name if branch else "",
                "day": schedule.chamber_day,
                "start": schedule.start_time,
                "end": schedule.end_time,
                "contact": schedule.appointment_contact or ""
            })

        return render_template(
            "poster_designer.html",
            doctors=doctors,
            departments=departments,
            schedule_data=schedule_data
        )

    
    return app

app = create_app()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)

