from getpass import getpass
from app import app, db
from models import User 
from werkzeug.security import generate_password_hash

with app.app_context():
    username = input("Enter admin username: ")
    email = input("Enter admin email: ")

    password = getpass("Enter admin password: ")
    confirm_password = getpass("Confirm admin password: ")

    if password != confirm_password:
        print("Passwords do not match!")
    elif User.query.filter_by(role="admin").first():
        print("An admin account already exists!")
    else:
        admin = User(username = username, email = email, password_hash = generate_password_hash(password), role="admin", is_active=True)
        db.session.add(admin)
        db.session.commit()

        print("Admin account created successfully!")
