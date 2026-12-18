from flask import Blueprint, render_template, request, redirect, url_for, session, flash

from database.db_connection import get_connection

from werkzeug.security import generate_password_hash, check_password_hash


auth = Blueprint('auth', __name__)


# REGISTER
@auth.route('/register', methods=['GET', 'POST'])
def register():

    if request.method == 'POST':

        name = request.form['name']
        email = request.form['email']
        password = request.form['password']

        hashed_password = generate_password_hash(password)

        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute(
            "SELECT user_id FROM users WHERE email = %s",
            (email,)
        )

        existing_user = cursor.fetchone()

        if existing_user:

            cursor.close()
            connection.close()

            flash("Email already registered!")

            return redirect(url_for('auth.register'))

        cursor.execute(
            "INSERT INTO users (name, email, password) VALUES (%s, %s, %s)",
            (name, email, hashed_password)
        )

        connection.commit()

        cursor.close()
        connection.close()

        flash("Registration successful! Please login.")

        return redirect(url_for('auth.login'))

    return render_template('register.html')


# LOGIN
@auth.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        email = request.form['email']
        password = request.form['password']

        connection = get_connection()
        cursor = connection.cursor(dictionary=True)

        cursor.execute(
            "SELECT * FROM users WHERE email = %s",
            (email,)
        )

        user = cursor.fetchone()

        cursor.close()
        connection.close()

        if user and check_password_hash(user['password'], password):

            session['user_id'] = user['user_id']
            session['user_name'] = user['name']

            return redirect(url_for('home'))

        else:

            flash("Invalid email or password!")

    return render_template('login.html')


# LOGOUT
@auth.route('/logout')
def logout():

    session.clear()

    return redirect(url_for('auth.login'))