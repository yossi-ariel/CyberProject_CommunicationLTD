import hmac
import json
import mysql.connector
import os
from dotenv import load_dotenv
from security import CreateSalt , CreatePasswordHash
from datetime import datetime, timedelta, timezone

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

load_dotenv(os.path.join(BASE_DIR, ".env"))

with open(os.path.join(BASE_DIR, "config.json"), "r") as file:
    config = json.load(file)


#------------------userSystemData----------------------------
def SaveUser(username , email , password):


    connection = mysql.connector.connect(
    host = os.getenv("DB_HOST"),
    user = os.getenv("DB_USER"),
    password = os.getenv("DB_PASSWORD"),
    database = os.getenv("DB_DATABASE")
)

    if connection.is_connected() == True:
        print("Connected to MySQL successfully")


    sql_salt = CreateSalt()
    sql_password = CreatePasswordHash(password,sql_salt)


    value = (username , email , sql_password , sql_salt)
    
    
    cursor = connection.cursor()
    sqlNewUser = """
                INSERT INTO users (username , email , password_hash , salt)
                            VALUES (%s , %s , %s , %s )
            """ 

    try:
        cursor.execute(sqlNewUser , value)
        connection.commit()
        print("New user ID:", cursor.lastrowid)

        return "Registration was completed successfully."
        
    except mysql.connector.IntegrityError:
        connection.rollback()

        return "Registration failed. choose a different username or email."

    finally:
        cursor.close()
        connection.close()

def isUserExsist(username , password):
    connection = mysql.connector.connect(
        host = os.getenv("DB_HOST"),
        user = os.getenv("DB_USER"),
        password = os.getenv("DB_PASSWORD"),
        database = os.getenv("DB_DATABASE")
    )
    
    if connection.is_connected() == True:
        print("Connected to MySQL successfully")

    cursor = connection.cursor()

    login_success = False

    check_username = "SELECT username FROM users WHERE username = %s"
    cursor.execute(check_username , (username,))
    result = cursor.fetchone()

    if result is not None:
        check_password = """
                        SELECT password_hash,salt,failed_attempts,locked_until
                        FROM users
                        WHERE username = %s
                        FOR UPDATE
                         """
        cursor.execute(check_password,(username,))
        result = cursor.fetchone()

        MaxLoginAttempts = config["MaxLoginAttempts"]
        LockoutDurationMinutes = config["LockoutDurationMinutes"]

        current_time = datetime.now(timezone.utc).replace(tzinfo=None)
        failed_attempts = result[2]
        locked_until = result[3]

        if locked_until is not None and locked_until > current_time:
            login_success = "blocked"
        else:
            if locked_until is not None or failed_attempts >= MaxLoginAttempts:
                failed_attempts = 0
                locked_until = None
            new_hash = CreatePasswordHash(password , result[1])

            if hmac.compare_digest(result[0], new_hash) == True:
                login_success = True
                update_failed = """
                                UPDATE users
                                SET failed_attempts = 0 , locked_until = NULL
                                WHERE username = %s
                                """
                cursor.execute(update_failed ,(username,))
                
                
            else:
                failed_attempts += 1
                if failed_attempts >= MaxLoginAttempts:
                    locked_until = current_time + timedelta(minutes=LockoutDurationMinutes)
                    login_success = "blocked"

                update_failed = """
                                UPDATE users
                                SET failed_attempts = %s, locked_until = %s
                                WHERE username = %s
                                """
                cursor.execute(update_failed, (failed_attempts , locked_until , username))
              
              

    connection.commit()
    cursor.close()
    connection.close()

    return login_success
    
def changePassword(username , password , email = None , resetCode = None):
    connection = mysql.connector.connect(
        host = os.getenv("DB_HOST"),
        user = os.getenv("DB_USER"),
        password = os.getenv("DB_PASSWORD"),
        database = os.getenv("DB_DATABASE")
    )
    
    if connection.is_connected() == True:
        print("Connected to MySQL successfully")

    cursor = connection.cursor()  


    #-----------------------------------------------------------------------------
    if email is not None and resetCode is not None:
        old_password = """
                     SELECT password_hash , salt , id
                     FROM users
                     WHERE email = %s AND reset_code = %s
                     FOR UPDATE
                     """
        cursor.execute(old_password , (email , resetCode))

    else:
        old_password = """
                     SELECT password_hash , salt , id
                     FROM users
                     WHERE username = %s
                     FOR UPDATE
            
                    """ 
        cursor.execute(old_password , (username,))
    
    result_old_password = cursor.fetchone()
    if result_old_password == None:
        cursor.close()
        connection.close()
        return "User not found or invalid reset code"

    PasswordHistory = config["PasswordHistory"]
    get_password_history = """
                                 SELECT password_hash , salt
                                 FROM password_history
                                 WHERE user_id = %s
                                 ORDER BY id DESC
                                 LIMIT %s
                            """
    cursor.execute(get_password_history , (result_old_password[2],PasswordHistory))
    result_password_history = cursor.fetchall()

    if hmac.compare_digest(CreatePasswordHash(password, result_old_password[1]), result_old_password[0]):
        cursor.close()
        connection.close()
        return "Password already used"

    for i in range(len(result_password_history)):
        new_hash = CreatePasswordHash(password, result_password_history[i][1])

        if hmac.compare_digest(new_hash, result_password_history[i][0]):
            cursor.close()
            connection.close()
            return "Password already used"
        

        
    #-----------------------------------------------------------------------------
    update_password_history = """
                             INSERT INTO password_history (password_hash, salt, user_id)
                             VALUES (%s, %s, %s)
                             """
    cursor.execute(update_password_history ,(result_old_password[0],result_old_password[1],result_old_password[2]))



    #-----------------------------------------------------------------------------
    sql_salt = CreateSalt()
    sql_password = CreatePasswordHash(password,sql_salt)

    update_password = """
                    UPDATE users
                    SET password_hash = %s , salt = %s , reset_code = NULL , failed_attempts = 0 , locked_until = NULL
                    WHERE id = %s
                    """

    cursor.execute(update_password, (sql_password, sql_salt, result_old_password[2]))
    connection.commit()

    

    cursor.close()
    connection.close()
    return "Password updated"


