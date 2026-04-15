from flask import Flask, render_template, request, redirect, url_for, session, flash, send_from_directory
import sqlite3
import os
import re
from werkzeug.utils import secure_filename
from datetime import datetime
               
app = Flask(__name__)
app.secret_key = 'your_secret_key_here'  # Change this to a random secret key
 
# Database setup
DATABASE = 'village_management.db'

def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with app.app_context():
        db = get_db()
        # Check if media table exists and has old schema
        try:
            db.execute('SELECT description FROM media LIMIT 1')
        except sqlite3.OperationalError:
            # Old schema, recreate table
            db.execute('DROP TABLE IF EXISTS media')
        
        db.execute('''CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )''')
        db.execute('''CREATE TABLE IF NOT EXISTS members (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            gender TEXT NOT NULL,
            age INTEGER,
            dob TEXT,
            aadhar TEXT UNIQUE,
            pan TEXT,
            address TEXT
        )''')
        db.execute('''CREATE TABLE IF NOT EXISTS media (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            file_name TEXT NOT NULL,
            description TEXT NOT NULL
        )''')
        db.execute('''CREATE TABLE IF NOT EXISTS works (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT NOT NULL,
            status TEXT NOT NULL,
            date TEXT NOT NULL,
            file_name TEXT
        )''')
        # Insert default user if not exists
        db.execute('INSERT OR IGNORE INTO users (username, password) VALUES (?, ?)', ('admin', 'password'))
        db.commit()

# Initialize database
init_db()

# Routes
@app.route('/')
def index():
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        db = get_db()
        user = db.execute('SELECT * FROM users WHERE username = ? AND password = ?', (username, password)).fetchone()
        if user:
            session['user_id'] = user['id']
            return redirect(url_for('home'))
        else:
            flash('Invalid username or password')
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.pop('user_id', None)
    return redirect(url_for('login'))

@app.route('/home')
def home():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    db = get_db()
    total_members = db.execute('SELECT COUNT(*) FROM members').fetchone()[0]
    male_count = db.execute('SELECT COUNT(*) FROM members WHERE gender = "Male"').fetchone()[0]
    female_count = db.execute('SELECT COUNT(*) FROM members WHERE gender = "Female"').fetchone()[0]
    children_count = db.execute('SELECT COUNT(*) FROM members WHERE age < 18').fetchone()[0]
    media_files = db.execute('SELECT * FROM media').fetchall()
    return render_template('home.html', total_members=total_members, male_count=male_count, female_count=female_count, children_count=children_count, media_files=media_files)

@app.route('/add_member', methods=['GET', 'POST'])
def add_member():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    if request.method == 'POST':
        name = request.form['name']
        gender = request.form['gender']
        age = request.form.get('age')
        dob = request.form.get('dob')
        aadhar = request.form['aadhar']
        pan = request.form.get('pan')
        address = request.form['address']

        # Validation
        if not re.match(r'^\d{12}$', aadhar):
            flash('Aadhar must be 12 digits')
            return redirect(url_for('add_member'))
        if pan and not re.match(r'^[A-Z]{5}[0-9]{4}[A-Z]{1}$', pan):
            flash('Invalid PAN format')
            return redirect(url_for('add_member'))

        # Check for duplicate Aadhar
        db = get_db()
        existing = db.execute('SELECT * FROM members WHERE aadhar = ?', (aadhar,)).fetchone()
        if existing:
            flash('Aadhar already exists')
            return redirect(url_for('add_member'))

        db.execute('INSERT INTO members (name, gender, age, dob, aadhar, pan, address) VALUES (?, ?, ?, ?, ?, ?, ?)',
                   (name, gender, age, dob, aadhar, pan, address))
        db.commit()
        flash('Member added successfully')
        return redirect(url_for('home'))
    return render_template('add_member.html')

