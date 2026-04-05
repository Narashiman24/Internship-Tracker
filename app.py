import os
from flask import Flask, render_template, request, redirect, session
from flask_mysqldb import MySQL
import MySQLdb.cursors
import bcrypt
from datetime import datetime
from dotenv import load_dotenv
from resume_utils import calculate_resume_score

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv('FLASK_SECRET_KEY', 'dev_key_change_in_production')

app.config['MYSQL_HOST'] = os.getenv('MYSQL_HOST', 'localhost')
app.config['MYSQL_USER'] = os.getenv('MYSQL_USER', 'root')
app.config['MYSQL_PASSWORD'] = os.getenv('MYSQL_PASSWORD', '')
app.config['MYSQL_DB'] = os.getenv('MYSQL_DB', 'internship_tracker')

mysql = MySQL(app)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        major = request.form['major']
        year = request.form['year']
        password = request.form['password'].encode('utf-8')
        hashed_pw = bcrypt.hashpw(password, bcrypt.gensalt())

        cursor = mysql.connection.cursor()
        cursor.execute("INSERT INTO Users (Name, Email, Password, Major, Year) VALUES (%s, %s, %s, %s, %s)",
                       (name, email, hashed_pw, major, year))
        mysql.connection.commit()
        return redirect('/login')
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password'].encode('utf-8')

        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        cursor.execute("SELECT * FROM Users WHERE Email = %s", (email,))
        user = cursor.fetchone()

        if user and bcrypt.checkpw(password, user['Password'].encode('utf-8')):
            session['user_id'] = user['User_ID']
            session['name'] = user['Name']
            return redirect('/dashboard')
        else:
            return 'Invalid credentials'
    return render_template('login.html')

@app.route('/dashboard', methods=['GET', 'POST'])
def dashboard():
    if 'user_id' not in session:
        return redirect('/login')

    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)

    query = """
        SELECT A.Application_ID, I.Title, C.Name AS Company, A.Status, A.Date_Applied, A.Resume_Score
        FROM Applications A
        JOIN Internships I ON A.Internship_ID = I.Internship_ID
        JOIN Companies C ON I.Company_ID = C.Company_ID
        WHERE A.User_ID = %s
    """
    filters = []
    params = [session['user_id']]

    # Check for filters
    if request.method == 'POST':
        status = request.form.get('status')
        company = request.form.get('company')
        title = request.form.get('title')

        if status and status != 'all':
            query += " AND A.Status = %s"
            params.append(status)

        if company:
            query += " AND C.Name LIKE %s"
            params.append(f"%{company}%")

        if title:
            query += " AND I.Title LIKE %s"
            params.append(f"%{title}%")

    cursor.execute(query, tuple(params))
    applications = cursor.fetchall()

    return render_template('dashboard.html', applications=applications)


@app.route('/add', methods=['GET', 'POST'])
def add_application():
    if 'user_id' not in session:
        return redirect('/login')

    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)

    if request.method == 'POST':
        title = request.form['title']
        description = request.form['description']
        deadline = request.form['deadline']
        company_name = request.form['company']
        status = request.form['status']
        resume_text = request.form['resume']
        today = datetime.today().date()

        # Check if company exists
        cursor.execute("SELECT Company_ID FROM Companies WHERE Name = %s", (company_name,))
        company = cursor.fetchone()

        if company:
            company_id = company['Company_ID']
        else:
            cursor.execute("INSERT INTO Companies (Name, Website, Industry) VALUES (%s, %s, %s)",
                           (company_name, '', ''))
            company_id = cursor.lastrowid

        # Insert internship
        cursor.execute("INSERT INTO Internships (Title, Description, Deadline, Company_ID) VALUES (%s, %s, %s, %s)",
                       (title, description, deadline, company_id))
        internship_id = cursor.lastrowid

        # Score the resume against the job description using TF-IDF cosine similarity
        score = calculate_resume_score(resume_text, description)

        # Insert application
        cursor.execute("""INSERT INTO Applications 
                          (User_ID, Internship_ID, Status, Date_Applied, Resume_Score) 
                          VALUES (%s, %s, %s, %s, %s)""",
                       (session['user_id'], internship_id, status, today, score))

        mysql.connection.commit()
        cursor.close()

        return redirect('/dashboard')

    return render_template('add_application.html')



@app.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit_application(id):
    if 'user_id' not in session:
        return redirect('/login')

    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    if request.method == 'POST':
        status = request.form['status']
        cursor.execute("UPDATE Applications SET Status = %s WHERE Application_ID = %s AND User_ID = %s",
                       (status, id, session['user_id']))
        mysql.connection.commit()
        return redirect('/dashboard')

    cursor.execute("SELECT * FROM Applications WHERE Application_ID = %s AND User_ID = %s", (id, session['user_id']))
    app_data = cursor.fetchone()
    return render_template('edit_application.html', app=app_data)

@app.route('/delete/<int:id>')
def delete_application(id):
    if 'user_id' not in session:
        return redirect('/login')

    cursor = mysql.connection.cursor()
    cursor.execute("DELETE FROM Applications WHERE Application_ID = %s AND User_ID = %s", (id, session['user_id']))
    mysql.connection.commit()
    return redirect('/dashboard')

@app.route('/logout')
def logout():
    session.clear()
    return redirect('/')

if __name__ == '__main__':
    debug_mode = os.getenv('FLASK_DEBUG', 'false').lower() == 'true'
    app.run(debug=debug_mode)