#------------------customerSystemData----------------------------                  
def addCustomer(firstname , lastname , customerId , customerPhone , customerPlan):
    connection = mysql.connector.connect(
            host = os.getenv("DB_HOST"),
            user = os.getenv("DB_USER"),
            password = os.getenv("DB_PASSWORD"),
            database = os.getenv("DB_DATABASE")
        )
        
    if connection.is_connected() == True:
            print("Connected to MySQL successfully")
    
    cursor = connection.cursor()  


    value = (firstname , lastname , customerId , customerPhone , customerPlan)
    saveCustomer = """
                    INSERT INTO customer (first_name , last_name , customer_id , customer_phone , customer_plan)
                            VALUES (%s , %s , %s , %s , %s)
                """ 
                    
    try:
        cursor.execute(saveCustomer , value)
        connection.commit()
        print("New customer ID:", cursor.lastrowid)

        return "Customer added successfully."
        
    except mysql.connector.IntegrityError:
        connection.rollback()

        return "Customer addition failed."

    finally:
        cursor.close()
        connection.close()

def getCustomer():
    connection = mysql.connector.connect(
        host = os.getenv("DB_HOST"),
        user = os.getenv("DB_USER"),
        password = os.getenv("DB_PASSWORD"),
        database = os.getenv("DB_DATABASE")
    )

    if connection.is_connected() == True:
        print("Connected to MySQL successfully")

    cursor = connection.cursor()

    get_customer = """
                    SELECT first_name, last_name, customer_id, customer_phone, customer_plan
                    FROM customer
                    ORDER BY id DESC
                    """

    cursor.execute(get_customer)
    result = cursor.fetchall()

    cursor.close()
    connection.close()

    return result


#-----------------MailSystemData----------------------------
def checkEmail(email):
    connection = mysql.connector.connect(
        host = os.getenv("DB_HOST"),
        user = os.getenv("DB_USER"),
        password = os.getenv("DB_PASSWORD"),
        database = os.getenv("DB_DATABASE")
    )
        
    if connection.is_connected() == True:
        print("Connected to MySQL successfully")
    
    cursor = connection.cursor()

    sqlCheckEmail = """
                        SELECT email 
                        FROM users
                        WHERE email = %s
                    """
    cursor.execute(sqlCheckEmail,(email,))
    result = cursor.fetchone()


    cursor.close()
    connection.close()


    if result == None:
        return False
    else:
        return True

def saveResetCode(email , resetCode):

    connection = mysql.connector.connect(
        host = os.getenv("DB_HOST"),
        user = os.getenv("DB_USER"),
        password = os.getenv("DB_PASSWORD"),
        database = os.getenv("DB_DATABASE")
    )
            
    if connection.is_connected() == True:
        print("Connected to MySQL successfully")
        
    cursor = connection.cursor()

    sqlSaveResetCode = """
                        UPDATE users
                        SET reset_code = %s
                        WHERE email = %s
                    """
    cursor.execute(sqlSaveResetCode,(resetCode , email))
    connection.commit()


    cursor.close()
    connection.close()

    return

def checkResetCode(email , resetCode):
    connection = mysql.connector.connect(
        host = os.getenv("DB_HOST"),
        user = os.getenv("DB_USER"),
        password = os.getenv("DB_PASSWORD"),
        database = os.getenv("DB_DATABASE")
    )
            
    if connection.is_connected() == True:
        print("Connected to MySQL successfully")
        
    cursor = connection.cursor()
    
    sqlCheckResetCode = """
                    SELECT reset_code 
                    FROM users
                    WHERE email = %s
                    """
    cursor.execute(sqlCheckResetCode,(email,))
    result = cursor.fetchone()
    
    
    cursor.close()
    connection.close()

    
    if result == None:
        return False
    if result[0] != resetCode:
        return False
    
    return True





    
    


    