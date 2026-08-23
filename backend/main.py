from subjects_master import SUBJECTS
from report import router as report_router

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from pydantic import BaseModel

import shutil
import os
import smtplib
from email.message import EmailMessage
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(__file__), ".env"))

SMTP_EMAIL = os.getenv("SMTP_EMAIL")
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD")

from parser import parse_pdf
from database import SessionLocal, engine, Base

from models import (
    User,
    Student,
    SemesterResult,
    Subject,
    Attendance,
    AssignedSubject,
    ArrearHistory,
    SubjectAttendance,
    PasswordResetCode
)

from datetime import date, datetime, timedelta
from typing import Optional, List

from cgpa import (
    get_grade_point,
    get_credit,
    calculate_gpa,
    calculate_arrear_gpa,
    calculate_cgpa
)


app = FastAPI()


# ==========================================================
# CORS
# ==========================================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "https://csbs-five.vercel.app",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ==========================================================
# DATABASE
# ==========================================================

Base.metadata.create_all(bind=engine)

app.include_router(report_router)


# ==========================================================
# REQUEST MODELS
# ==========================================================

class SignupRequest(BaseModel):
    username: str
    email: str
    password: str
    role: str

    register_number: Optional[str] = None
    faculty_id: Optional[str] = None

    department: Optional[str] = None
    batch: Optional[str] = None
    gender: Optional[str] = None


class LoginRequest(BaseModel):
    password: str
    role: str

    register_number: Optional[str] = None
    faculty_id: Optional[str] = None

class ForgotPasswordRequest(BaseModel):
    email: str


class StudentUpdate(BaseModel):
    student_name: str
    department: str
    batch: str
    section: str
    gender: str


class AttendanceCreate(BaseModel):
    student_id: int
    attendance_date: date
    status: str
    marked_by: str


class AssignedSubjectCreate(BaseModel):
    batch: str
    semester: int
    subject_code: str
    subject_name: str


# ==========================================================
# SUBJECT ATTENDANCE REQUEST MODELS
# ==========================================================

class SubjectAttendanceCreate(BaseModel):
    student_id: int
    assigned_subject_id: int
    attendance_date: date
    status: str
    marked_by: str


class SubjectAttendanceItem(BaseModel):
    student_id: int
    status: str


class SubjectAttendanceBulkCreate(BaseModel):
    assigned_subject_id: int
    attendance_date: date
    marked_by: str
    attendance: List[SubjectAttendanceItem]


# ==========================================================
# SIGNUP
# ==========================================================

@app.post("/signup")
def signup(user: SignupRequest):

    db = SessionLocal()

    try:

        # -----------------------------
        # Student Signup
        # -----------------------------

        if user.role == "student":

            if not user.register_number:
                raise HTTPException(
                    status_code=400,
                    detail="Register Number is required."
                )

            if not user.batch:
                raise HTTPException(
                    status_code=400,
                    detail="Academic Batch is required."
                )

            if not user.gender:
                raise HTTPException(
                    status_code=400,
                    detail="Gender is required."
                )

            if not user.email:
                raise HTTPException(
                    status_code=400,
                    detail="Email is required."
                )

            # Student Department is automatically CSBS
            department = "CSBS"

            existing_student = db.query(Student).filter(
                Student.register_number == user.register_number
            ).first()

            if existing_student:
                raise HTTPException(
                    status_code=400,
                    detail="Student already registered."
                )

        # -----------------------------
        # Faculty Signup
        # -----------------------------

        elif user.role == "staff":

            if not user.faculty_id:
                raise HTTPException(
                    status_code=400,
                    detail="Faculty ID is required."
                )

            if not user.department:
                raise HTTPException(
                    status_code=400,
                    detail="Department is required."
                )

            if not user.email:
                raise HTTPException(
                    status_code=400,
                    detail="Email is required."
                )

            department = user.department
            batch = None
            gender = None

            existing_staff = db.query(User).filter(
                User.faculty_id == user.faculty_id
            ).first()

            if existing_staff:
                raise HTTPException(
                    status_code=400,
                    detail="Faculty ID already exists."
                )

        else:

            raise HTTPException(
                status_code=400,
                detail="Invalid role."
            )

        # -----------------------------
        # Email already exists?
        # -----------------------------

        existing_email = db.query(User).filter(
            User.email == user.email
        ).first()

        if existing_email:
            raise HTTPException(
                status_code=400,
                detail="Email already registered."
            )

        # -----------------------------
        # Save User
        # -----------------------------

        new_user = User(
            username=user.username,
            email=user.email,
            register_number=user.register_number,
            faculty_id=user.faculty_id,
            department=department,
            password=user.password,
            role=user.role,
            batch=user.batch if user.role == "student" else None,
            section=None,
            gender=user.gender if user.role == "student" else None
        )

        db.add(new_user)
        db.commit()
        db.refresh(new_user)

        # -----------------------------
        # Student Table
        # -----------------------------

        if user.role == "student":

            new_student = Student(
                register_number=user.register_number,
                student_name=user.username,
                department="CSBS",
                batch=user.batch,
                section=None,
                gender=user.gender,
                current_semester=0,
                current_cgpa=0.0
            )

            db.add(new_student)
            db.commit()

        return {
            "message": "Signup Successful"
        }

    except HTTPException as e:

        db.rollback()
        raise e

    except Exception as e:

        db.rollback()

        print("SIGNUP ERROR :", e)

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )

    finally:

        db.close()

