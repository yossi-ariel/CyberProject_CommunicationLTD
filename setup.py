from pathlib import Path
from dotenv import dotenv_values
import mysql.connector

BASE_DIR = Path(__file__).resolve().parent

part_a_env = BASE_DIR / "PartA_SecureSite" / "backend" / ".env"
part_b_env = BASE_DIR / "PartB_VulnerableSite" / "backend" / ".env"

if not part_a_env.is_file() or not part_b_env.is_file():
    raise FileNotFoundError("Missing .env file")

part_a_config = dotenv_values(part_a_env)
part_b_config = dotenv_values(part_b_env)

if part_b_config["DB_USER"] != "partB_userDB":
    raise ValueError("Invalid Part B database user")

if not part_b_config.get("DB_PASSWORD"):
    raise ValueError("Missing Part B database password")

if part_a_config["DB_DATABASE"] != "comunication_ltd":
    raise ValueError("Invalid Part A database name")

if part_b_config["DB_DATABASE"] != "comunication_ltd_vulnerable":
    raise ValueError("Invalid Part B database name")

if part_a_config["DB_HOST"] != part_b_config["DB_HOST"]:
    raise ValueError("Both parts must use the same MySQL server")

print("Environment files loaded successfully")

connection = mysql.connector.connect(
    host = part_a_config["DB_HOST"],
    user = part_a_config["DB_USER"],
    password = part_a_config["DB_PASSWORD"]
)

if connection.is_connected():
    print("Connected to MySQL successfully")

cursor = connection.cursor()

schema_files = [
    BASE_DIR / "PartA_SecureSite" / "schema.sql",
    BASE_DIR / "PartB_VulnerableSite" / "schema.sql"
]

try:
    for schema_file in schema_files:
        sql_content = schema_file.read_text(encoding="utf-8")

        for query in sql_content.split(";"):
            if query.strip():
                cursor.execute(query)

        print(f"{schema_file.parent.name} database is ready")

    cursor.execute(
        "CREATE USER IF NOT EXISTS 'partB_userDB'@'localhost' IDENTIFIED BY %s",
        (part_b_config["DB_PASSWORD"],)
    )

    cursor.execute("""
        GRANT SELECT, INSERT, UPDATE
        ON comunication_ltd_vulnerable.*
        TO 'partB_userDB'@'localhost'
    """)

    print("Part B database permissions are ready")

finally:
    cursor.close()
    connection.close()

part_b_connection = mysql.connector.connect(
    host = part_b_config["DB_HOST"],
    user = part_b_config["DB_USER"],
    password = part_b_config["DB_PASSWORD"],
    database = part_b_config["DB_DATABASE"]
)

try:
    if part_b_connection.is_connected():
        print("Part B connection verified successfully")

finally:
    part_b_connection.close()

print("Project setup completed successfully")