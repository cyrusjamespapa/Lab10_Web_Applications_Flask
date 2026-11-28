from flask import Flask, render_template, redirect, url_for, flash
from flask_login import (
    LoginManager,
    login_user,
    logout_user,
    login_required,
    current_user,
)
from models import db, User, Student
from forms import RegistrationForm, LoginForm, AddStudentForm

app = Flask(__name__)
app.config['SECRET_KEY'] = 'ex1-rbac-secret-key'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///rbac_students.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'
login_manager.login_message = 'Please log in to view student records.'


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


def seed_students():
    if Student.query.count() == 0:
        samples = [
            Student(full_name='Juan Dela Cruz', email='juan.delacruz@example.com'),
            Student(full_name='Maria Santos', email='maria.santos@example.com'),
            Student(full_name='Jose Reyes', email='jose.reyes@example.com'),
        ]
        db.session.add_all(samples)
        db.session.commit()


@app.route('/')
def index():
    if current_user.is_authenticated:
        return redirect(url_for('students'))
    return redirect(url_for('login'))


@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('students'))

    form = RegistrationForm()
    if form.validate_on_submit():
        existing = User.query.filter(
            (User.email == form.email.data.strip().lower())
            | (User.username == form.username.data.strip())
        ).first()
        if existing:
            flash('That username or email is already registered.')
            return render_template('register.html', form=form)

        user = User(
            username=form.username.data.strip(),
            email=form.email.data.strip().lower(),
            role=form.role.data,
        )
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()

        flash(f"Account created with role '{user.role}'. Please log in.")
        return redirect(url_for('login'))

    return render_template('register.html', form=form)


@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('students'))

    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data.strip().lower()).first()
        if user and user.check_password(form.password.data):
            login_user(user)
            flash(f"Logged in as {user.email} (Role: {user.role}).")
            return redirect(url_for('students'))
        flash('Invalid email or password.')

    return render_template('login.html', form=form)


@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out.')
    return redirect(url_for('login'))


@app.route('/students', methods=['GET', 'POST'])
@login_required
def students():
    form = AddStudentForm()

    if form.validate_on_submit():
        if current_user.role != 'admin':
            flash('Permission denied: Only admin users can add student records.')
            return redirect(url_for('students'))

        student = Student(
            full_name=form.full_name.data.strip(),
            email=form.email.data.strip().lower(),
        )
        db.session.add(student)
        db.session.commit()
        flash(f"Added student '{student.full_name}'.")
        return redirect(url_for('students'))

    student_list = Student.query.order_by(Student.id).all()
    return render_template('students.html', students=student_list, form=form)


@app.route('/students/delete/<int:student_id>', methods=['POST'])
@login_required
def delete_student(student_id):
    if current_user.role != 'admin':
        flash('Permission denied: Only admin users can delete student records.')
        return redirect(url_for('students'))

    student = Student.query.get_or_404(student_id)
    db.session.delete(student)
    db.session.commit()
    flash(f"Deleted student '{student.full_name}'.")
    return redirect(url_for('students'))


with app.app_context():
    db.create_all()
    seed_students()


if __name__ == '__main__':
    app.run(debug=True)