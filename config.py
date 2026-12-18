import os
import mysql.connector

DB_HOST = os.environ.get("MYSQL_HOST", "localhost")
DB_USER = os.environ.get("MYSQL_USER", "root")
DB_PASSWORD = os.environ.get("MYSQL_PASSWORD", "root@123")
DB_NAME = os.environ.get("MYSQL_DB", "stocksmart_db")
DB_PORT = int(os.environ.get("MYSQL_PORT", 3306))

def get_connection():
    connection = mysql.connector.connect(
        host=DB_HOST,
        user=DB_USER,
        password=DB_PASSWORD,
        database=DB_NAME,
        port=DB_PORT
    )
    return connection

SECRET_KEY = "stocksmart_secret_key_2026"