# ==========================================================
# FORGOT PASSWORD
# ==========================================================

@app.post("/forgot-password")
def forgot_password(request: ForgotPasswordRequest):

    db = SessionLocal()

    try:

        # Check whether email exists
        user = db.query(User).filter(
            User.email == request.email
        ).first()

        if not user:
            raise HTTPException(
                status_code=404,
                detail="No account found with this email address."
            )

        # Generate 6-digit OTP
        import random

        code = str(random.randint(100000, 999999))

        # OTP expires after 10 minutes
        expires_at = datetime.utcnow() + timedelta(minutes=10)

        # Remove previous OTPs for this email
        db.query(PasswordResetCode).filter(
            PasswordResetCode.email == request.email
        ).delete()

        # Save new OTP
        reset_code = PasswordResetCode(
            email=request.email,
            code=code,
            expires_at=expires_at,
            verified=0
        )

        db.add(reset_code)
        db.commit()

        message = EmailMessage()
        message["Subject"] = "CGPA System - Password Reset Verification Code"
        message["From"] = SMTP_EMAIL
        message["To"] = request.email

        message.set_content(
            f"""
        Hello,

        Your CSBS portal password reset verification code is:

        {code}

        This code will expire in 10 minutes.

        If you did not request a password reset, please ignore this email.

        Regards,
        CSBS Portal
            """
        )

        with smtplib.SMTP("smtp.gmail.com", 587) as server:
            server.starttls()
            server.login(SMTP_EMAIL, SMTP_PASSWORD)
            server.send_message(message)

        return {
            "message": "Verification code sent to your email."
        }

    except HTTPException:
        db.rollback()
        raise

    except Exception as e:

        db.rollback()

        print("FORGOT PASSWORD ERROR:", e)

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )

    finally:
        db.close()

# ==========================================================
# VERIFY PASSWORD RESET CODE
# ==========================================================

class VerifyCodeRequest(BaseModel):
    email: str
    code: str


@app.post("/verify-reset-code")
def verify_reset_code(request: VerifyCodeRequest):

    db = SessionLocal()

    try:

        reset_code = db.query(PasswordResetCode).filter(
            PasswordResetCode.email == request.email,
            PasswordResetCode.code == request.code
        ).first()

        if not reset_code:
            raise HTTPException(
                status_code=400,
                detail="Invalid verification code."
            )

        # Check whether OTP has expired
        if datetime.utcnow() > reset_code.expires_at:
            raise HTTPException(
                status_code=400,
                detail="Verification code has expired."
            )

        # Mark OTP as verified
        reset_code.verified = 1

        db.commit()

        return {
            "message": "Verification code verified successfully."
        }

    except HTTPException:
        db.rollback()
        raise

    except Exception as e:

        db.rollback()

        print("VERIFY CODE ERROR:", e)

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )

    finally:
        db.close()

# ==========================================================
# RESET PASSWORD
# ==========================================================

class ResetPasswordRequest(BaseModel):
    email: str
    new_password: str


@app.post("/reset-password")
def reset_password(request: ResetPasswordRequest):

    db = SessionLocal()

    try:

        # Find the verified OTP for this email
        reset_code = db.query(PasswordResetCode).filter(
            PasswordResetCode.email == request.email,
            PasswordResetCode.verified == 1
        ).first()

        if not reset_code:
            raise HTTPException(
                status_code=400,
                detail="Please verify your email first."
            )

        # Find the user
        user = db.query(User).filter(
            User.email == request.email
        ).first()

        if not user:
            raise HTTPException(
                status_code=404,
                detail="User account not found."
            )

        # Update password
        user.password = request.new_password

        # Remove the used reset code
        db.delete(reset_code)

        db.commit()

        return {
            "message": "Password reset successfully."
        }

    except HTTPException:
        db.rollback()
        raise

    except Exception as e:

        db.rollback()

        print("RESET PASSWORD ERROR:", e)

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )

    finally:
        db.close()

