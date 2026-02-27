from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.secret_key = "your_secret_key"

# Database configuration
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///employees.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# Employee model
class Employee(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    emp_id = db.Column(db.String(20), unique=True, nullable=False)
    name = db.Column(db.String(100), nullable=False)
    age = db.Column(db.Integer, nullable=False)
    salary = db.Column(db.Float, nullable=False)

# Create database tables safely with app context
with app.app_context():
    db.create_all()


# Hard-coded admin credentials
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "admin123"

# Routes
@app.route('/')
def home():
    return redirect(url_for('login'))

@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            session['admin_logged_in'] = True
            return redirect(url_for('admin'))
        else:
            flash("Invalid username or password!", "error")
    return render_template('login.html')

@app.route('/admin')
def admin():
    if not session.get('admin_logged_in'):
        flash("Please login first!", "error")
        return redirect(url_for('login'))
    employees = Employee.query.all()
    return render_template('admin.html', employees=employees)

@app.route('/add', methods=['GET','POST'])
def add_employee():
    if not session.get('admin_logged_in'):
        return redirect(url_for('login'))
    if request.method == 'POST':
        emp = Employee(
            emp_id=request.form['emp_id'],
            name=request.form['name'],
            age=request.form['age'],
            salary=request.form['salary']
        )
        db.session.add(emp)
        db.session.commit()
        flash("Employee added successfully!", "success")
        return redirect(url_for('admin'))
    return render_template('add_employee.html')

@app.route('/edit/<int:id>', methods=['GET','POST'])
def edit_employee(id):
    if not session.get('admin_logged_in'):
        return redirect(url_for('login'))
    emp = Employee.query.get_or_404(id)
    if request.method == 'POST':
        emp.emp_id = request.form['emp_id']
        emp.name = request.form['name']
        emp.age = request.form['age']
        emp.salary = request.form['salary']
        db.session.commit()
        flash("Employee updated successfully!", "success")
        return redirect(url_for('admin'))
    return render_template('edit_employee.html', emp=emp)

@app.route('/delete/<int:id>')
def delete_employee(id):
    if not session.get('admin_logged_in'):
        return redirect(url_for('login'))
    emp = Employee.query.get_or_404(id)
    db.session.delete(emp)
    db.session.commit()
    flash("Employee deleted successfully!", "success")
    return redirect(url_for('admin'))

@app.route('/logout')
def logout():
    session.pop('admin_logged_in', None)
    flash("Logged out successfully!", "success")
    return redirect(url_for('login'))

if __name__ == '_main_':
    app.run(debug=True)