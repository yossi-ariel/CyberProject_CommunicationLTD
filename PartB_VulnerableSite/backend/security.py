import json
import secrets
import hmac
import hashlib
import os
from dotenv import load_dotenv
import smtplib
from email.message import EmailMessage


BASE_DIR = os.path.dirname(os.path.abspath(__file__))

load_dotenv(os.path.join(BASE_DIR, ".env"))

with open(os.path.join(BASE_DIR, "config.json"), "r") as file:
    config = json.load(file)


#---------------passwordCheck-----------------------
def CheckPasswordLength(password_n):
    MinPasswordLength = config["MinPasswordLength"]
    if len(password_n) < MinPasswordLength:
        return False
    else:
        return True

def CheckRequireDigit(password_n):
    RequireDigitcase = config["RequireDigitcase"]
    if RequireDigitcase == True:
        for char in password_n:
            if char.isdigit():
                return True
        return False 
    else:
        return True

def CheckRequireUpper(password_n):
    RequireUppercase = config["RequireUppercase"]
    if RequireUppercase == True:
        for char in password_n:
            if char.isupper():
                return True
        return False
    else:
        return True

def CheckRequireLower(password_n):
    RequireLowercase = config["RequireLowercase"]
    if RequireLowercase == True:
        for char in password_n:
            if char.islower():
               return True 
        return False
    return True

def CheckRequireSpaciel(password_n):

    RequireSpaicelcase = config["RequireSpaicelcase"]
    if RequireSpaicelcase == True:
        special_chars = "!@#$%^&*"
        for char in password_n:
            if char in special_chars:
                return True
        return False
    return True
    
def CheckForbiddenPasswords(password_n):
    RequireForbiddenPasswords = config["RequireForbiddenPasswords"]
    if RequireForbiddenPasswords == True:
        DictionaryForbiddenPasswords = config["DictionaryForbiddenPasswords"]
        if password_n in DictionaryForbiddenPasswords:
            return False
        else:
            return True
    else:
        return True    

def CheckPasswordRules(password_n):

    if CheckPasswordLength(password_n) == False:
        return "Password too short"

    if CheckRequireDigit(password_n) == False:
        return "Password has no digit"

    if CheckRequireUpper(password_n) == False:
        return "Password has no uppercase letter"

    if CheckRequireLower(password_n) == False:
        return "Password has no lowercase letter"

    if CheckRequireSpaciel(password_n) == False:
        return "Password has no special character"

    if CheckForbiddenPasswords(password_n) == False:
        return "Password is not allowed"

    return True



#-------------createPasswordHash-----------------------
def CreateSalt():
    return(secrets.token_hex(16))

def CreatePasswordHash(password_n , salt):

    secret_key = os.getenv("HMAC_SECRET")
    secret_key = secret_key.encode("utf-8")

    secret_pass = (password_n + salt)
    secret_pass = secret_pass.encode("utf-8")
    
    hash_pass = hmac.new(secret_key, secret_pass, hashlib.sha256)
    hash_pass = hash_pass.hexdigest()
    return hash_pass

def CreateResetCode():
    random_code = secrets.token_bytes(32)
    hash_pass = hashlib.sha1(random_code)
    hash_pass = hash_pass.hexdigest()

    return hash_pass



#------------------resetCodeMail----------------------------
def sendResetCode(email , resetCode):
    host_email = os.getenv("EMAIL_HOST")
    host_email_password = os.getenv("EMAIL_PASSWORD_HOST")

    msg = EmailMessage()
    msg["From"] = host_email
    msg["To"] = email
    msg["Subject"] = "Password Reset Code"
    msg.set_content(f"Your password reset code is: {resetCode}")

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(host_email, host_email_password)
        server.send_message(msg)

def checkCustomerDetails(first_name , last_name , customerId , customerPhone , customerPlan):

    if len(first_name.strip()) == 0 or len(last_name.strip()) == 0:
        return 'Customer name cannot be empty'

    if len(first_name) > 50 or len(last_name) > 50:
        return 'Customer name too long'

    if len(customerId) != 9 or customerId.isdigit() == False:
        return 'The ID number must contain 9 digits'

    if len(customerPhone) != 10 or customerPhone.isdigit() == False:
        return 'The phone number must contain 10 digits'

    if customerPlan not in ["Basic", "Standard", "Pro"]:
        return "Invalid internet plan"

    return True
