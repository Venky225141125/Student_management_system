from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
import os
from datetime import datetime


app = Flask(__name__)
app.secret_key = 'your-secret-key-here'

# Get absolute path and handle spaces properly
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
DB_DIR = os.path.join(BASE_DIR, 'db')
DB_FILE = os.path.join(DB_DIR, 'student_mgmt.db')

print(f"Working directory: {BASE_DIR}")
print(f"Database directory: {DB_DIR}")
print(f"Database file: {DB_FILE}")

# Create db directory if it doesn't exist
try:
    if not os.path.exists(DB_DIR):
        os.makedirs(DB_DIR)
        print("Created db directory")
except Exception as e:
    print(f"Error creating directory: {e}")

# Use file:// URI format which handles spaces better
# Convert Windows backslashes to forward slashes for URI
db_uri_path = DB_FILE.replace('\\', '/')
app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{db_uri_path}'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

print(f"Database URI: {app.config['SQLALCHEMY_DATABASE_URI']}")

db = SQLAlchemy(app)

# --- Models ---
class Student(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    surname = db.Column(db.String(100), nullable=False)
    sex = db.Column(db.String(10), nullable=False)
    dob = db.Column(db.String(20), nullable=False)
    status = db.Column(db.String(50), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<Student {self.name} {self.surname}>'

# --- Routes ---
@app.route('/')
def index():
    try:
        total_students = Student.query.count()
    except Exception as e:
        print(f"Error counting students: {e}")
        total_students = 0
    return render_template('index.html', total_students=total_students)

@app.route('/students', methods=['GET'])
def students():
    try:
        all_students = Student.query.all()
    except Exception as e:
        print(f"Error fetching students: {e}")
        all_students = []
    return render_template('students.html', students=all_students, student_result=None, search_attempted=False)

@app.route('/students/search', methods=['POST'])
def search_student():
    search_query = request.form.get('search_query', '').strip()
    student_result = None
    search_attempted = True
    
    try:
        if search_query:
            if search_query.isdigit():
                student_result = Student.query.filter_by(id=int(search_query)).first()
            
            if not student_result:
                student_result = Student.query.filter(
                    (Student.name.ilike(f'%{search_query}%')) |
                    (Student.surname.ilike(f'%{search_query}%'))
                ).first()
        
        all_students = Student.query.all()
    except Exception as e:
        print(f"Error in search: {e}")
        all_students = []
    
    return render_template('students.html', students=all_students, student_result=student_result, search_attempted=search_attempted, search_query=search_query)

@app.route('/students/add', methods=['GET', 'POST'])
def add_student():
    if request.method == 'POST':
        try:
            name = request.form['name'].strip()
            surname = request.form['surname'].strip()
            sex = request.form['sex']
            dob = request.form['dob']
            status = request.form['status']
            
            if not all([name, surname, sex, dob, status]):
                flash('All fields are required!', 'error')
                return render_template('add_student.html')
            
            new_student = Student(name=name, surname=surname, sex=sex, dob=dob, status=status)
            db.session.add(new_student)
            db.session.commit()
            
            flash(f'Student {name} {surname} added successfully! ID: {new_student.id}', 'success')
            return redirect(url_for('students'))
            
        except Exception as e:
            db.session.rollback()
            flash('Error adding student. Please try again.', 'error')
            print(f"Error adding student: {e}")
    
    return render_template('add_student.html')

@app.route('/students/edit/<int:id>', methods=['GET', 'POST'])
def edit_student(id):
    try:
        student = Student.query.get_or_404(id)
    except Exception as e:
        print(f"Error finding student: {e}")
        flash('Student not found.', 'error')
        return redirect(url_for('students'))
    
    if request.method == 'POST':
        try:
            student.name = request.form['name'].strip()
            student.surname = request.form['surname'].strip()
            student.sex = request.form['sex']
            student.dob = request.form['dob']
            student.status = request.form['status']
            
            if not all([student.name, student.surname, student.sex, student.dob, student.status]):
                flash('All fields are required!', 'error')
                return render_template('edit_student.html', student=student)
            
            db.session.commit()
            flash(f'Student {student.name} {student.surname} updated successfully!', 'success')
            return redirect(url_for('students'))
            
        except Exception as e:
            db.session.rollback()
            flash('Error updating student. Please try again.', 'error')
            print(f"Error updating student: {e}")
    
    return render_template('edit_student.html', student=student)

@app.route('/students/delete/<int:id>')
def delete_student(id):
    try:
        student = Student.query.get_or_404(id)
        student_name = f"{student.name} {student.surname}"
        
        db.session.delete(student)
        db.session.commit()
        
        flash(f'Student {student_name} deleted successfully!', 'success')
        
    except Exception as e:
        db.session.rollback()
        flash('Error deleting student. Please try again.', 'error')
        print(f"Error deleting student: {e}")
    
    return redirect(url_for('students'))

# Test route to check database connection
@app.route('/test')
def test_database():
    try:
        # Simple test query
        count = db.session.execute('SELECT 1').fetchone()
        return "Database connection successful!"
    except Exception as e:
        return f"Database connection failed: {e}"

# --- Main ---
if __name__ == '__main__':
    print("Initializing database...")
    
    # First, try to create the database file manually
    try:
        import sqlite3
        conn = sqlite3.connect(DB_FILE)
        print(f"Created/connected to database: {DB_FILE}")
        conn.close()
    except Exception as e:
        print(f"Error creating database file: {e}")
    
    # Create database tables within application context
    with app.app_context():
        try:
            db.create_all()
            print("✅ Database tables created successfully!")
        except Exception as e:
            print(f"❌ Error creating database tables: {e}")
            
            # Try alternative approach
            print("Trying alternative database creation...")
            try:
                import sqlite3
                conn = sqlite3.connect(DB_FILE)
                cursor = conn.cursor()
                
                # Create student table manually
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS student (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        name VARCHAR(100) NOT NULL,
                        surname VARCHAR(100) NOT NULL,
                        sex VARCHAR(10) NOT NULL,
                        dob VARCHAR(20) NOT NULL,
                        status VARCHAR(50) NOT NULL,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                ''')
                
                conn.commit()
                conn.close()
                print("✅ Database table created with raw SQL!")
                
            except Exception as sql_e:
                print(f"❌ Raw SQL creation also failed: {sql_e}")
    
    print("Starting Flask application...")
    app.run(debug=True)