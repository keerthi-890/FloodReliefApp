from flask import Flask, render_template, request, redirect, url_for, flash
import os
from werkzeug.utils import secure_filename

# Try to ensure MySQLdb is available; fallback to pymysql if needed
try:
    import MySQLdb
except Exception:
    import pymysql
    pymysql.install_as_MySQLdb()
    import MySQLdb

from flask_mysqldb import MySQL
import MySQLdb.cursors

app = Flask(__name__)
app.secret_key = "replace-with-a-random-secret"  # for flash messages

# Upload config
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
UPLOAD_FOLDER = os.path.join(BASE_DIR, 'static', 'images')
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}

# MySQL config (XAMPP defaults)
app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = ''   # if you set a password in XAMPP, put it here
app.config['MYSQL_DB'] = 'floodmanagement'

mysql = MySQL(app)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/')
def index():
    return render_template('index.html')

# Home page form routing (buttons in index)
@app.route('/indexpage', methods=['GET', 'POST'])
def indexpage():
    if request.method == 'POST':
        button = request.form.get('Submit')
        if button == 'HOME':
            return redirect(url_for('index'))
        elif button == 'REGISTRATION':
            return redirect(url_for('register'))
        elif button == 'USER LOGIN':
            return redirect(url_for('userlogin'))
        elif button == 'VOLUNTEER':
            return redirect(url_for('volunteerlogin'))
    return redirect(url_for('index'))

# Register new user
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form.get('name')
        area = request.form.get('area')
        location = request.form.get('location')
        country = request.form.get('country')
        person = request.form.get('type')
        contact = request.form.get('contact')
        email = request.form.get('email')
        password = request.form.get('password')

        try:
            cursor = mysql.connection.cursor()
            sql = "INSERT INTO registeruser(name,area,location,country,type,contact,email,password) VALUES(%s,%s,%s,%s,%s,%s,%s,%s)"
            cursor.execute(sql, (name, area, location, country, person, contact, email, password))
            mysql.connection.commit()
            cursor.close()
            flash('Registration successful', 'success')
            return redirect(url_for('userlogin'))
        except Exception as e:
            flash(f'Error: {e}', 'danger')
            return render_template('register.html')
    return render_template('register.html')

# User login
@app.route('/userlogin', methods=['GET', 'POST'])
def userlogin():
    if request.method == 'POST':
        uname = request.form.get('username')
        upass = request.form.get('password')
        try:
            cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
            cursor.execute("SELECT * FROM registeruser WHERE name=%s AND password=%s", (uname, upass))
            user = cursor.fetchone()
            cursor.close()
            if user:
                return redirect(url_for('user_main'))
            else:
                flash('Invalid credentials', 'danger')
        except Exception as e:
            flash(f'Error: {e}', 'danger')
    return render_template('userlogin.html')

# Volunteer login
@app.route('/volunteerlogin', methods=['GET', 'POST'])
def volunteerlogin():
    if request.method == 'POST':
        uname = request.form.get('username')
        upass = request.form.get('password')
        # For simplicity, use the same table; ideally volunteers are separate
        try:
            cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
            cursor.execute("SELECT * FROM registeruser WHERE name=%s AND password=%s", (uname, upass))
            user = cursor.fetchone()
            cursor.close()
            if user:
                return redirect(url_for('emergencymain'))
            else:
                flash('Invalid credentials', 'danger')
        except Exception as e:
            flash(f'Error: {e}', 'danger')
    return render_template('volunteerlogin.html')

# User main activity
@app.route('/user_main', methods=['GET', 'POST'])
def user_main():
    if request.method == 'POST':
        button = request.form.get('Submit')
        if button == 'Emergency Help Request':
            return redirect(url_for('emergencyhelprequest'))
        elif button == 'Emergency Contacts and Services Directory':
            return redirect(url_for('emergencyservices'))
        elif button == 'Status':
            return redirect(url_for('status'))
        elif button == 'Flood alertment feature':
            return redirect(url_for('floodalertment'))
        elif button == 'View Report':
            return redirect(url_for('report'))
    return render_template('user_main.html')

# Emergency help request
@app.route('/emergencyhelprequest', methods=['GET', 'POST'])
def emergencyhelprequest():
    if request.method == 'POST':
        name = request.form.get('name')
        area = request.form.get('area')
        location = request.form.get('location')
        country = request.form.get('country')
        hlp = request.form.get('help')
        contact = request.form.get('contact')
        email = request.form.get('email')
        file = request.files.get('image')

        filename = None
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            save_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(save_path)

        try:
            cursor = mysql.connection.cursor()
            sql = "INSERT INTO emergencyhelp(name,area,location,country,help,contact,email,imagefile) VALUES(%s,%s,%s,%s,%s,%s,%s,%s)"
            cursor.execute(sql, (name, area, location, country, hlp, contact, email, filename))
            mysql.connection.commit()
            cursor.close()
            flash('Help request submitted', 'success')
            return redirect(url_for('user_main'))
        except Exception as e:
            flash(f'Error: {e}', 'danger')

    return render_template('emergencyhelprequest.html')

