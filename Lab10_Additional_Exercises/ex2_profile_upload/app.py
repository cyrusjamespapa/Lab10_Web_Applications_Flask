import os
import mimetypes
from flask import Flask, render_template, redirect, url_for, flash, request
from flask_login import (
    LoginManager,
    login_user,
    logout_user,
    login_required,
    current_user,
)
from werkzeug.utils import secure_filename
from models import db, User
from forms import RegistrationForm, LoginForm, ProfileForm

app = Flask(__name__)
app.config['SECRET_KEY'] = 'ex2-profile-upload-secret-key'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///profile_upload.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = os.path.join(app.root_path, 'static', 'uploads')
app.config['MAX_CONTENT_LENGTH'] = 5 * 1024 * 1024  # 5 MB limit

ALLOWED_EXTENSIONS = {'jpg', 'jpeg', 'png'}
ALLOWED_MIME_TYPES = {'image/jpeg', 'image/png'}

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

db.init_app(app)

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'
login_manager.login_message = 'Please log in to view your profile dashboard.'


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


def is_valid_image(file_storage):
    if not file_storage or not file_storage.filename:
        return False, 'No file selected.'

    filename = file_storage.filename
    if '.' not in filename:
        return False, 'Invalid file name. Please upload a .jpg, .png, or .jpeg file.'

    ext = filename.rsplit('.', 1)[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        return False, 'Invalid file extension. Only .jpg, .png, and .jpeg formats are allowed.'

    mime_type = (file_storage.mimetype or '').lower()
    if not mime_type or mime_type == 'application/octet-stream':
        guessed_type, _ = mimetypes.guess_type(filename)
        mime_type = (guessed_type or '').lower()

    if mime_type not in ALLOWED_MIME_TYPES:
        return False, f"Invalid MIME type ({mime_type or 'unknown'}). Only JPEG and PNG images are allowed."

    return True, ''


@app.route('/')
def index():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))


@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))

    form = RegistrationForm()
    if form.validate_on_submit():
        existing = User.query.filter(
            (User.email == form.email.data.strip().lower())
            | (User.username == form.username.data.strip())
        ).first()
        if existing:
            flash('Username or email is already registered.')
            return render_template('register.html', form=form)

        user = User(
            username=form.username.data.strip(),
            display_name=form.display_name.data.strip(),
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
        return redirect(url_for('dashboard'))

    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data.strip().lower()).first()
        if user and user.check_password(form.password.data):
            login_user(user)
            flash(f"Welcome back, {user.display_name}!")
            return redirect(url_for('dashboard'))
        flash('Invalid email or password.')

    return render_template('login.html', form=form)


@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out.')
    return redirect(url_for('login'))


@app.route('/dashboard', methods=['GET', 'POST'])
@login_required
def dashboard():
    user = User.query.get_or_404(current_user.id)
    form = ProfileForm(obj=user)

    if form.validate_on_submit():
        user.display_name = form.display_name.data.strip()

        uploaded_file = form.profile_image.data
        if uploaded_file and uploaded_file.filename:
            valid, error_msg = is_valid_image(uploaded_file)
            if not valid:
                flash(error_msg)
                return render_template('dashboard.html', form=form, user=user)

            safe_name = secure_filename(uploaded_file.filename)
            stored_filename = f"user_{user.id}_{safe_name}"
            save_path = os.path.join(app.config['UPLOAD_FOLDER'], stored_filename)
            uploaded_file.save(save_path)
            user.image_filename = stored_filename

        db.session.commit()
        flash('Profile updated successfully!')
        return redirect(url_for('dashboard'))

    return render_template('dashboard.html', form=form, user=user)


with app.app_context():
    db.create_all()


if __name__ == '__main__':
    app.run(debug=True)