# ==========================================================
# LOGIN
# ==========================================================

@app.post("/login")
def login(login: LoginRequest):

    db = SessionLocal()

    try:

        # -----------------------------
        # Student Login
        # -----------------------------

        if login.role == "student":

            if not login.register_number:
                raise HTTPException(
                    status_code=400,
                    detail="Register Number is required."
                )

            user = db.query(User).filter(
                User.register_number == login.register_number,
                User.password == login.password,
                User.role == "student"
            ).first()

        # -----------------------------
        # Faculty Login
        # -----------------------------

        elif login.role == "staff":

            if not login.faculty_id:
                raise HTTPException(
                    status_code=400,
                    detail="Faculty ID is required."
                )

            user = db.query(User).filter(
                User.faculty_id == login.faculty_id,
                User.password == login.password,
                User.role == "staff"
            ).first()

        else:

            raise HTTPException(
                status_code=400,
                detail="Invalid role."
            )

        # -----------------------------
        # Invalid Login
        # -----------------------------

        if not user:
            raise HTTPException(
                status_code=401,
                detail="Invalid login credentials."
            )

        return {
            "username": user.username,
            "role": user.role,
            "register_number": user.register_number,
            "faculty_id": user.faculty_id
        }

    finally:

        db.close()


# ==========================================================
# UPLOAD PDF
# ==========================================================

