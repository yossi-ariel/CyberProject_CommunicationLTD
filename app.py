import os
from flask import Flask, request, redirect, session
from security import CheckPasswordRules, CreateResetCode, sendResetCode
from database import SaveUser, addCustomer, changePassword, checkEmail, checkResetCode, isUserExsist, saveResetCode



app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY")



@app.route("/")
def home():

    return redirect("/login")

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
            return"Login failed"
        if result_login == "blocked":
            return "User blocked"
        

    return """
            <form method="POST">
                <h1>Welcome to Comunication LTD!</h1>
                    <table>
                        <tr>
                            <td>User Name:</td>
                            <td><input type="text" name="username"></td>
                        </tr>
        
                        <tr>
                            <td>Password:</td>
                            <td><input type="password" name="password"></td>
                        </tr>
                    </table>
                    <button type="submit">Login</button>
        </form>
                <form action="/forgotPassword" method="GET">
                <button type="submit">Forgot Password</button>
    </form>
                <form action="/register" method="GET">
                <button type="submit">Register</button>
    </form>
           
""" 

@app.route("/register" , methods = ["GET","POST"])
def register():

    if request.method == "POST":
        username = request.form["username"]
        email = request.form["email"]
        password = request.form["password"]

        check_password_rules = CheckPasswordRules(password)
        if check_password_rules != True:
            return check_password_rules


        result = SaveUser(username , email , password)

        if result == "Registration was completed successfully.":
            return redirect("/login")
        else:
            return result
                  

    return """
        <form method="POST">
            <table>
                <tr>
                    <td>User Name:</td>
                    <td><input type="text" name="username"></td>
                </tr>

                <tr>
                    <td>Email:</td>
                    <td><input type="email" name="email"></td>
                </tr>

                <tr>
                    <td>Password:</td>
                    <td><input type="password" name="password"></td>
                </tr>
            </table>
            <button type="submit">register</button>
        </form>
            <form action="/login" method="GET">
            <button type="submit">Back to login</button>
        </form>

    """

@app.route("/ChangePassword" , methods = ["GET","POST"])
def ChangePassword():

    reset_email = session.get("reset_email")
    reset_code = session.get("reset_code")

    if session.get("username") is None and reset_email is None:
        return redirect("/login")


    if reset_email is not None and request.method == "GET":
        return """
            <form method="POST">
                <table>
                    <tr>
                        <td>New Password:</td>
                        <td><input type="password" name="new password"></td>
                    </tr>
                </table>
                <button type="submit">Change Password</button>
            </form>
                <form action="/cancelReset" method="POST">
                <button type="submit">Back to Login</button>
            </form>
    """


    if request.method == "POST":
        if reset_email is not None:
            if reset_code is None or not checkResetCode(reset_email, reset_code):
                return "Invalid reset code"

            newPassword = request.form["new password"]
            check_password_rules = CheckPasswordRules(newPassword)
            if check_password_rules != True:
                return check_password_rules


            result = changePassword(None , newPassword , reset_email , reset_code)

            if result == "Password updated":
                session.pop("reset_email", None)
                session.pop("reset_code", None)
                return redirect("/login")

            return result

        else:
            username = session.get("username")
            password = request.form["password"]
            newPassword = request.form["new password"]

            result = isUserExsist(username , password)
            if result == True:
                check_password_rules = CheckPasswordRules(newPassword)

                if check_password_rules != True:
                    return check_password_rules

                result = changePassword(username , newPassword)

                if result == "Password updated":
                    session.clear()
                    return redirect("/login")

                return result
            
            else:
                return "Incorrect password"


    return """
            <form method="POST">
                <table>
                   
                    <tr>
                        <td>Old password:</td>
                        <td><input type="password" name="password"></td>
                    </tr>

                    <tr>
                        <td>New password:</td>
                        <td><input type="password" name="new password"></td>
                    </tr>


                </table>
                <button type="submit">Change Password</button>
            </form>
                <form action="/systemScreen" method="GET">
                <button type="submit">Cancel</button>
            </form>
    
        """

@app.route("/systemScreen" , methods = ["GET","POST"])
def systemScreen():

    if session.get("username") is None:
        return redirect("/login")

    if request.method == "POST":
        firstname = request.form["firstname"]
        lastname = request.form["lastname"]
        customerId = request.form["id"]
        customerPhone = request.form["phone"]

        result = addCustomer(firstname,lastname,customerId,customerPhone)

        if result == 'Customer added successfully.':
            return result + '<br>' + "Customer name: " + firstname + ' ' + lastname
        else:
            return result


    return """
            <form method="POST">
                            <table>
                                <tr>
                                    <td>First name:</td>
                                    <td><input type="text" name="firstname"></td>
                                </tr>
                
                                <tr>
                                    <td>Last name:</td>
                                    <td><input type="text" name="lastname"></td>
                                </tr>
            
                                <tr>
                                    <td>Id:</td>
                                    <td><input type="text" name="id"></td>
                                </tr>

                                 <tr>
                                     <td>Phone:</td>
                                     <td><input type="text" name="phone"></td>
                                </tr>
            
            
                            </table>
                <button type="submit">Add Customer</button>
            </form>     
                <form action="/ChangePassword" method="GET">
                <button type="submit">Change Password</button>
            </form>
                <form action="/logout" method="POST">
                <button type="submit">Logout</button>
            </form>
     """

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




    return """
            <form method="POST">
                 <table>
                        <tr>
                            <td>Email: </td>
                            <td><input type="email" name="email"></td>
                        </tr>  
                 </table>
                 <button type="submit">Send reset code</button>
            </form>         
                <form action="/cancelReset" method="POST">
                <button type="submit">Back to Login</button>
            </form>




"""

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
            return "Verification failed"






    return """
        <form method="POST">
            <table>
                <tr>
                    <td>Email: </td>
                    <td><input type="email" name="email" required></td>
                </tr> 

                <tr>
                    <td>code verification: </td>
                    <td><input type="password" name="codeVerification" required></td>
                </tr>  
            </table>
            <button type="submit">Reset Password</button>
        </form>    
            <form action="/cancelReset" method="POST">
            <button type="submit">Back to Login</button>
        </form>             
    """

@app.route("/logout" , methods = ["POST"])
def logout():
    session.clear()
    return redirect("/login")
    
@app.route("/cancelReset" , methods = ["POST"])
def cancelReset():
    session.pop("reset_email", None)
    session.pop("reset_code", None)
    return redirect("/login")


if __name__ == "__main__":
    app.run(debug = True)
