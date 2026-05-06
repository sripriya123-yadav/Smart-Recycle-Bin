import mysql.connector

def get_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="1234",   # change this to your MySQL password
        database="smart_recycle_db"
    )