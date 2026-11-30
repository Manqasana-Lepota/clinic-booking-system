
from flask import (
    Blueprint, render_template, request,
    redirect, url_for, session, flash
)
from app import mysql
from werkzeug.security import generate_password_hash, check_password_hash
from MySQLdb import IntegrityError

auth_bp = Blueprint('auth', __name__)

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

        # Only patients can register publicly.
        # Never trust a role submitted by the browser.
        role = 'patient'

        if not name or not email or not password:
            flash("Please fill in all fields.", "danger")
            return redirect(url_for('auth.register'))

        if len(name) > 100 or len(email) > 100:
            flash("Name or email is too long.", "danger")
            return redirect(url_for('auth.register'))

        if len(password) < 8:
            flash("Password must be at least 8 characters.", "danger")
            return redirect(url_for('auth.register'))

        hashed_password = generate_password_hash(password)

        cursor = mysql.connection.cursor()

        try:
            # Find the patient role ID.
            cursor.execute(
                "SELECT id FROM roles WHERE name = %s",
                (role,)
            )

            role_record = cursor.fetchone()

            if not role_record:
                flash("Patient role is not configured.", "danger")
                return redirect(url_for('auth.register'))

            role_id = role_record['id']

            # Create the user account.
            cursor.execute(
                """
                INSERT INTO users
                    (full_name, email, password, role_id)
                VALUES (%s, %s, %s, %s)
                """,
                (name, email, hashed_password, role_id)
            )

            user_id = cursor.lastrowid

            # Create the patient profile.
            cursor.execute(
                "INSERT INTO patients (user_id) VALUES (%s)",
                (user_id,)
            )

            mysql.connection.commit()

        except IntegrityError as e:
            mysql.connection.rollback()

            if e.args[0] == 1062:
                flash(
                    "Email is already registered. Please log in.",
                    "warning"
                )
            else:
                print("REGISTER ERROR:", e)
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
        return redirect(
            url_for(ROLE_REDIRECTS[session['role']])
        )

    if request.method == 'POST':

        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')

        if not email or not password:
            flash(
                "Please enter your email and password.",
                "danger"
            )
            return redirect(url_for('auth.login'))

        cursor = mysql.connection.cursor()

        try:
            cursor.execute(
                """
                SELECT
                    u.id,
                    u.full_name,
                    u.password,
                    r.name AS role_name
                FROM users u
                INNER JOIN roles r ON r.id = u.role_id
                WHERE u.email = %s
                """,
                (email,)
            )

            user = cursor.fetchone()

        finally:
            cursor.close()

        if not user or not check_password_hash(
            user['password'], password
        ):
            flash("Invalid email or password.", "danger")
            return redirect(url_for('auth.login'))

        role = user['role_name']
        endpoint = ROLE_REDIRECTS.get(role)

        if endpoint is None:
            flash("Invalid user role.", "danger")
            return redirect(url_for('auth.login'))

        session.clear()

        session['user_id'] = user['id']
        session['role'] = role
        session['user_name'] = user['full_name']

        return redirect(url_for(endpoint))

    return render_template('login.html')


@auth_bp.route('/logout')
def logout():

    session.clear()

    flash("You have been logged out.", "success")

    return redirect(url_for('auth.login'))