@app.post("/upload-pdf")
async def upload_pdf(file: UploadFile = File(...)):

    os.makedirs("uploads", exist_ok=True)

    file_path = f"uploads/{file.filename}"

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    data = parse_pdf(file_path)

    if "error" in data:

        raise HTTPException(
            status_code=400,
            detail=data["message"]
        )

    db = SessionLocal()

    try:

        student = db.query(Student).filter(
            Student.register_number == data["register_number"]
        ).first()

        if not student:

            raise HTTPException(
                status_code=404,
                detail="Student not found"
            )

        # ----------------------------------
        # Add Credits & Grade Points
        # ----------------------------------

        for subject in data["subjects"]:

            subject["credit"] = get_credit(
                subject["code"]
            )

            subject["grade_point"] = get_grade_point(
                subject["grade"]
            )

        uploaded_semesters = data["semesters_found"]

        for sem_no in uploaded_semesters:

            semester_subjects = [

                s for s in data["subjects"]

                if s["semester"] == sem_no

            ]

            semester = db.query(
                SemesterResult
            ).filter(

                SemesterResult.student_id == student.id,
                SemesterResult.semester == sem_no

            ).first()

            # ==================================
            # EXISTING SEMESTER
            # ==================================

            if semester:

                print(
                    f"\nChecking Semester {sem_no} for arrears..."
                )

                print("CURRENT sem_no =", sem_no)

                cleared_subjects = []

                for uploaded in semester_subjects:

                    db_subject = db.query(
                        Subject
                    ).filter(

                        Subject.semester_result_id == semester.id,
                        Subject.subject_code == uploaded["code"]

                    ).first()

                    print("--------------------------------")
                    print(
                        "DB SUBJECT :",
                        db_subject.subject_code
                        if db_subject
                        else "NOT FOUND"
                    )
                    print("UPLOADED   :", uploaded["code"])
                    print("--------------------------------")

                    if not db_subject:

                        print(
                            "NOT FOUND IN DATABASE:",
                            uploaded["code"]
                        )

                        continue

                    old_grade = db_subject.grade.upper()
                    new_grade = uploaded["grade"].upper()

                    print("===================================")
                    print("CODE      :", uploaded["code"])
                    print("OLD GRADE :", old_grade)
                    print("NEW GRADE :", new_grade)
                    print("===================================")

                    # Arrear Cleared

                    if (
                        old_grade in ["RA", "U"]
                        and new_grade not in ["RA", "U"]
                    ):

                        print(
                            "ARREAR CLEARED :",
                            db_subject.subject_code,
                            old_grade,
                            "->",
                            new_grade
                        )

                        db_subject.grade = new_grade

                        db_subject.grade_point = uploaded[
                            "grade_point"
                        ]

                        cleared_subjects.append({

                            "semester": uploaded["semester"],

                            "code": db_subject.subject_code,

                            "name": db_subject.subject_name,

                            "credit": db_subject.credit,

                            "grade": new_grade,

                            "grade_point": uploaded[
                                "grade_point"
                            ]

                        })

                db.commit()

                # ----------------------------------
                # Recalculate Semester SGPA
                # ----------------------------------

                semester_subjects_db = db.query(
                    Subject
                ).filter(
                    Subject.semester_result_id == semester.id
                ).all()

                recalculate_subjects = []

                for sub in semester_subjects_db:

                    recalculate_subjects.append({

                        "code": sub.subject_code,

                        "grade": sub.grade,

                        "credit": sub.credit,

                        "grade_point": sub.grade_point

                    })

                semester.sgpa = calculate_gpa(
                    recalculate_subjects
                )

                print(
                    f"UPDATED SEM {sem_no} SGPA =",
                    semester.sgpa
                )

                # ----------------------------------
                # Calculate Arrear GPA
                # ----------------------------------

                arrear_gpa = 0

                if len(cleared_subjects) > 0:

                    arrear_gpa = calculate_arrear_gpa(
                        cleared_subjects
                    )

                    print(
                        "ARREAR GPA =",
                        arrear_gpa
                    )

                    # ----------------------------------
                    # Save Arrear History
                    # ----------------------------------

                    for subject in cleared_subjects:

                        print(
                            "Saving with cleared_in_semester =",
                            sem_no
                        )

                        existing_history = db.query(
                            ArrearHistory
                        ).filter(

                            ArrearHistory.student_id == student.id,

                            ArrearHistory.subject_code ==
                            subject["code"]

                        ).first()

                        if existing_history:

                            print(
                                "History already exists:",
                                subject["code"]
                            )

                            continue

                        history = ArrearHistory(

                            student_id=student.id,

                            semester=subject["semester"],

                            subject_code=subject["code"],

                            subject_name=subject["name"],

                            old_grade="RA",

                            new_grade=subject["grade"],

                            credit=subject["credit"],

                            grade_point=subject["grade_point"],

                            arrear_gpa=arrear_gpa,

                            cleared_in_semester=sem_no

                        )

                        db.add(history)

                    db.commit()

            # ==================================
            # NEW SEMESTER
            # ==================================

            else:

                semester = SemesterResult(

                    student_id=student.id,

                    semester=sem_no,

                    result_pdf=file.filename

                )

                db.add(semester)

                db.commit()

                db.refresh(semester)

                for subject in semester_subjects:

                    db.add(

                        Subject(

                            semester_result_id=semester.id,

                            subject_code=subject["code"],

                            subject_name=subject["name"],

                            grade=subject["grade"],

                            credit=subject["credit"],

                            grade_point=subject["grade_point"]

                        )

                    )

                db.commit()

                subjects = db.query(
                    Subject
                ).filter(
                    Subject.semester_result_id == semester.id
                ).all()

                calc = []

                for sub in subjects:

                    calc.append({

                        "code": sub.subject_code,

                        "grade": sub.grade,

                        "credit": sub.credit,

                        "grade_point": sub.grade_point

                    })

                semester.sgpa = calculate_gpa(calc)

                db.commit()

        # ==================================
        # UPDATE STUDENT CGPA
        # ==================================

        all_semesters = db.query(
            SemesterResult
        ).filter(
            SemesterResult.student_id == student.id
        ).all()

        student.current_semester = max(
            s.semester for s in all_semesters
        )

        student.current_cgpa = calculate_cgpa(
            all_semesters
        )

        db.commit()

        return {

            "message": "Result processed successfully",

            "current_cgpa": float(
                student.current_cgpa
            )

        }

    except HTTPException:

        db.rollback()
        raise

    except Exception as e:

        db.rollback()

        print(
            "UPLOAD ERROR:",
            e
        )

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )

    finally:

        db.close()


# ==========================================================
# ARREAR HISTORY
# ==========================================================

@app.get("/student/{student_id}/arrear-history")
def get_arrear_history(student_id: int):

    db = SessionLocal()

    try:

        history = (
            db.query(ArrearHistory)
            .filter(
                ArrearHistory.student_id == student_id
            )
            .order_by(ArrearHistory.id)
            .all()
        )

        history = [
            h for h in history
            if h.old_grade != h.new_grade
        ]

        current_backlogs = (
            db.query(Subject)
            .join(SemesterResult)
            .filter(
                SemesterResult.student_id == student_id,
                Subject.grade.in_(
                    ["RA", "U", "F", "FAIL"]
                )
            )
            .all()
        )

        current_codes = {
            sub.subject_code
            for sub in current_backlogs
        }

        return [

            {
                "id": h.id,

                "semester": h.semester,

                "subject_code": h.subject_code,

                "subject_name": h.subject_name,

                "old_grade": h.old_grade,

                "new_grade": h.new_grade,

                "credit": h.credit,

                "grade_point": float(h.grade_point),

                "arrear_gpa": float(h.arrear_gpa),

                "cleared_in_semester":
                    h.cleared_in_semester,

                "is_current_backlog":
                    h.subject_code in current_codes

            }

            for h in history

        ]

    finally:

        db.close()


