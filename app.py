
from flask import Flask, render_template, request, redirect, url_for, flash
from extensions import db
import models
from models import User, Course, Examination, Examiner, ExaminerAssignment
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import LoginManager, login_user, login_required, current_user, logout_user
app = Flask(__name__)
app.config["SECRET_KEY"] = "emp-development-secret-key"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///examination.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
db.init_app(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"
@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

@app.route("/")
def home():
    return render_template("index.html")

#LOGIN
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        user = User.query.filter_by(username=username).first()
        if user and check_password_hash(user.password_hash, password):
            if user.role == "admin" and user.is_active:
                login_user(user)
                return redirect(url_for("admin_dashboard"))
        flash("Invlaid username or password!")
    return render_template("login.html")

@app.route("/examiner/register", methods=["GET", "POST"])
def examiner_register():
    if request.method == "POST":
        username = request.form["username"].strip()
        email = request.form["email"].strip()
        password = request.form["password"]
        full_name = request.form["full_name"].strip()
        qualification = request.form["qualification"].strip()
        experience = request.form["experience"]

        existing_user = User.query.filter((User.username == username) | (User.email == email)).first()
        if existing_user:
            flash("Username or email already exists!")
            return render_template("examiner_register.html")
        new_user = User(username=username, email=email, password_hash = generate_password_hash(password), role="examiner", is_active=True)

        db.session.add(new_user)
        db.session.flush()

        new_examiner = Examiner(user_id=new_user.user_id, full_name=full_name, qualification=qualification, experience=int(experience) if experience else None)
        db.session.add(new_examiner)
        db.session.commit()

        flash("Registration successful! Wait for Admin approval.")
        return redirect(url_for("login"))
    return render_template("examiner_register.html")
#ADMIN DASHBOARD
@app.route("/admin/dashboard")
@login_required

def admin_dashboard():
    if current_user.role != "admin":
        flash("You are not authorized to access this page!")
        return redirect(url_for("login"))
    return render_template("admin/dashboard.html")

#Admin Courses
@app.route("/admin/courses", methods=["GET", "POST"])
@login_required

def manage_courses():

    if current_user.role != "admin":
        flash("You are not authorized to access this page!")
        return redirect(url_for("login"))
    
    if request.method == "POST":
        course_code = request.form["course_code"].strip()
        course_name = request.form["course_name"].strip()
        description = request.form["description"].strip()
        existing_course = Course.query.filter_by(course_code=course_code).first()
        
        if existing_course:
            flash("Course code already exists!")
            return redirect(url_for("manage_courses"))
        
        new_course = Course(course_code=course_code, course_name=course_name, description=description)
        db.session.add(new_course)
        db.session.commit()
        flash("Course added successfully!")
        return redirect(url_for("manage_courses"))
    
    courses = Course.query.order_by(Course.course_code).all()
    return render_template("admin/courses.html", courses=courses)

@app.route("/admin/courses/edit/<int:course_id>", methods=["GET", "POST"])
@login_required
def edit_course(course_id):
    if current_user.role != "admin":
        flash("You are not authorized to access this page!")
        return redirect(url_for("login"))
    course = Course.query.get_or_404(course_id)

    if request.method == "POST":
        course_code = request.form["course_code"].strip()
        course_name = request.form["course_name"].strip()
        description = request.form["description"].strip()
        existing_course = Course.query.filter(Course.course_code == course_code, Course.course_id != course_id).first()
        if existing_course:
            flash("Course code already exists!")
            return redirect(url_for("edit_course", course_id=course_id))
        course.course_code = course_code
        course.course_name = course_name
        course.description = description

        db.session.commit()
        flash("Course updated successfully!")
        return redirect(url_for("manage_courses"))
    return render_template("admin/edit_courses.html", course=course)

@app.route("/admin/courses/deactivate/<int:course_id>", methods=["POST"])
@login_required
def deactivate_course(course_id):
    if current_user.role != "admin":
        flash("You are not authorized to access this page!")
        return redirect(url_for("login"))
    course = Course.query.get_or_404(course_id)
    course.is_active = False
    db.session.commit()
    flash("Course deactivated successfully!")
    return redirect(url_for("manage_courses"))

@app.route("/logout")
@login_required
def logout():
    logout_user()
    flash("You have been logged out successfully!")
    return redirect(url_for("login"))

@app.route("/admin/exams", methods=["GET", 'POST'])
@login_required
def manage_exams():
    if current_user.role != "admin":
        flash("You are not authorized to access this page!")
        return redirect(url_for("login"))
    courses = Course.query.filter_by(is_active=True).all()
    if request.method == "POST":
        exam_name = request.form["exam_name"].strip()
        course_id = request.form["course_id"]
        description = request.form["description"].strip()
        duration = request.form["duration"]

        if not exam_name or not course_id or not duration:
            flash("Please fill in all required fields!")
            return redirect(url_for("manage_exams"))
        new_exam = Examination(exam_name=exam_name, course_id=int(course_id), description=description, duration=int(duration))
        db.session.add(new_exam)
        db.session.commit()

        flash("Examination added successfully!")
        return redirect(url_for("manage_exams"))
    exams = Examination.query.order_by(Examination.exam_id).all()
    return render_template("admin/exams.html", courses=courses, exams=exams)

@app.route("/admin/exams/edit/<int:exam_id>", methods=["GET", "POST"])
@login_required
def edit_exam(exam_id):
    if current_user.role != "admin":
        flash("You are not authorized to access this page!")
        return redirect(url_for("login"))
    exam = Examination.query.get_or_404(exam_id)
    courses = Course.query.all()
    if request.method == "POST":
        exam_name = request.form["exam_name"].strip()
        course_id = request.form["course_id"]
        description = request.form["description"].strip()
        duration = request.form["duration"]
        if not exam_name or not course_id or not duration:
            flash("Please fill in all required fields!")
            return redirect(url_for("edit_exam", exam_id=exam_id))
        exam.exam_name = exam_name
        exam.course_id = int(course_id)
        exam.description = description
        exam.duration = int(duration)

        db.session.commit()
        flash("Examation updated successfully!")
        return redirect(url_for("manage_exams"))
    return render_template("admin/edit_exam.html", exam=exam, courses=courses)

@app.route("/admin/exams/deactivate/<int:exam_id>", methods=["POST"])
@login_required
def deactivate_exam(exam_id):
    if current_user.role !="admin":
        flash("You are not authorized to access this page!")
        return redirect(url_for("login"))
    exam = Examination.query.get_or_404(exam_id)
    exam.is_active = False
    db.session.commit()
    flash("Examination deactivated successfully!")
    return redirect(url_for("manage_exams"))


@app.route("/admin/examiners")
@login_required
def manage_examiners():
    if current_user.role != "admin":
        flash("You are not authorized to access this page!")
        return redirect(url_for("login"))
    examiners = Examiner.query.all()
    return render_template("admin/examiners.html", examiners=examiners)

@app.route("/admin/examiners/approve/<int:examiner_id>", methods=["POST"])
@login_required
def approve_examiner(examiner_id):
    if current_user.role != "admin":
        flash("You are not authorized to access this page!")
        return redirect(url_for("login"))
    examiner = Examiner.query.get_or_404(examiner_id)
    examiner.is_approved=True
    db.session.commit()
    flash("Examiner approved successfully!")
    return redirect(url_for("manage_examiners"))
@app.route("/admin/examiners/reject/<int:examiner_id>", methods=["POST"])
@login_required
def reject_examiner(examiner_id):
    if current_user.role != "admin":
        flash("You are not authorizd to access this page!")
        return redirect(url_for("login"))
    examiner = Examiner.query.get_or_404(examiner_id)
    examiner.is_rejected = True
    examiner.is_approved = False
    examiner.user.is_active = False
    db.session.commit()
    flash("Examiner rejected successfully!")
    return redirect(url_for("manage_examiners"))
@app.route("/admin/examiners/deactivate/<int:examiner_id>", methods=["POST"])
@login_required
def deactivate_examiner(examiner_id):
    if current_user.role != "admin":
        flash("You are not authorized to access this page!")
        return redirect(url_for("login"))
    examiner = Examiner.query.get_or_404(examiner_id)
    if examiner.is_approved and not examiner.is_rejected:
        examiner.user.is_active = False
        db.session.commit()
        flash("Examiner deactivated successfully!")
    return redirect(url_for("manage_examiners"))
@app.route("/admin/examiners/activate/<int:examiner_id>", methods=["POST"])
@login_required
def activate_examiner(examiner_id):
    if current_user.role != "admin":
        flash("You are not authorized to access this page!")
        return redirect(url_for("login"))
    examiner = Examiner.query.get_or_404(examiner_id)

    if examiner.is_approved and not examiner.is_rejected:
        examiner.user.is_active = True
        db.session.commit()
        flash("Examiner activated successfully!")
    return redirect(url_for("manage_examiners"))


@app.route("/admin/assign-examiners", methods=["GET", "POST"])
@login_required
def assign_examiners():
    if current_user.role != "admin":
        flash("You are not authorized to access this page!")
        return redirect(url_for("login"))
    examiners = Examiner.query.filter_by(is_approved=True, is_rejected=False).all()
    exams = Examination.query.filter_by(is_active=True).all()
    if request.method == "POST":
        examiner_id = request.form["examiner_id"]
        exam_id = request.form["exam_id"]
        examiner = Examiner.query.get_or_404(int(examiner_id))
        exam = Examination.query.get_or_404(int(exam_id))
        if not examiner.user.is_active:
            flash("This examiner account is deactivated!")
            return redirect(url_for("assign_examiners"))
        existing_assignment = ExaminerAssignment.query.filter_by(examiner_id=examiner.examiner_id, exam_id=exam.exam_id).first()
        if existing_assignment:
            flash("This examination is already assigned to this examiner!")
        else:
            assignment = ExaminerAssignment(examiner_id=examiner.examiner_id, exam_id=exam.exam_id)
            db.session.add(assignment)
            db.session.commit()
            flash("Examination assigned successfully!")
        return redirect(url_for("assign_examiners"))
    assignments = ExaminerAssignment.query.all()
    return render_template("admin/assign_examiners.html", examiners=examiners, exams=exams, assignments=assignments)

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)
