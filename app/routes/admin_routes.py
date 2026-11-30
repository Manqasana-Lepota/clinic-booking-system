from flask import Blueprint, render_template, session, redirect, url_for
from app import mysql

admin_bp = Blueprint('admin', __name__)


@admin_bp.route('/admin/dashboard')
def dashboard():

    # Check if user is logged in
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))

    # Check if user is admin
    if session.get('role') != 'admin':
        return redirect(url_for('auth.login'))

    cursor = mysql.connection.cursor()

    # ---------------------------------
    # Total Doctors
    # ---------------------------------

    cursor.execute("""
    SELECT COUNT(*) AS total
    FROM users u
    JOIN roles r ON r.id = u.role_id
    WHERE r.name = 'doctor'
    """)
    doctors = cursor.fetchone()['total']

    # ---------------------------------
    # Total Patients
    # ---------------------------------
    cursor.execute("""
    SELECT COUNT(*) AS total
    FROM users u
    JOIN roles r ON r.id = u.role_id
    WHERE r.name = 'patient'
    """)
    patients = cursor.fetchone()['total']

    # ---------------------------------
    # Total Appointments
    # ---------------------------------
    cursor.execute("""
        SELECT COUNT(*) AS total
        FROM appointments
    """)
    appointments = cursor.fetchone()['total']

    # ---------------------------------
    # Today's Appointment Count
    # ---------------------------------

    cursor.execute("""
    SELECT COUNT(*) AS total
    FROM appointments
    WHERE appointment_date = CURDATE()
    """)
    today = cursor.fetchone()['total']

    # ---------------------------------
    # Pending Appointments
    # ---------------------------------
    cursor.execute("""
    SELECT COUNT(*) AS total
    FROM appointments
    WHERE status = 'pending'
    """)
    pending = cursor.fetchone()['total']

    # ---------------------------------
    # Approved Appointments
    # ---------------------------------
    cursor.execute("""
    SELECT COUNT(*) AS total
    FROM appointments
    WHERE status = 'approved'
    """)
    approved = cursor.fetchone()['total']

    # ---------------------------------
    # Completed Appointments
    # ---------------------------------
    cursor.execute("""
    SELECT COUNT(*) AS total
    FROM appointments
    WHERE status = 'completed'
    """)
    completed = cursor.fetchone()['total']

    # ---------------------------------
    # Rejected Appointments
    # ---------------------------------
    cursor.execute("""
    SELECT COUNT(*) AS total
    FROM appointments
    WHERE status = 'rejected'
    """)
    rejected = cursor.fetchone()['total']


    # ---------------------------------
    # Today Schedule Appointments
    # ---------------------------------

    cursor.execute("""
    SELECT
        u.full_name AS patient_name,
        u_doctor.full_name AS doctor_name,
        a.appointment_time,
        a.status
    FROM appointments a
    JOIN patients p ON a.patient_id = p.id
    JOIN users u ON p.user_id = u.id
    JOIN doctors d ON a.doctor_id = d.id
    JOIN users u_doctor ON d.user_id = u_doctor.id
    WHERE a.appointment_date = CURDATE()
    ORDER BY a.appointment_time
    """)
    today_schedule = cursor.fetchall()

    # ---------------------------------
    # Recent Appointments
    # ---------------------------------
    cursor.execute("""
    SELECT
        u_patient.full_name AS patient_name,
        u_doctor.full_name AS doctor_name,
        a.appointment_date,
        a.appointment_time,
        a.status
    FROM appointments a
    JOIN patients p ON a.patient_id = p.id
    JOIN users u_patient ON p.user_id = u_patient.id
    JOIN doctors d ON a.doctor_id = d.id
    JOIN users u_doctor ON d.user_id = u_doctor.id
    ORDER BY a.created_at DESC
    LIMIT 5
    """)
    recent_appointments = cursor.fetchall()

    cursor.close()
    return render_template(
    "admin/dashboard.html",
    doctors=doctors,
    patients=patients,
    appointments=appointments,
    today=today,
    pending=pending,
    approved=approved,
    completed=completed,
    rejected=rejected,
    today_schedule=today_schedule,
    recent_appointments=recent_appointments
) 