# ==========================================================
# GET ALL STUDENTS
# ==========================================================

@app.get("/students")
def get_students():

    db = SessionLocal()

    students = db.query(Student).all()

    db.close()

    return students


# ==========================================================
# GET SINGLE STUDENT
# ==========================================================

@app.get("/student/{student_id}")
def get_student(student_id: int):

    db = SessionLocal()

    student = db.query(Student).filter(
        Student.id == student_id
    ).first()

    if not student:

        db.close()

        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    result = {

        "id": student.id,

        "register_number":
            student.register_number,

        "student_name":
            student.student_name,

        "department":
            student.department,

        "batch":
            student.batch,

        "section":
            student.section,

        "current_semester":
            student.current_semester,

        "current_cgpa":
            float(student.current_cgpa)
            if student.current_cgpa is not None
            else 0.0,

        "semester_results": []

    }

    for semester in student.semester_results:

        sem = {

            "id": semester.id,

            "semester":
                semester.semester,

            "sgpa":
                float(semester.sgpa)
                if semester.sgpa is not None
                else 0.0,

            "result_pdf":
                semester.result_pdf,

            "subjects": []

        }

        for subject in semester.subjects:

            sem["subjects"].append({

                "subject_code":
                    subject.subject_code,

                "subject_name":
                    subject.subject_name,

                "grade":
                    subject.grade,

                "credit":
                    subject.credit

            })

        result["semester_results"].append(sem)

    db.close()

    return result


# ==========================================================
# DELETE SEMESTER
# ==========================================================

@app.delete("/semester/{semester_id}")
def delete_semester(semester_id: int):

    db = SessionLocal()

    all_semesters = db.query(
        SemesterResult
    ).all()

    print("All semester IDs:")

    for sem in all_semesters:

        print(
            sem.id,
            sem.semester,
            sem.student_id
        )

    semester = db.query(
        SemesterResult
    ).filter(
        SemesterResult.id == semester_id
    ).first()

    print(
        "Deleting semester id:",
        semester_id
    )

    print(
        "Found semester:",
        semester
    )

    if not semester:

        db.close()

        raise HTTPException(
            status_code=404,
            detail="Semester not found"
        )

    student = semester.student

    db.delete(semester)

    db.commit()

    remaining = db.query(
        SemesterResult
    ).filter(
        SemesterResult.student_id == student.id
    ).all()

    if remaining:

        student.current_semester = max(
            sem.semester
            for sem in remaining
        )

        student.current_cgpa = calculate_cgpa(
            remaining
        )

    else:

        student.current_semester = 0

        student.current_cgpa = 0

    db.commit()

    db.close()

    return {

        "message":
            "Semester deleted successfully"

    }


# ==========================================================
# UPDATE STUDENT
# ==========================================================

@app.put("/student/{student_id}")
def update_student(
    student_id: int,
    updated: StudentUpdate
):

    db = SessionLocal()

    student = db.query(Student).filter(
        Student.id == student_id
    ).first()

    if not student:

        db.close()

        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    student.student_name = updated.student_name
    student.department = updated.department
    student.batch = updated.batch
    student.section = updated.section
    student.gender = updated.gender

    db.commit()

    db.refresh(student)

    db.close()

    return {

        "message":
            "Student updated successfully"

    }


# ==========================================================
# DELETE STUDENT
# ==========================================================

@app.delete("/student/{student_id}")
def delete_student(student_id: int):

    db = SessionLocal()

    student = db.query(Student).filter(
        Student.id == student_id
    ).first()

    if not student:

        db.close()

        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    db.delete(student)

    db.commit()

    db.close()

    return {

        "message":
            "Student deleted successfully"

    }


# ==========================================================
# EXISTING ATTENDANCE
# DO NOT CHANGE
# ==========================================================

@app.post("/attendance")
def mark_attendance(
    attendance: AttendanceCreate
):

    db = SessionLocal()

    existing = db.query(Attendance).filter(
        Attendance.student_id ==
        attendance.student_id,

        Attendance.attendance_date ==
        attendance.attendance_date
    ).first()

    if existing:

        existing.status = attendance.status

        existing.marked_by = attendance.marked_by

        db.commit()

        db.refresh(existing)

        db.close()

        return {

            "message":
                "Attendance updated successfully"

        }

    new_attendance = Attendance(

        student_id=attendance.student_id,

        attendance_date=
            attendance.attendance_date,

        status=attendance.status,

        marked_by=attendance.marked_by

    )

    db.add(new_attendance)

    db.commit()

    db.refresh(new_attendance)

    db.close()

    return {

        "message":
            "Attendance marked successfully"

    }


