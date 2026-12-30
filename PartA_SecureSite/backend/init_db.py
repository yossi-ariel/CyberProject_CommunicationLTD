import os
import mysql.connector
from dotenv import load_dotenv
import re

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

load_dotenv(os.path.join(BASE_DIR, ".env"))

connection = mysql.connector.connect(
    host=os.getenv("DB_HOST"),
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD")
)

if connection.is_connected():
    print("Connected to MySQL successfully")

database_name = os.getenv("DB_DATABASE")

if not re.fullmatch(r"[a-zA-Z0-9_]{1,64}", database_name or ""):
    connection.close()
    raise ValueError("Invalid database name")

cursor = connection.cursor()

create_database = f"""
    CREATE DATABASE IF NOT EXISTS `{database_name}`
    CHARACTER SET utf8mb4
"""

cursor.execute(create_database)
connection.database = database_name
print("Database is ready")

create_users = """
    CREATE TABLE IF NOT EXISTS users (
        id INT NOT NULL AUTO_INCREMENT,
        username VARCHAR(20) NOT NULL,
        email VARCHAR(50) NOT NULL,
        password_hash VARCHAR(255) NOT NULL,
        salt VARCHAR(255) NOT NULL,
        failed_attempts INT DEFAULT 0,
        locked_until DATETIME DEFAULT NULL,
        reset_code VARCHAR(64) DEFAULT NULL,
        PRIMARY KEY (id),
        UNIQUE KEY (username),
        UNIQUE KEY (email)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
    COLLATE=utf8mb4_0900_ai_ci
"""

cursor.execute(create_users)
print("Users table is ready")

create_password_history = """
    CREATE TABLE IF NOT EXISTS password_history (
        id INT NOT NULL AUTO_INCREMENT,
        user_id INT NOT NULL,
        password_hash VARCHAR(255) NOT NULL,
        salt VARCHAR(255) NOT NULL,
        PRIMARY KEY (id),
        KEY (user_id),
        CONSTRAINT password_history_ibfk_1
            FOREIGN KEY (user_id) REFERENCES users(id)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
    COLLATE=utf8mb4_0900_ai_ci
"""

cursor.execute(create_password_history)
print("Password history table is ready")

create_customer = """
    CREATE TABLE IF NOT EXISTS customer (
        id INT NOT NULL AUTO_INCREMENT,
        first_name VARCHAR(50) DEFAULT NULL,
        last_name VARCHAR(50) DEFAULT NULL,
        customer_id VARCHAR(9) DEFAULT NULL,
        customer_phone VARCHAR(10) DEFAULT NULL,
        customer_plan VARCHAR(20) DEFAULT NULL,
        PRIMARY KEY (id),
        UNIQUE KEY (customer_id)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
    COLLATE=utf8mb4_0900_ai_ci
"""

cursor.execute(create_customer)
print("Customer table is ready")




cursor.close()
connection.close()