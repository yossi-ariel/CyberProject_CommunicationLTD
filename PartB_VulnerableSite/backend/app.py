import os
from flask import Flask, request, redirect, session ,  render_template
from security import CheckPasswordRules, CreateResetCode, sendResetCode, checkCustomerDetails
from database import SaveUser, addCustomer, changePassword, checkEmail, checkResetCode, isUserExsist, saveResetCode,getCustomer



app = Flask(__name__,
            template_folder="../frontend/templates",
            static_folder="../frontend/static")
app.secret_key = os.getenv("FLASK_SECRET_KEY")



@app.route("/")
def home():

    return redirect("/login")

#------------------loginScreen----------------------------
@app.route("/login" , methods = ["GET","POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]


        result_login = isUserExsist(username , password)
        if result_login == True:
            session["username"] = username
            return redirect("/systemScreen")
        if result_login == False:
            return render_template("login.html" , error = "Invalid username or password")
        if result_login == "blocked":
            return render_template("login.html", error = "Your account is temporarily blocked. Please try again later.")
        
    return render_template("login.html")

#------------------registerScreen----------------------------
@app.route("/register" , methods = ["GET","POST"])
def register():

    if request.method == "POST":
        username = request.form["username"]
        email = request.form["email"]
        password = request.form["password"]

        check_password_rules = CheckPasswordRules(password)
        if check_password_rules != True:
            return render_template("register.html" , error = check_password_rules)


        result = SaveUser(username , email , password)

        if result == "Registration was completed successfully.":
            return redirect("/login")
        else:
            return render_template("register.html" , error = result)
                  
    return render_template("register.html")

#------------------ChangePasswordScreen----------------------------
@app.route("/ChangePassword" , methods = ["GET","POST"])
def ChangePassword():

    reset_email = session.get("reset_email")
    reset_code = session.get("reset_code")

    if session.get("username") is None and reset_email is None:
        return redirect("/login")


    if reset_email is not None and request.method == "GET":
        return render_template("resetPassword.html")


    if request.method == "POST":
        if reset_email is not None:
            if reset_code is None or not checkResetCode(reset_email, reset_code):
                return render_template("resetPassword.html" , error = "Invalid reset code")

            newPassword = request.form["new password"]
            check_password_rules = CheckPasswordRules(newPassword)
            if check_password_rules != True:
                return render_template("resetPassword.html" , error = check_password_rules)


            result = changePassword(None , newPassword , reset_email , reset_code)

            if result == "Password updated":
                session.pop("reset_email", None)
                session.pop("reset_code", None)
                return redirect("/login")

            return render_template("resetPassword.html", error = result)

        else:
            username = session.get("username")
            password = request.form["password"]
            newPassword = request.form["new password"]

            result_exsist = isUserExsist(username , password)
            if result_exsist == True:
                check_password_rules = CheckPasswordRules(newPassword)

                if check_password_rules != True:
                    return render_template("changePassword.html" , error = check_password_rules)
                
                result_change = changePassword(username , newPassword)
                if result_change == "Password updated":
                    session.clear()
                    return redirect("/login")

                return render_template("changePassword.html" , error = result_change)
            
            else:
                return render_template("changePassword.html", error = "Incorrect password")

    
    return render_template("changePassword.html")

#------------------systemScreen----------------------------
@app.route("/systemScreen" , methods = ["GET","POST"])
def systemScreen():

    if session.get("username") is None:
        return redirect("/login")

    
    if request.method == "POST":
        firstname = request.form["firstname"]
        lastname = request.form["lastname"]
        customerId = request.form["id"]
        customerPhone = request.form["phone"]
        customerPlan = request.form.get("plan")


        result_check_customer_details = checkCustomerDetails(firstname,lastname,customerId,customerPhone,customerPlan)
        if result_check_customer_details == True:

            result = addCustomer(firstname,lastname,customerId,customerPhone,customerPlan)

            if result == 'Customer added successfully.':
                result_print = result + '\n' + "Customer name: " + firstname + ' ' + lastname
                return render_template("systemScreen.html" , success = result_print , customers = getCustomer() )
                
            else:
                return render_template("systemScreen.html" , error = result , customers = getCustomer())

        else:
            return render_template("systemScreen.html", error = result_check_customer_details , customers = getCustomer())

       
    return render_template("systemScreen.html", customers = getCustomer()) 

#------------------forgotPasswordScreen----------------------------
@app.route("/forgotPassword" , methods = ["GET","POST"])
def forgotPassword():
    if request.method == "POST":
        email = request.form["email"]

    
        result = checkEmail(email)
        
        if result == True:
            reset_code = CreateResetCode()
            saveResetCode(email , reset_code)
            sendResetCode(email , reset_code)
        
        return redirect("/codeVerification")    

    return render_template("forgotPassword.html")

#------------------codeVerificationScreen----------------------------
@app.route("/codeVerification" , methods = ["GET","POST"])
def codeVerification():
    if request.method == "POST":
        email = request.form["email"]
        code_verification = request.form["codeVerification"]

        result = checkResetCode(email , code_verification)
        if result == True:
            session["reset_email"] = email
            session["reset_code"] = code_verification
            return redirect("/ChangePassword")
        else:
            return render_template("codeVerification.html" , error = "Invalid email or verification code")

    return render_template("codeVerification.html")

#------------------logout----------------------------
@app.route("/logout" , methods = ["POST"])
def logout():
    session.clear()
    return redirect("/login")

#------------------cancelReset----------------------------
@app.route("/cancelReset" , methods = ["POST"])
def cancelReset():
    session.pop("reset_email", None)
    session.pop("reset_code", None)
    return redirect("/login")



if __name__ == "__main__":
    app.run(debug = True)