# ==========================================================
# EXISTING ATTENDANCE - GET BY DATE
# DO NOT CHANGE
# ==========================================================

@app.get("/attendance")
def get_attendance(attendance_date: date):

    db = SessionLocal()

    attendance = db.query(
        Attendance
    ).filter(
        Attendance.attendance_date ==
        attendance_date
    ).all()

    result = []

    for item in attendance:

        student = db.query(
            Student
        ).filter(
            Student.id == item.student_id
        ).first()

        if not student:
            continue

        result.append({

            "student_id":
                student.id,

            "register_number":
                student.register_number,

            "student_name":
                student.student_name,

            "batch":
                student.batch,

            "section":
                student.section,

            "gender":
                student.gender,

            "status":
                item.status,

            "marked_by":
                item.marked_by

        })

    db.close()

    return result


# ==========================================================
# ASSIGNED SUBJECTS
# ==========================================================

# ------------------------------------------
# ADD SUBJECT
# ------------------------------------------

@app.post("/assigned-subjects")
def add_subject(
    subject: AssignedSubjectCreate
):

    db = SessionLocal()

    existing = db.query(
        AssignedSubject
    ).filter(

        AssignedSubject.batch ==
            subject.batch,

        AssignedSubject.semester ==
            subject.semester,

        AssignedSubject.subject_code ==
            subject.subject_code

    ).first()

    if existing:

        db.close()

        raise HTTPException(
            status_code=400,
            detail="Subject already exists."
        )

    new_subject = AssignedSubject(

        batch=subject.batch,

        semester=subject.semester,

        subject_code=subject.subject_code,

        subject_name=subject.subject_name

    )

    db.add(new_subject)

    db.commit()

    db.refresh(new_subject)

    db.close()

    return {

        "message":
            "Subject added successfully."

    }


# ------------------------------------------
# GET SUBJECTS BY BATCH + SEMESTER
# ------------------------------------------

@app.get("/assigned-subjects")
def get_assigned_subjects(
    batch: str,
    semester: int
):

    db = SessionLocal()

    subjects = db.query(
        AssignedSubject
    ).filter(

        AssignedSubject.batch == batch,

        AssignedSubject.semester == semester

    ).order_by(
        AssignedSubject.subject_code
    ).all()

    db.close()

    return subjects


# ------------------------------------------
# DELETE SUBJECT
# ------------------------------------------

@app.delete("/assigned-subjects/{subject_id}")
def delete_subject(subject_id: int):

    db = SessionLocal()

    try:

        # Find the subject
        subject = db.query(
            AssignedSubject
        ).filter(
            AssignedSubject.id == subject_id
        ).first()

        if not subject:
            raise HTTPException(
                status_code=404,
                detail="Subject not found."
            )

        # Delete attendance records
        # connected to this subject
        db.query(
            SubjectAttendance
        ).filter(
            SubjectAttendance.assigned_subject_id
            == subject_id
        ).delete(
            synchronize_session=False
        )

        # Delete the subject
        db.delete(subject)

        db.commit()

        return {
            "message":
                "Subject deleted successfully."
        }

    except HTTPException:
        db.rollback()
        raise

    except Exception as e:

        db.rollback()

        print(
            "DELETE SUBJECT ERROR:",
            str(e)
        )

        raise HTTPException(
            status_code=500,
            detail=f"Unable to delete subject: {str(e)}"
        )

    finally:
        db.close()


# ==========================================================
# SUBJECT ATTENDANCE
# ==========================================================

# ==========================================================
# 1. SAVE / UPDATE SINGLE SUBJECT ATTENDANCE
# Existing API preserved
# ==========================================================

