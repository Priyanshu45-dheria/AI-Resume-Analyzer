
import os
from datetime import datetime
from functools import wraps

from flask import (
    Flask, render_template, request,
    redirect, url_for, flash, session
)

from werkzeug.utils import secure_filename
from werkzeug.security import generate_password_hash, check_password_hash
from pymongo.errors import DuplicateKeyError, PyMongoError

from analyzer import analyze_resume
from database import (
    create_user,
    get_user_by_email,
    save_analysis,
    get_history
)

app = Flask(__name__)

app.secret_key = "change-this-secret-key"
app.config["UPLOAD_FOLDER"] = "uploads"
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024

ALLOWED_EXTENSIONS = {"pdf"}

os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)


def allowed_file(filename):
    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS
    )


def login_required(view):
    @wraps(view)
    def wrapped_view(*args, **kwargs):
        if "user_id" not in session:
            flash("Please login first.")
            return redirect(url_for("login"))
        return view(*args, **kwargs)
    return wrapped_view


# REGISTER
@app.route("/register", methods=["GET", "POST"])
def register():

    if "user_id" in session:
        return redirect(url_for("index"))

    if request.method == "POST":

        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm = request.form.get("confirm_password", "")

        if not username or not email or not password or not confirm:
            flash("Please fill all fields.")
            return redirect(url_for("register"))

        if len(password) < 8:
            flash("Password must be at least 8 characters.")
            return redirect(url_for("register"))

        if password != confirm:
            flash("Passwords do not match.")
            return redirect(url_for("register"))

        password_hash = generate_password_hash(password)

        try:
            user_id = create_user(username, email, password_hash)

            session.clear()
            session["user_id"] = str(user_id)
            session["username"] = username

            return redirect(url_for("index"))

        except DuplicateKeyError:
            flash("Email already registered.")

        except PyMongoError as error:
            print("Registration error:", error)
            flash("Database connection error.")

    return render_template("register.html")


# LOGIN
@app.route("/login", methods=["GET", "POST"])
def login():

    if "user_id" in session:
        return redirect(url_for("index"))

    if request.method == "POST":

        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        try:
            user = get_user_by_email(email)
        except PyMongoError as error:
            print("Login error:", error)
            flash("Database connection error.")
            return render_template("login.html")

        if user and check_password_hash(user["password_hash"], password):

            session.clear()
            session["user_id"] = str(user["_id"])
            session["username"] = user["username"]

            return redirect(url_for("index"))

        flash("Invalid email or password.")

    return render_template("login.html")


# LOGOUT
@app.route("/logout")
def logout():
    session.clear()
    flash("Logged out successfully.")
    return redirect(url_for("login"))


# HOME / RESUME ANALYZER
@app.route("/", methods=["GET", "POST"])
@login_required
def index():

    if request.method == "POST":

        resume = request.files.get("resume")
        job_description = request.form.get(
            "job_description", ""
        ).strip()

        if not resume or resume.filename == "":
            flash("Please select a PDF resume.")
            return redirect(url_for("index"))

        if not allowed_file(resume.filename):
            flash("Only PDF files are allowed.")
            return redirect(url_for("index"))

        if not job_description:
            flash("Please enter job description.")
            return redirect(url_for("index"))

        filename = secure_filename(resume.filename)

        unique_name = (
            datetime.now().strftime("%Y%m%d%H%M%S%f")
            + "_"
            + filename
        )

        path = os.path.join(
            app.config["UPLOAD_FOLDER"],
            unique_name
        )

        resume.save(path)

        try:

            result = analyze_resume(path, job_description)

            result["filename"] = filename
            result["created_at"] = datetime.now().strftime(
                "%d-%m-%Y %I:%M %p"
            )

            save_analysis(result, session["user_id"])

            return render_template(
                "result.html",
                result=result
            )

        except Exception as error:

            flash(f"Analysis error: {error}")
            return redirect(url_for("index"))

        finally:

            if os.path.exists(path):
                os.remove(path)

    return render_template(
        "index.html",
        username=session.get("username")
    )


# HISTORY
@app.route("/history")
@login_required
def history():

    records = get_history(session["user_id"])

    return render_template(
        "history.html",
        records=records
    )


if __name__ == "__main__":
    app.run(debug=True)
