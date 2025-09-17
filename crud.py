import pymysql
from fastapi import HTTPException

# -----------------------------
# Database Connection
# -----------------------------
def database():
    return pymysql.connect(
        host="localhost",
        user="root",
        password="root",
        database="fastapi_crud"
    )

# -----------------------------
# Admin CRUD
# -----------------------------
def create_admin(username: str, password: str, email: str):
    db = database()
    cursor = db.cursor()
    cursor.execute("INSERT INTO admin(username, password, email) VALUES (%s, %s, %s)", 
                   (username, password, email))
    db.commit()
    cursor.close()
    db.close()
    return {"message": "Admin created successfully"}

def get_admin_by_username_password(username: str, password: str):
    db = database()
    cursor = db.cursor()
    cursor.execute("SELECT * FROM admin WHERE username=%s AND password=%s", (username, password))
    user = cursor.fetchone()
    cursor.close()
    db.close()
    return user

def get_admin_by_email(email: str):
    db = database()
    cursor = db.cursor()
    cursor.execute("SELECT username FROM admin WHERE email=%s", (email,))
    user = cursor.fetchone()
    cursor.close()
    db.close()
    return user

def update_admin_password(email: str, new_password: str):
    db = database()
    cursor = db.cursor()
    cursor.execute("UPDATE admin SET password=%s WHERE email=%s", (new_password, email))
    db.commit()
    cursor.close()
    db.close()
    return {"message": "Password updated successfully"}

# -----------------------------
# User CRUD
# -----------------------------
def create_user(username: str, gender: str, city: str, email: str, password: str):
    db = database()
    cursor = db.cursor()
    cursor.execute("INSERT INTO users(username, gender, city, email, password) VALUES (%s, %s, %s, %s, %s)", 
                   (username, gender, city, email, password))
    db.commit()
    cursor.close()
    db.close()
    return {"message": "User created successfully"}

def get_all_users():
    db = database()
    cursor = db.cursor(pymysql.cursors.DictCursor)
    cursor.execute("SELECT id, username, gender, city, email FROM users")
    users = cursor.fetchall()
    cursor.close()
    db.close()
    return users

def get_user_by_id(user_id: int):
    db = database()
    cursor = db.cursor(pymysql.cursors.DictCursor)
    cursor.execute("SELECT id, username, gender, city, email FROM users WHERE id=%s", (user_id,))
    user = cursor.fetchone()
    cursor.close()
    db.close()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

def update_user(id: int, username: str, gender: str, city: str, email: str):
    db = database()
    cursor = db.cursor()
    cursor.execute("UPDATE users SET username=%s, gender=%s, city=%s, email=%s WHERE id=%s", 
                   (username, gender, city, email, id))
    db.commit()
    cursor.close()
    db.close()
    return {"message": "User updated successfully"}

def delete_user(user_id: int):
    db = database()
    cursor = db.cursor()
    cursor.execute("DELETE FROM users WHERE id=%s", (user_id,))
    db.commit()
    cursor.close()
    db.close()
    return {"message": "User deleted successfully"}



######## main.py file##########
# from crud import (
#     create_admin, get_admin_by_username_password, get_admin_by_email, update_admin_password,
#     create_user, get_all_users, get_user_by_id, update_user, delete_user
# )