@app.post("/subject-attendance")
def mark_subject_attendance(
    attendance: SubjectAttendanceCreate
):

    # ------------------------------------------
    # Validate status
    # ------------------------------------------

    allowed_statuses = {
        "Present",
        "Absent",
        "OD"
    }

    if attendance.status not in allowed_statuses:

        raise HTTPException(
            status_code=400,
            detail=(
                "Invalid attendance status. "
                "Use Present, Absent, or OD."
            )
        )

    db = SessionLocal()

    try:

        # ------------------------------------------
        # Check student
        # ------------------------------------------

        student = db.query(
            Student
        ).filter(
            Student.id == attendance.student_id
        ).first()

        if not student:

            raise HTTPException(
                status_code=404,
                detail="Student not found."
            )

        # ------------------------------------------
        # Check assigned subject
        # ------------------------------------------

        assigned_subject = db.query(
            AssignedSubject
        ).filter(
            AssignedSubject.id ==
                attendance.assigned_subject_id
        ).first()

        if not assigned_subject:

            raise HTTPException(
                status_code=404,
                detail="Assigned subject not found."
            )

        # ------------------------------------------
        # Check existing record
        # ------------------------------------------

        existing = db.query(
            SubjectAttendance
        ).filter(

            SubjectAttendance.student_id ==
                attendance.student_id,

            SubjectAttendance.assigned_subject_id ==
                attendance.assigned_subject_id,

            SubjectAttendance.attendance_date ==
                attendance.attendance_date

        ).first()

        # ------------------------------------------
        # UPDATE
        # ------------------------------------------

        if existing:

            existing.status = attendance.status

            existing.marked_by = attendance.marked_by

            db.commit()

            db.refresh(existing)

            return {

                "message":
                    "Subject attendance updated successfully.",

                "id":
                    existing.id

            }

        # ------------------------------------------
        # CREATE
        # ------------------------------------------

        new_attendance = SubjectAttendance(

            student_id=
                attendance.student_id,

            assigned_subject_id=
                attendance.assigned_subject_id,

            attendance_date=
                attendance.attendance_date,

            status=
                attendance.status,

            marked_by=
                attendance.marked_by

        )

        db.add(new_attendance)

        db.commit()

        db.refresh(new_attendance)

        return {

            "message":
                "Subject attendance saved successfully.",

            "id":
                new_attendance.id

        }

    except HTTPException:

        db.rollback()

        raise

    except Exception as e:

        db.rollback()

        print(
            "SUBJECT ATTENDANCE ERROR:",
            e
        )

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )

    finally:

        db.close()


# ==========================================================
# 2. GET STUDENTS FOR SELECTED SUBJECT
# ==========================================================

@app.get("/subject-attendance/students")
def get_subject_attendance_students(
    assigned_subject_id: int,
    section: Optional[str] = None
):

    db = SessionLocal()

    try:

        # ------------------------------------------
        # Find assigned subject
        # ------------------------------------------

        assigned_subject = db.query(
            AssignedSubject
        ).filter(
            AssignedSubject.id ==
                assigned_subject_id
        ).first()

        if not assigned_subject:

            raise HTTPException(
                status_code=404,
                detail="Assigned subject not found."
            )

        # ------------------------------------------
        # Get students belonging to subject batch
        # ------------------------------------------

        query = db.query(Student).filter(
            Student.batch ==
                assigned_subject.batch
        )

        # ------------------------------------------
        # Optional section filter
        # ------------------------------------------

        if section:

            query = query.filter(
                Student.section == section
            )

        students = query.order_by(
            Student.register_number
        ).all()

        return [

            {

                "id":
                    student.id,

                "student_id":
                    student.id,

                "register_number":
                    student.register_number,

                "student_name":
                    student.student_name,

                "department":
                    student.department,

                "batch":
                    student.batch,

                "section":
                    student.section,

                "gender":
                    student.gender

            }

            for student in students

        ]

    finally:

        db.close()


# ==========================================================
# 3. GET SUBJECT ATTENDANCE BY SUBJECT + DATE
# ==========================================================

@app.get("/subject-attendance")
def get_subject_attendance(
    assigned_subject_id: int,
    attendance_date: date,
    section: Optional[str] = None
):

    db = SessionLocal()

    try:

        # ------------------------------------------
        # Find subject
        # ------------------------------------------

        assigned_subject = db.query(
            AssignedSubject
        ).filter(
            AssignedSubject.id ==
                assigned_subject_id
        ).first()

        if not assigned_subject:

            raise HTTPException(
                status_code=404,
                detail="Assigned subject not found."
            )

        # ------------------------------------------
        # Get students
        # ------------------------------------------

        student_query = db.query(
            Student
        ).filter(
            Student.batch ==
                assigned_subject.batch
        )

        if section:

            student_query = student_query.filter(
                Student.section == section
            )

        students = student_query.order_by(
            Student.register_number
        ).all()

        # ------------------------------------------
        # Get existing attendance
        # ------------------------------------------

        attendance_records = db.query(
            SubjectAttendance
        ).filter(

            SubjectAttendance.assigned_subject_id ==
                assigned_subject_id,

            SubjectAttendance.attendance_date ==
                attendance_date

        ).all()

        attendance_map = {

            record.student_id:
                record

            for record in attendance_records

        }

        # ------------------------------------------
        # Build response
        # ------------------------------------------

        result = []

        for student in students:

            record = attendance_map.get(
                student.id
            )

            result.append({

                "student_id":
                    student.id,

                "register_number":
                    student.register_number,

                "student_name":
                    student.student_name,

                "department":
                    student.department,

                "batch":
                    student.batch,

                "section":
                    student.section,

                "gender":
                    student.gender,

                "status":
                    record.status
                    if record
                    else None,

                "marked_by":
                    record.marked_by
                    if record
                    else None,

                "attendance_id":
                    record.id
                    if record
                    else None

            })

        return {

            "assigned_subject_id":
                assigned_subject.id,

            "subject_code":
                assigned_subject.subject_code,

            "subject_name":
                assigned_subject.subject_name,

            "batch":
                assigned_subject.batch,

            "semester":
                assigned_subject.semester,

            "attendance_date":
                attendance_date,

            "students":
                result

        }

    finally:

        db.close()


