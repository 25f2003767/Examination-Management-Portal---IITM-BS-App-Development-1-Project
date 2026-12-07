
from flask import Flask, render_template, request, redirect, url_for, flash
from extensions import db
import models
from models import User, Course, Examination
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

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)
