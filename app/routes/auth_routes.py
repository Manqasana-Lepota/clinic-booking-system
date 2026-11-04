from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from app import mysql
from werkzeug.security import generate_password_hash, check_password_hash
from MySQLdb import IntegrityError

auth_bp = Blueprint('auth', __name__)

# Admin is intentionally excluded from public registration
ALLOWED_ROLES = {'patient', 'doctor'}

ROLE_REDIRECTS = {
    'admin': 'admin.dashboard',
    'doctor': 'doctor_dashboard.dashboard',
    'patient': 'patient_dashboard.dashboard',
}


@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        role = request.form.get('role', '')

        if not name or not email or not password:
            flash("Please fill in all fields.", "danger")
            return redirect(url_for('auth.register'))

        if len(name) > 100 or len(email) > 150:
            flash("Name or email is too long.", "danger")
            return redirect(url_for('auth.register'))

        if role not in ALLOWED_ROLES:
            flash("Please select a valid role.", "danger")
            return redirect(url_for('auth.register'))

        if len(password) < 8:
            flash("Password must be at least 8 characters.", "danger")
            return redirect(url_for('auth.register'))

        hashed_password = generate_password_hash(password)

        cursor = mysql.connection.cursor()
        try:
            cursor.execute(
                "INSERT INTO users (name, email, password, role) VALUES (%s, %s, %s, %s)",
                (name, email, hashed_password, role)
            )
            user_id = cursor.lastrowid

            # Create the matching profile row
            if role == 'patient':
                cursor.execute("INSERT INTO patients (user_id) VALUES (%s)", (user_id,))
            elif role == 'doctor':
                cursor.execute("INSERT INTO doctors (user_id) VALUES (%s)", (user_id,))

            mysql.connection.commit()

        except IntegrityError as e:
            mysql.connection.rollback()
            if e.args[0] == 1062:
                flash("Email is already registered. Please log in.", "warning")
            else:
                print("REGISTER ERROR:", e)   # temporary, shows the real cause
                flash("Registration failed. Please try again.", "danger")
            return redirect(url_for('auth.register'))

        except Exception as e:
            mysql.connection.rollback()
            print("REGISTER ERROR:", e)
            flash("Registration failed. Please try again.", "danger")
            return redirect(url_for('auth.register'))

        finally:
            cursor.close()

        flash("Registration successful! Please log in.", "success")
        return redirect(url_for('auth.login'))

    return render_template('register.html')


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():

    if session.get('role') in ROLE_REDIRECTS:
        return redirect(url_for(ROLE_REDIRECTS[session['role']]))

    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')

        if not email or not password:
            flash("Please enter your email and password.", "danger")
            return redirect(url_for('auth.login'))

        cursor = mysql.connection.cursor()
        try:
            cursor.execute(
                "SELECT id, name, password, role FROM users WHERE email = %s",
                (email,)
            )
            user = cursor.fetchone()
        finally:
            cursor.close()

        if not user or not check_password_hash(user['password'], password):
            flash("Invalid email or password.", "danger")
            return redirect(url_for('auth.login'))

        endpoint = ROLE_REDIRECTS.get(user['role'])
        if endpoint is None:
            flash("Invalid user role.", "danger")
            return redirect(url_for('auth.login'))

        session.clear()
        session['user_id'] = user['id']
        session['role'] = user['role']
        session['user_name'] = user['name']

        return redirect(url_for(endpoint))

    return render_template('login.html')


@auth_bp.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('auth.login'))