from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from app.user.forms import Register, Login, Profile
from app.user.user import register_user, get_user, update_user, get_all_users

# I know that I need to put this in the __init__ file and then import it. I'm just very tired.
#_________________________________________ is used to seperate each method cause it was hard
#  for me to see when I reviewed my work
user = Blueprint('user', __name__, template_folder='templates')
#_________________________________________
@user.route('/register', methods=['GET', 'POST'])
def register():
    form = Register()
    if form.validate_on_submit():
        if register_user(form.username.data, form.password.data, form.fname.data, form.lname.data, form.age.data, form.specialty.data):
            flash(' successful!', 'success')
            return redirect(url_for('user.login'))
        else:
            flash('already exists', 'danger')
    return render_template('register.html', form=form)
#_________________________________________
@user.route('/login', methods=['GET', 'POST'])
def login():
    form = Login()
    if form.validate_on_submit():
        user_obj = get_user(form.username.data)
        if user_obj and user_obj.check_password(form.password.data):
            login_user(user_obj)
            flash('success!', 'success')
            next_page = request.args.get('next')
            if next_page:
                return redirect(next_page)
            return redirect(url_for('main.home'))
        else:
            flash('Invalid', 'danger')
    return render_template('login.html', form=form)
#_________________________________________
@user.route('/logout')
@login_required
def logout():
    logout_user()
    flash(' logged out!', 'success')
    return redirect(url_for('main.home'))
#_________________________________________
@user.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    form = Profile()
    
    if request.method == 'GET':
        form.fname.data = current_user.fname
        form.lname.data = current_user.lname
        form.age.data = current_user.age
        form.specialty.data = current_user.specialty
    
    if form.validate_on_submit():
        update_user(
            current_user.id,
            form.fname.data,
            form.lname.data,
            form.age.data,
            form.specialty.data
        )
        flash(' success!', 'success')
        
    
    return render_template('profile.html', form=form)
#_________________________________________
@user.route('/users')
@login_required
def users():
    all_users = get_all_users()
    return render_template('users.html', users=all_users)