# ==========================================================
# 4. SAVE ALL STUDENTS AT ONCE
# ==========================================================

@app.post("/subject-attendance/bulk")
def save_subject_attendance_bulk(
    data: SubjectAttendanceBulkCreate
):

    allowed_statuses = {
        "Present",
        "Absent",
        "OD"
    }

    # ------------------------------------------
    # Validate subject
    # ------------------------------------------

    db = SessionLocal()

    try:

        assigned_subject = db.query(
            AssignedSubject
        ).filter(
            AssignedSubject.id ==
                data.assigned_subject_id
        ).first()

        if not assigned_subject:

            raise HTTPException(
                status_code=404,
                detail="Assigned subject not found."
            )

        # ------------------------------------------
        # Validate attendance list
        # ------------------------------------------

        if not data.attendance:

            raise HTTPException(
                status_code=400,
                detail="Attendance list cannot be empty."
            )

        saved_count = 0
        updated_count = 0

        # ------------------------------------------
        # Process every student
        # ------------------------------------------

        for item in data.attendance:

            if item.status not in allowed_statuses:

                raise HTTPException(
                    status_code=400,
                    detail=(
                        f"Invalid status for student "
                        f"{item.student_id}. "
                        f"Use Present, Absent, or OD."
                    )
                )

            # --------------------------------------
            # Check student
            # --------------------------------------

            student = db.query(
                Student
            ).filter(
                Student.id == item.student_id
            ).first()

            if not student:

                raise HTTPException(
                    status_code=404,
                    detail=(
                        f"Student {item.student_id} "
                        f"not found."
                    )
                )

            # --------------------------------------
            # Ensure student belongs to subject batch
            # --------------------------------------

            if student.batch != assigned_subject.batch:

                raise HTTPException(
                    status_code=400,
                    detail=(
                        f"Student {student.register_number} "
                        f"does not belong to the subject batch."
                    )
                )

            # --------------------------------------
            # Find existing attendance
            # --------------------------------------

            existing = db.query(
                SubjectAttendance
            ).filter(

                SubjectAttendance.student_id ==
                    item.student_id,

                SubjectAttendance.assigned_subject_id ==
                    data.assigned_subject_id,

                SubjectAttendance.attendance_date ==
                    data.attendance_date

            ).first()

            # --------------------------------------
            # UPDATE
            # --------------------------------------

            if existing:

                existing.status = item.status

                existing.marked_by = data.marked_by

                updated_count += 1

            # --------------------------------------
            # CREATE
            # --------------------------------------

            else:

                new_attendance = SubjectAttendance(

                    student_id =
                        item.student_id,

                    assigned_subject_id =
                        data.assigned_subject_id,

                    attendance_date =
                        data.attendance_date,

                    status =
                        item.status,

                    marked_by =
                        data.marked_by

                )

                db.add(new_attendance)

                saved_count += 1

        db.commit()

        return {

            "message":
                "Subject attendance saved successfully.",

            "assigned_subject_id":
                data.assigned_subject_id,

            "attendance_date":
                data.attendance_date,

            "saved_count":
                saved_count,

            "updated_count":
                updated_count,

            "total":
                saved_count + updated_count

        }

    except HTTPException:

        db.rollback()

        raise

    except Exception as e:

        db.rollback()

        print(
            "BULK SUBJECT ATTENDANCE ERROR:",
            e
        )

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )

    finally:

        db.close()


# ==========================================================
# 5. GET ALL ASSIGNED SUBJECTS
# ==========================================================

@app.get("/assigned-subjects/all")
def get_all_assigned_subjects():

    db = SessionLocal()

    try:

        subjects = (
            db.query(AssignedSubject)
            .order_by(
                AssignedSubject.subject_code
            )
            .all()
        )

        return subjects

    finally:

        db.close()


# ==========================================================
# SUBJECT MASTER
# ==========================================================

@app.get("/subjects/{semester}")
def get_master_subjects(semester: int):

    if semester not in SUBJECTS:

        return []

    return SUBJECTS[semester]