@app.route('/members')
def members():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    search = request.args.get('search', '')
    db = get_db()
    if search:
        members_list = db.execute('SELECT * FROM members WHERE name LIKE ? OR aadhar LIKE ?', ('%' + search + '%', '%' + search + '%')).fetchall()
    else:
        members_list = db.execute('SELECT * FROM members').fetchall()
    return render_template('members.html', members=members_list, search=search)

@app.route('/media', methods=['GET', 'POST'])
def media():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    if request.method == 'POST':
        file = request.files['file']
        description = request.form['description']
        if file and description.strip():
            filename = secure_filename(file.filename)
            file_path = os.path.join('static', 'uploads', filename)
            file.save(file_path)
            db = get_db()
            db.execute('INSERT INTO media (file_name, description) VALUES (?, ?)', (filename, description))
            db.commit()
            flash('File uploaded successfully')
        else:             
            flash('File and description are required')
        return redirect(url_for('media'))
    db = get_db()        
    media_files = db.execute('SELECT * FROM media').fetchall()
    return render_template('media.html', media_files=media_files)
                         
@app.route('/delete-media/<int:id>')
def delete_media(id):        
    if 'user_id' not in session:
        return redirect(url_for('login'))
    db = get_db()             
    media = db.execute('SELECT * FROM media WHERE id = ?', (id,)).fetchone()
    if media:                    
        # Delete file
        file_path = os.path.join('static', 'uploads', media['file_name'])
        if os.path.exists(file_path):
            os.remove(file_path)
        # Delete record
        db.execute('DELETE FROM media WHERE id = ?', (id,))
        db.commit()
    return redirect(url_for('media'))
                                                                                                          
@app.route('/delete-member/<int:id>')
def delete_member(id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    db = get_db()
    db.execute('DELETE FROM members WHERE id = ?', (id,))
    db.commit()
    return redirect(url_for('members'))
                        
@app.route('/add-work', methods=['GET', 'POST'])
def add_work():       
    if 'user_id' not in session:
        return redirect(url_for('login'))
    if request.method == 'POST':
        title = request.form['title']
        description = request.form['description']
        status = request.form['status']
        date = request.form['date']
        file = request.files.get('file')
        file_name = None
        if file and file.filename:
            filename = secure_filename(file.filename)
            file_path = os.path.join('static', 'uploads', filename)
            file.save(file_path)
            file_name = filename
        elif status == 'done':
            flash('Image is required for completed work')
            return redirect(url_for('add_work'))
                                                
        db = get_db()
        db.execute('INSERT INTO works (title, description, status, date, file_name) VALUES (?, ?, ?, ?, ?)',
                   (title, description, status, date, file_name))
        db.commit()
        flash('Work added successfully')
        return redirect(url_for('works'))
    return render_template('add_work.html')
            
@app.route('/works')
def works():        
    if 'user_id' not in session:
        return redirect(url_for('login'))
    db = get_db()     
    pending_works = db.execute('SELECT * FROM works WHERE status = "pending" ORDER BY date DESC').fetchall()
    done_works = db.execute('SELECT * FROM works WHERE status = "done" ORDER BY date DESC').fetchall()
    return render_template('works.html', pending_works=pending_works, done_works=done_works)
                                   
@app.route('/delete-work/<int:id>')
def delete_work(id):            
    if 'user_id' not in session:
        return redirect(url_for('login'))
    db = get_db()
    work = db.execute('SELECT * FROM works WHERE id = ?', (id,)).fetchone()
    if work and work['file_name']:
        file_path = os.path.join('static', 'uploads', work['file_name'])
        if os.path.exists(file_path):
            os.remove(file_path)
    db.execute('DELETE FROM works WHERE id = ?', (id,))
    db.commit()
    return redirect(url_for('works'))
                             
@app.route('/static/uploads/<filename>')
def uploaded_file(filename):
    return send_from_directory('static/uploads', filename)

if __name__ == '__main__':
    app.run(debug=True)
    
    
    
    
    