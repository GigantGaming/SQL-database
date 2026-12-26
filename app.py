
from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    session,
    flash
)

from flask_socketio import SocketIO
from worldChat import register_worldChat
from SQLdatabase import UserDatabase
from pymysql.err import IntegrityError
from dotenv import load_dotenv
import os

load_dotenv()

app = Flask(__name__)

app.secret_key = os.getenv("SECRET_KEY")

socketio = SocketIO(
    app,
    async_mode="threading",
    cors_allowed_origins="*"
)
# Register world chat event
register_worldChat(socketio)

db = UserDatabase()


# Create database table
db.create_table()


# Home page
@app.route("/")
def home():

    return render_template("index.html")

# World Chat Page
@app.route("/worldchat")
def world_chat():
    return render_template("worldChat.html")


# Registration
@app.route("/register", methods=["GET","POST"])
def register():
    if request.method == "GET":
        return render_template("login_form.html", mode="signup")
    username = request.form.get("username", "").strip()
    password = request.form.get("password", "")

    if not username or not password:
        flash("Please enter username and password.")
        return rende_template("login_form.html")

    if len(password) < 8:
        flash("Password must be at least 8 characters.")
        return render_template("login_form.html")

    try:

        db.save_user(username, password)

        flash("Account created successfully! Please login.")

    except IntegrityError:

        flash("Username already exists.")

    except Exception:

        app.logger.exception("Registration failed")
        flash("Something went wrong. Please try again.")

    return render_template("login_form.html")


# Login
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "GET":
        return render_template("login_form.html", mode="login")
    username = request.form.get("username", "").strip()
    password = request.form.get("password", "")

    try:

        if db.verify_user(username, password):
            user = db.verify_user(username, password)
            
            session.clear()
            session["username"] = username
            session["user_id"] = user["id"]

            return redirect(url_for("dashboard"))

        flash("Invalid username or password.")

    except Exception:

        app.logger.exception("Login failed")
        flash("Unable to login right now.")

    return render_template("login_form.html")


# Dashboard
@app.route("/dashboard")
def dashboard():

    if "username" not in session:
        return redirect(url_for("home"))

    return render_template(
        "dashboard.html",
        username=session["username"]
    )


# Logout
@app.route("/logout")
def logout():

    session.clear()

    return redirect(url_for("home"))


@app.route("/about")
def about():
    return render_template("about.html")
if __name__ == "__main__":

    socketio.run(app, debug=True)
    
