from flask import Flask, render_template, redirect, url_for, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_bcrypt import Bcrypt
from flask_login import (
    LoginManager, login_user, logout_user,
    login_required, current_user
)

# ─────────────────────────────────────────────
#  APP CONFIGURATION
# ─────────────────────────────────────────────

app = Flask(__name__)
app.config["SECRET_KEY"]              = "lenox-secret-key-2024"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///auth.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db            = SQLAlchemy(app)
migrate       = Migrate(app, db)
bcrypt        = Bcrypt(app)
login_manager = LoginManager(app)

# Where Flask-Login redirects unauthenticated users
login_manager.login_view         = "login"
login_manager.login_message      = "Please log in to access this page."
login_manager.login_message_category = "warning"

from models import User
from forms import SignUpForm, LoginForm

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


# ─────────────────────────────────────────────
#  MRO DEMO ROUTE
#  Shows the Method Resolution Order in the browser
# ─────────────────────────────────────────────

@app.route("/mro")
def mro_demo():
    """
    Demonstrates MRO — the order Python searches classes
    when resolving a method call on the User model.
    """
    mro_chain  = [cls.__name__ for cls in User.__mro__]
    user_demo  = User(username="demo", email="demo@demo.com", password="x")
    description = user_demo.describe()
    return jsonify({
        "MRO_chain":   mro_chain,
        "describe()":  description,
        "explanation": (
            "Python searches User first, then TimestampMixin, "
            "then BaseEntity, then db.Model, then UserMixin, "
            "then object. super() calls the NEXT class in this chain."
        )
    })


# ─────────────────────────────────────────────
#  PUBLIC ROUTES
# ─────────────────────────────────────────────

# RESTful Route 1 — Home (public)
@app.route("/")
def home():
    return render_template("home.html")


# RESTful Route 2 — Sign Up (GET shows form, POST creates user)
@app.route("/signup", methods=["GET", "POST"])
def signup():
    # Redirect already-logged-in users away from signup
    if current_user.is_authenticated:
        return redirect(url_for("dashboard"))

    form = SignUpForm()

    if form.validate_on_submit():
        hashed_pw = bcrypt.generate_password_hash(
            form.password.data
        ).decode("utf-8")

        new_user = User(
            username = form.username.data,
            email    = form.email.data,
            password = hashed_pw
        )
        db.session.add(new_user)
        db.session.commit()
        return redirect(url_for("login"))

    return render_template("signup.html", form=form)


# RESTful Route 3 — Login (GET shows form, POST authenticates)
@app.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("dashboard"))

    form = LoginForm()

    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()

        if user and bcrypt.check_password_hash(user.password, form.password.data):
            login_user(user)
            # Redirect to the page they originally wanted (if any)
            next_page = request.args.get("next")
            return redirect(next_page or url_for("dashboard"))
        else:
            form.email.errors.append("Invalid email or password")

    return render_template("login.html", form=form)


# RESTful Route 4 — Logout
@app.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("login"))


# ─────────────────────────────────────────────
#  PROTECTED ROUTES — login required
# ─────────────────────────────────────────────

# RESTful Route 5 — Dashboard (protected)
@app.route("/dashboard")
@login_required
def dashboard():
    return render_template("dashboard.html", user=current_user)


# RESTful Route 6 — Profile (protected)
@app.route("/profile")
@login_required
def profile():
    return render_template("profile.html", user=current_user)


# ─────────────────────────────────────────────
#  API ENDPOINTS — User model exposed as JSON
# ─────────────────────────────────────────────

# API Route 1 — GET all users
@app.route("/api/users", methods=["GET"])
@login_required
def api_get_users():
    """
    RESTful API endpoint — returns all users as JSON.
    Protected: must be logged in to access.
    """
    users = User.query.all()
    return jsonify({
        "status": "success",
        "count":  len(users),
        "users":  [u.to_dict() for u in users]
    }), 200


# API Route 2 — GET single user by ID
@app.route("/api/users/<int:id>", methods=["GET"])
@login_required
def api_get_user(id):
    """
    RESTful API endpoint — returns a single user by ID.
    Returns 404 JSON if user not found.
    """
    user = User.query.get(id)
    if not user:
        return jsonify({"status": "error", "message": "User not found"}), 404
    return jsonify({"status": "success", "user": user.to_dict()}), 200


# API Route 3 — DELETE user by ID (Admin action demo)
@app.route("/api/users/<int:id>", methods=["DELETE"])
@login_required
def api_delete_user(id):
    """
    RESTful API endpoint — deletes a user by ID.
    Only the logged-in user can delete their own account.
    """
    user = User.query.get(id)
    if not user:
        return jsonify({"status": "error", "message": "User not found"}), 404

    if current_user.id != user.id:
        return jsonify({"status": "error", "message": "Unauthorized"}), 403

    db.session.delete(user)
    db.session.commit()
    return jsonify({"status": "success", "message": f"User {id} deleted"}), 200


# ─────────────────────────────────────────────
#  RUN
# ─────────────────────────────────────────────

if __name__ == "__main__":
    app.run(debug=True)
