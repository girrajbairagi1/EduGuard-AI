
import secrets
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from pwdlib import PasswordHash

from backend.database import SessionLocal
from backend.models.student import Student
from backend.models.user import User

password_hasher = PasswordHash.recommended()


def create_accounts():
    db: Session = SessionLocal()

    created = 0
    skipped = 0
    failed = 0

    try:
        students = db.query(Student).order_by(Student.id).all()

        for student in students:
            try:
                if student.user_id is not None:
                    skipped += 1
                    continue

                email = (student.email or "").strip().lower()

                if not email:
                    print(f"Skipped student ID {student.id}: missing email")
                    skipped += 1
                    continue

                existing_user = db.query(User).filter(
                    User.email == email
                ).first()

                if existing_user:
                    print(f"Skipped {student.student_id}: email already exists")
                    skipped += 1
                    continue

                temporary_password = secrets.token_urlsafe(18)

                user = User(
                    name=student.name.strip(),
                    email=email,
                    hashed_password=password_hasher.hash(temporary_password),
                    role="student",
                    is_active=False
                )

                db.add(user)
                db.flush()

                student.user_id = user.id

                db.commit()
                created += 1

            except IntegrityError:
                db.rollback()
                failed += 1
                print(f"Failed: student ID {student.id}")

            except Exception as error:
                db.rollback()
                failed += 1
                print(f"Error for student ID {student.id}: {error}")

        print("\n===== BULK ACCOUNT REPORT =====")
        print("Total students:", len(students))
        print("Accounts created:", created)
        print("Already linked/skipped:", skipped)
        print("Failed:", failed)
        print("New accounts are inactive until individually activated.")

    finally:
        db.close()


if __name__ == "__main__":
    create_accounts()
