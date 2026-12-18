DB_HOST = "localhost"
DB_USER = "root"
DB_PASSWORD = "root@123"
DB_NAME = "stocksmart_db"
import mysql.connector
from config import DB_HOST, DB_USER, DB_PASSWORD, DB_NAME

def get_connection():
    connection = mysql.connector.connect(
        host=DB_HOST,
        user=DB_USER,
        password=DB_PASSWORD,
        database=DB_NAME
    )

    return connection
SECRET_KEY = "stocksmart_secret_key_2026"