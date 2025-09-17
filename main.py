from fastapi import FastAPI, Form, Request, Response, Depends, HTTPException, status
from fastapi.responses import HTMLResponse, RedirectResponse, JSONResponse, FileResponse
from jose import JWTError, jwt
from datetime import datetime, timedelta
from email.mime.text import MIMEText
import pymysql
import smtplib, random


# -----------------------------
# Database Connection
# -----------------------------
def database():
    """
    Establish a database connection to MySQL.
    Returns a pymysql connection object.
    """
    return pymysql.connect(
        host="localhost",
        user="root",
        password="root",
        database="fastapi_crud"
    )

# -----------------------------
# JWT Configuration
# -----------------------------
SECRET_KEY = "supersecretkey123"          # Secret key for JWT signing
ALGORITHM = "HS256"                       # JWT algorithm
ACCESS_TOKEN_EXPIRE_MINUTES = 30          # Token validity

def create_access_token(data: dict, expires_delta: timedelta | None = None):
    """
    Create a new JWT access token with expiry.
    """
    to_encode = data.copy()
    expire = datetime.utcnow() + (expires_delta or timedelta(minutes=15))
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

def get_current_user(request: Request):
    """
    Extract and validate the JWT token from cookies.
    Returns the username if valid, otherwise raises 401.
    """
    token = request.cookies.get("access_token")
    if not token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Not authenticated")
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if not username:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")
        return username
    except JWTError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or expired token")

# -----------------------------
# Initialize FastAPI
# -----------------------------
app = FastAPI()


# # -----------------------------
# Serve HTML Pages
# -----------------------------
@app.get("/", response_class=HTMLResponse)
def get_login_page():
    """Serve login page"""
    with open("login.html", "r") as f:
        return f.read()

@app.get("/register", response_class=HTMLResponse)
def get_register_page():
    """Serve registration page"""
    with open("register.html", "r") as f:
        return f.read()

@app.get("/home", response_class=HTMLResponse)
def get_home(user: str = Depends(get_current_user)):
    """Serve home page (protected route)"""
    with open("home.html", "r") as f:
        return f.read()

@app.get("/adduser", response_class=HTMLResponse)
def add_user_page(user: str = Depends(get_current_user)):
    """Serve add user page"""
    with open("Adduser.html", "r") as f:
        return f.read()

@app.get("/updateuser/{user_id}", response_class=HTMLResponse)
def update_user_page(user_id: int, user: str = Depends(get_current_user)):
    """Serve update user page"""
    with open("update.html", "r") as f:
        return f.read()

@app.get("/forgetpassword", response_class=HTMLResponse)
def forget_password_page():
    """Serve forget password page"""
    with open("Forgetpassword.html", "r") as f:
        return f.read()

@app.get("/forgetusername", response_class=HTMLResponse)
def forget_username_page():
    """Serve forget username page"""
    with open("Forgetusername.html", "r") as f:
        return f.read()

@app.get("/reset", response_class=HTMLResponse)
def reset_pass():
    """Serve reset password page"""
    with open("reset.html", "r") as f:
        return f.read()

@app.get("/verify-otp", response_class=HTMLResponse)
def show_verify():
    """Serve OTP verification page"""
    with open("verify.html", "r") as f:
        return f.read()

# -----------------------------
# Admin Authentication
# -----------------------------
@app.post("/register", response_class=HTMLResponse)
async def admin_register(username: str = Form(...), password: str = Form(...), confirm_password: str = Form(...), email: str = Form(...)):
    """Admin registration (stores username, password, email in DB)"""
    if password != confirm_password:
        return {"error": "Passwords do not match"}

    db = database()
    cursor = db.cursor()
    cursor.execute("INSERT INTO admin(username, password, email) VALUES (%s, %s, %s)", (username, password, email))
    db.commit()
    cursor.close()
    db.close()
    return RedirectResponse(url="/", status_code=303)

