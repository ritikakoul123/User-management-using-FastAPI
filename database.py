import pymysql

# -----------------------------
# Database Configuration
# -----------------------------
DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "root",
    "database": "fastapi_crud",
    "cursorclass": pymysql.cursors.DictCursor   # ✅ Dict format for better readability
}

# -----------------------------
# Database Connection Function
# -----------------------------
def get_db_connection():
    """
    Returns a new database connection.
    Usage:
        db = get_db_connection()
        cursor = db.cursor()
    """
    return pymysql.connect(**DB_CONFIG)

######main.py file###########
# # pehle yeh line hata do:
# # def database(): ...

# # phir import karo
# from database import get_db_connection


# Aur jahan bhi aapne likha hai:
# db = database()
# usko replace karna hai:
# db = get_db_connection()