
from getpass import getpass

from backend.database import SessionLocal
from backend.models.user import User
from pwdlib import PasswordHash


password_hash = PasswordHash.recommended()


def create_admin():
    db = SessionLocal()

    try:
        print("\n===== EDUGUARD AI ADMIN SETUP =====")

        name = input("Admin name: ").strip()
        email = input("Admin email: ").strip().lower()
        password = getpass("Create password: ")
        confirm_password = getpass("Confirm password: ")

        if not name or not email:
            print("Name and email are required.")
            return

        if len(password) < 12:
            print("Password must contain at least 12 characters.")
            return

        if password != confirm_password:
            print("Passwords do not match.")
            return

        existing = db.query(User).filter(User.email == email).first()

        if existing:
            print("An account with this email already exists.")
            return

        admin = User(
            name=name,
            email=email,
            hashed_password=password_hash.hash(password),
            role="admin",
            is_active=True
        )

        db.add(admin)
        db.commit()

        print("\nAdmin account created successfully!")
        print("Email:", email)
        print("Role: admin")

    except Exception as error:
        db.rollback()
        print("Admin creation failed:", str(error))

    finally:
        db.close()


if __name__ == "__main__":
    create_admin()