@app.post("/login")
async def login(response: Response, username: str = Form(...), password: str = Form(...)):
    """Admin login, verifies credentials and sets JWT token in cookie"""
    db = database()
    cursor = db.cursor()
    cursor.execute("SELECT * FROM admin WHERE username=%s AND password=%s", (username, password))
    user = cursor.fetchone()
    cursor.close()
    db.close()

    if not user:
        return {"error": "Invalid username or password"}

    # Create JWT token
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(data={"sub": username}, expires_delta=access_token_expires)

    # Store token in cookie
    response = RedirectResponse(url="/home", status_code=303)
    response.set_cookie(
        key="access_token",
        value=access_token,
        httponly=True,
        max_age=ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        expires=ACCESS_TOKEN_EXPIRE_MINUTES * 60
    )
    return response

@app.get("/logout")
async def logout():
    """Logout user by clearing JWT cookie"""
    response = RedirectResponse(url="/", status_code=303)
    response.delete_cookie("access_token")
    return response

# -----------------------------
# User CRUD Operations
# -----------------------------
@app.post("/adduser")
async def add_user(username: str = Form(...), gender: str = Form(...), city: str = Form(...), email: str = Form(...), password :str = Form(...), current_user: str = Depends(get_current_user)):
    """Add new user (protected)"""
    db = database()
    cursor = db.cursor()
    cursor.execute("INSERT INTO users(username, gender, city, email,password) VALUES (%s, %s, %s, %s,%s)", 
                   (username, gender, city, email, password))
    db.commit()
    cursor.close()
    db.close()
    return {"message": "User added successfully"}

@app.get("/api/me")
async def get_current_user_info(current_user: str = Depends(get_current_user)):
    """Get logged-in admin info"""
    return {"username": current_user}

@app.get("/api/users")
async def get_users(current_user: str = Depends(get_current_user)):
    """Fetch all users"""
    db = database()
    cursor = db.cursor(pymysql.cursors.DictCursor)
    cursor.execute("SELECT id, username, gender, city, email FROM users")
    users = cursor.fetchall()
    cursor.close()
    db.close()
    return users

@app.get("/api/users/{user_id}")
async def get_user(user_id: int, current_user: str = Depends(get_current_user)):
    """Fetch single user by ID"""
    db = database()
    cursor = db.cursor(pymysql.cursors.DictCursor)
    cursor.execute("SELECT id, username, gender, city, email FROM users WHERE id=%s", (user_id,))
    user = cursor.fetchone()
    cursor.close()
    db.close()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

@app.post("/update")
async def update_user(id: int = Form(...), username: str = Form(...), gender: str = Form(...), city: str = Form(...), email: str = Form(...), current_user: str = Depends(get_current_user)):
    """Update user details"""
    db = database()
    cursor = db.cursor()
    cursor.execute("UPDATE users SET username=%s, gender=%s, city=%s, email=%s WHERE id=%s", 
                   (username, gender, city, email, id))
    db.commit()
    cursor.close()
    db.close()
    return {"message": "User updated successfully"}

@app.delete("/api/users/{user_id}")
async def delete_user(user_id: int, current_user: str = Depends(get_current_user)):
    """Delete a user"""
    db = database()
    cursor = db.cursor()
    cursor.execute("DELETE FROM users WHERE id=%s", (user_id,))
    db.commit()
    cursor.close()
    db.close()
    return {"message": "User deleted successfully"}

# -----------------------------
# Forgot Username / Reset Password
# -----------------------------
@app.post("/forgot-username")
async def forgot_username(email: str = Form(...)):
    """Retrieve admin username via email"""
    db = database()
    cursor = db.cursor()
    cursor.execute("SELECT username FROM admin WHERE email=%s", (email,))
    user = cursor.fetchone()
    cursor.close()
    db.close()
    if not user:
        return {"error": "No account found with this email"}
    return {"message": f"Your username is: {user[0]}"}

