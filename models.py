from extensions import db
from flask_login import UserMixin

class User(UserMixin, db.Model):
    user_id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False)
    is_active = db.Column(db.Boolean, default=True)

    def get_id(self):
        return str(self.user_id)

class Course(db.Model):
    course_id = db.Column(db.Integer, primary_key=True)
    course_code = db.Column(db.String(20), unique=True, nullable=False)
    course_name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    is_active = db.Column(db.Boolean, default=True)

class Examination(db.Model):
    exam_id = db.Column(db.Integer, primary_key=True)
    exam_name = db.Column(db.String(100), nullable=False)
    course_id = db.Column(db.Integer, db.ForeignKey("course.course_id"), nullable=False)
    description = db.Column(db.Text)
    duration = db.Column(db.Integer, nullable=False)
    is_active = db.Column(db.Boolean, default=True)

class Examiner(db.Model):
    examiner_id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.user_id"), nullable=False, unique=True)
    full_name = db.Column(db.String(100), nullable=False)
    qualification = db.Column(db.String(150))
    experience = db.Column(db.Integer)
    is_approved = db.Column(db.Boolean, default=False)
    is_rejected = db.Column(db.Boolean, default=False)
    user = db.relationship("User")

class ExaminerAssignment(db.Model):
    assignment_id = db.Column(db.Integer, primary_key=True)
    examiner_id = db.Column(db.Integer, db.ForeignKey("examiner.examiner_id"), nullable=False)
    exam_id = db.Column(db.Integer, db.ForeignKey("examination.exam_id"), nullable=False)
    _table_args_ = (db.UniqueConstraint("examiner.id", "exam_id", name="unique_examiner_assignment"),)

    examiner = db.relationship("Examiner")
    exam = db.relationship("Examination")