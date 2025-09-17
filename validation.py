import re
from fastapi import HTTPException, status

# -----------------------------
# Basic Validations
# -----------------------------

def validate_passwords(password: str, confirm_password: str):
    """Check if both passwords match"""
    if password != confirm_password:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Passwords do not match!"
        )
    return True

def validate_email(email: str):
    """Simple email regex validation"""
    email_regex = r"^[\w\.-]+@[\w\.-]+\.\w+$"
    if not re.match(email_regex, email):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid email format!"
        )
    return True

def validate_password_strength(password: str):
    """
    Basic password strength check:
    - At least 8 characters
    - At least one uppercase letter
    - At least one lowercase letter
    - At least one number
    """
    if len(password) < 8:
        raise HTTPException(status_code=400, detail="Password must be at least 8 characters long")

    if not re.search(r"[A-Z]", password):
        raise HTTPException(status_code=400, detail="Password must contain at least one uppercase letter")

    if not re.search(r"[a-z]", password):
        raise HTTPException(status_code=400, detail="Password must contain at least one lowercase letter")

    if not re.search(r"[0-9]", password):
        raise HTTPException(status_code=400, detail="Password must contain at least one digit")

    return True


# -----------------------------
# OTP Validation
# -----------------------------

def validate_otp_input(email: str, code: str):
    """Check if OTP input is valid"""
    if not email or not code:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email and OTP code are required"
        )
    if not code.isdigit() or len(code) != 6:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="OTP must be a 6-digit number"
        )
    return True

####### main.py file########
# from validation import validate_passwords, validate_email, validate_password_strength, validate_otp_input

# @app.post("/register")
# async def admin_register(username: str = Form(...), password: str = Form(...), confirm_password: str = Form(...), email: str = Form(...)):
#     validate_passwords(password, confirm_password)
#     validate_email(email)
#     validate_password_strength(password)
#     # baki ka DB logic...


####### Aur OTP verify mein:######
# @app.post("/verify-otp/")
# def verify_otp(email: str = Form(...), code: str = Form(...)):
#     validate_otp_input(email, code)
#     # baki ka OTP logic...