@app.post("/reset-password")
async def reset_password(email: str = Form(...), new_password: str = Form(...), confirm_password: str = Form(...)):
    """Reset admin password"""
    if new_password != confirm_password:
        return {"status": "failed", "message": "Passwords do not match!"}

    try:
        db = database()
        cursor = db.cursor()
        cursor.execute("UPDATE admin SET password=%s WHERE email=%s", (new_password, email))
        db.commit()
        cursor.close()
        db.close()
        return {"status": "success", "message": "Password reset successfully!"}
    except Exception as e:
        return {"status": "failed", "message": str(e)}

# -----------------------------
# Email + OTP Configuration
# -----------------------------
SENDER_EMAIL = "ritikakoul26@gmail.com"     # Sender Gmail
SENDER_PASSWORD = "chbz ylet cbse gqyz"     # Gmail App Password
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT_TLS = 587

otp_storage = {}    # Temporary storage for OTP (email → {otp, expiry, verified})

# -----------------------------
# Email Sending Function
# -----------------------------
def send_email(receiver: str, subject: str, body: str):
    """
    Send an email using SMTP.
    """
    msg = MIMEText(body)
    msg["Subject"] = subject
    msg["From"] = SENDER_EMAIL
    msg["To"] = receiver

    try:
        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT_TLS) as server:
            server.ehlo()
            server.starttls()
            server.ehlo()
            server.login(SENDER_EMAIL, SENDER_PASSWORD)
            server.sendmail(SENDER_EMAIL, receiver, msg.as_string())
        print(f"[DEBUG] Email sent successfully to {receiver}")
        return True
    except Exception as e:
        print(f"[ERROR] Email send failed: {e}")
        return False

# -----------------------------
# Send OTP Endpoint
# -----------------------------
@app.post("/send-otp/")
def send_otp(email: str = Form(...)):
    """Send OTP to registered admin email"""
    # Verify if email exists
    db = database()
    cursor = db.cursor()
    cursor.execute("SELECT id FROM admin WHERE email=%s", (email,))
    user = cursor.fetchone()
    cursor.close()
    db.close()

    if not user:
        return JSONResponse(content={"status": "error", "message": "Email not registered!"}, status_code=404)

    # Generate OTP
    otp = str(random.randint(100000, 999999))
    expiry = datetime.utcnow() + timedelta(minutes=5)   # OTP expiry in 5 minutes
    otp_storage[email] = {"otp": otp, "expiry": expiry, "verified": False}

    print(f"[DEBUG] Generated OTP for {email}: {otp}")

    try:
        ok = send_email(
            email,
            subject="Email Verification Code",
            body=f"Your verification code is: {otp}\n\nThis code will expire in 5 minutes."
        )
        if ok:
            return {"status": "success", "message": f"OTP sent to {email}"}
        else:
            return JSONResponse(content={"status": "error", "message": "Failed to send OTP"}, status_code=500)
    except Exception as e:
        return JSONResponse(content={"status": "error", "message": str(e)}, status_code=500)

# -----------------------------
# Verify OTP Endpoint
# -----------------------------
@app.post("/verify-otp/")
def verify_otp(email: str = Form(...), code: str = Form(...)):
    """Verify OTP for given email"""
    if email not in otp_storage:
        return JSONResponse(content={"status": "failed", "message": "No OTP requested"}, status_code=400)

    stored = otp_storage[email]

    # Debugging logs
    print("[DEBUG] Current Time:", datetime.utcnow())
    print("[DEBUG] OTP Expiry Time:", stored["expiry"])

    # Expired OTP
    if datetime.utcnow() > stored["expiry"]:
        del otp_storage[email]
        return JSONResponse(content={"status": "failed", "message": "OTP expired"}, status_code=400)

    # OTP Match
    if stored["otp"] == code:
        del otp_storage[email]
        return {"status": "success", "message": "OTP verified! You can now reset your password."}
    else:
        return JSONResponse(content={"status": "failed", "message": "Invalid OTP"}, status_code=400)
