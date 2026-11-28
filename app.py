from flask import Flask, render_template, redirect, url_for, flash
from flask_login import (
    LoginManager,
    login_user,
    logout_user,
    login_required,
    current_user,
)
from models import db, User, Student
from forms import RegistrationForm, LoginForm, ContactForm

app = Flask(__name__)
app.config['SECRET_KEY'] = 'dev-secret-key-change-in-production'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///app.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'
login_manager.login_message = 'Please log in to access that page.'


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


def seed_students():
    if Student.query.count() == 0:
        sample_students = [
            Student(name='Juan Dela Cruz', age=20, course='BS Computer Science'),
            Student(name='Maria Santos', age=21, course='BS Information Technology'),
            Student(name='Jose Reyes', age=19, course='BS Computer Engineering'),
        ]
        db.session.add_all(sample_students)
        db.session.commit()


@app.route('/')
@app.route('/home')
def home():
    return render_template('home.html')


@app.route('/about')
def about():
    return render_template('about.html')


@app.route('/contact', methods=['GET', 'POST'])
def contact():
    form = ContactForm()
    if form.validate_on_submit():
        flash(f"Thank you, {form.name.data}! Your message has been received.")
        return redirect(url_for('contact'))
    return render_template('contact.html', form=form)


@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('home'))

    form = RegistrationForm()
    if form.validate_on_submit():
        existing_user = User.query.filter(
            (User.username == form.username.data.strip())
            | (User.email == form.email.data.strip().lower())
        ).first()

        if existing_user:
            flash('Username or email is already registered.')
            return render_template('register.html', form=form)

        user = User(
            username=form.username.data.strip(),
            email=form.email.data.strip().lower(),
        )
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()

        flash('Registration successful! Please log in.')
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
            flash(f"Welcome back, {user.username}!")
            return redirect(url_for('students'))
        flash('Invalid email or password.')

    return render_template('login.html', form=form)


@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out.')
    return redirect(url_for('login'))


@app.route('/students')
@login_required
def students():
    all_students = Student.query.order_by(Student.id).all()
    return render_template('students.html', students=all_students)


with app.app_context():
    db.create_all()
    seed_students()


if __name__ == '__main__':
    app.run(debug=True)