# Emergency services (insert)
@app.route('/emergencyservices', methods=['GET', 'POST'])
def emergencyservices():
    if request.method == 'POST':
        name = request.form.get('name')
        area = request.form.get('area')
        hlp = request.form.get('help')
        contact = request.form.get('contact')
        try:
            cursor = mysql.connection.cursor()
            sql = "INSERT INTO emergencycontact(name,area,help,conatact) VALUES(%s,%s,%s,%s)"
            cursor.execute(sql, (name, area, hlp, contact))
            mysql.connection.commit()
            cursor.close()
            flash('Contact added', 'success')
            return redirect(url_for('user_main'))
        except Exception as e:
            flash(f'Error: {e}', 'danger')
    return render_template('emergencyservices.html')

# Status - view emergency help requests (public)
@app.route('/status')
def status():
    try:
        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        cursor.execute("SELECT * FROM emergencyhelp ORDER BY id DESC")
        entries = cursor.fetchall()
        cursor.close()
    except Exception as e:
        flash(f'Error: {e}', 'danger')
        entries = []
    return render_template('status.html', users=entries)

# Flood alertment - store flood details
@app.route('/floodalertment', methods=['GET', 'POST'])
def floodalertment():
    if request.method == 'POST':
        area = request.form.get('area')
        state = request.form.get('state')
        country = request.form.get('country')
        date = request.form.get('date')
        month = request.form.get('month')
        alert = request.form.get('alert')
        try:
            cursor = mysql.connection.cursor()
            sql = "INSERT INTO flooddetails(area,state,country,date,month,alert) VALUES(%s,%s,%s,%s,%s,%s)"
            cursor.execute(sql, (area, state, country, date, month, alert))
            mysql.connection.commit()
            cursor.close()
            flash('Flood info saved', 'success')
            return redirect(url_for('user_main'))
        except Exception as e:
            flash(f'Error: {e}', 'danger')
    return render_template('floodalertment.html')

# View report (flooddetails)
@app.route('/report')
def report():
    try:
        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        cursor.execute("SELECT * FROM flooddetails ORDER BY id DESC")
        reports = cursor.fetchall()
        cursor.close()
    except Exception as e:
        flash(f'Error: {e}', 'danger')
        reports = []
    return render_template('report.html', users=reports)

# Emergency team main page (for volunteers)
@app.route('/emergencymain', methods=['GET', 'POST'])
def emergencymain():
    if request.method == 'POST':
        button = request.form.get('Submit')
        if button == 'Help Request':
            return redirect(url_for('viewhelprequest'))
        elif button == 'Help Status':
            return redirect(url_for('helpstatus'))
        elif button == 'Location Track':
            return redirect(url_for('locationtracking'))
        elif button == 'Report':
            return redirect(url_for('report'))
    return render_template('emergencymain.html')

# View help request - list emergencyhelp
@app.route('/viewhelprequest')
def viewhelprequest():
    try:
        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        cursor.execute("SELECT * FROM emergencyhelp ORDER BY id DESC")
        users = cursor.fetchall()
        cursor.close()
    except Exception as e:
        flash(f'Error: {e}', 'danger')
        users = []
    return render_template('viewhelprequest.html', users=users)

# Help status (same as viewhelprequest, but different template)
@app.route('/helpstatus')
def helpstatus():
    try:
        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        cursor.execute("SELECT * FROM emergencyhelp ORDER BY id DESC")
        users = cursor.fetchall()
        cursor.close()
    except Exception as e:
        flash(f'Error: {e}', 'danger')
        users = []
    return render_template('helpstatus.html', users=users)

# Location tracking (filter by location)
@app.route('/locationtracking', methods=['GET', 'POST'])
def locationtracking():
    users = []
    if request.method == 'POST':
        loc = request.form.get('location')
        try:
            cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
            cursor.execute("SELECT * FROM emergencyhelp WHERE location=%s ORDER BY id DESC", (loc,))
            users = cursor.fetchall()
            cursor.close()
        except Exception as e:
            flash(f'Error: {e}', 'danger')
    return render_template('locationtracking.html', users=users)

# Location details page (list)
@app.route('/locationdetails')
def locationdetails():
    try:
        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        cursor.execute("SELECT * FROM emergencyhelp ORDER BY id DESC")
        users = cursor.fetchall()
        cursor.close()
    except Exception as e:
        flash(f'Error: {e}', 'danger')
        users = []
    return render_template('locationdetails.html', users=users)

if __name__ == '__main__':
    # debug True for development
    app.run(debug=True)
