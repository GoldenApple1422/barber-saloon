from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from app.user.forms import Register, RegisterProfessional, Login, Profile
from app.user.user import register_user, get_user, update_user, get_all_users

user = Blueprint('user', __name__, template_folder='templates')

@user.route('/register_choose')
def register_choose():
    return render_template('register_choose.html')

@user.route('/register', methods=['GET', 'POST'])
def register():
    form = Register()
    if form.validate_on_submit():
        if register_user(
            form.username.data, 
            form.email.data, 
            form.password.data, 
            'Client',
            profile_pic=form.profile_pic.data
        ):
            flash('Registration successful!', 'success')
            return redirect(url_for('user.login'))
        else:
            flash('Username or email already exists', 'danger')
    return render_template('register.html', form=form)

@user.route('/register_professional', methods=['GET', 'POST'])
def register_professional():
    form = RegisterProfessional()
    if form.validate_on_submit():
        if register_user(
            form.username.data, 
            form.email.data, 
            form.password.data, 
            'Professional',
            profile_pic=form.profile_pic.data,
            specialty=form.specialty.data,
            hourly_rate=form.hourly_rate.data
        ):
            flash('Registration successful!', 'success')
            return redirect(url_for('user.login'))
        else:
            flash('Username or email already exists', 'danger')
    return render_template('register_professional.html', form=form)

@user.route('/login', methods=['GET', 'POST'])
def login():
    form = Login()
    if form.validate_on_submit():
        user_obj = get_user(form.username.data)
        if user_obj and user_obj.check_password(form.password.data):
            login_user(user_obj)
            flash('Login success!', 'success')
            next_page = request.args.get('next')
            if next_page:
                return redirect(next_page)
            return redirect(url_for('main.home'))
        else:
            flash('Invalid username or password', 'danger')
    return render_template('login.html', form=form)

@user.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Successfully logged out!', 'success')
    return redirect(url_for('main.home'))

@user.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    form = Profile()
    
    if request.method == 'GET':
        form.email.data = current_user.email
        form.user_type.data = current_user.user_type
        form.profile_pic.data = current_user.profile_pic
        
        if hasattr(current_user, 'specialty'):
            form.specialty.data = current_user.specialty
        if hasattr(current_user, 'hourly_rate'):
            form.hourly_rate.data = current_user.hourly_rate
    
    if form.validate_on_submit():
        password = form.password.data if form.password.data else None
        
        specialty = None
        hourly_rate = None
        if form.user_type.data == 'Professional':
            specialty = form.specialty.data
            hourly_rate = form.hourly_rate.data
        
        update_user(
            current_user.username,
            form.email.data,
            password,
            form.user_type.data,
            form.profile_pic.data,
            specialty,
            hourly_rate
        )
        flash('Profile updated successfully!', 'success')
        
    return render_template('profile.html', form=form)

@user.route('/users')
@login_required
def users():
    all_users = get_all_users()
    return render_template('users.html', users=all_users)