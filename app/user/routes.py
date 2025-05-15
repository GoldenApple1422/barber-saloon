from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from app.user.forms import Register, RegisterProfessional, Login, Profile
from app.user.user import register_user, get_user, update_user, get_all_users
from PIL import Image
from werkzeug.utils import secure_filename
import os
from flask_wtf.file import FileField, FileAllowed

user = Blueprint('user', __name__, template_folder='templates')

# I just copied and pasted from what the teacher posted, but from my understanding  
# the profile_pics_dir works as it goes through the directories and find the abosoluyte path and then joins the file 
# where the pofile pics are and stores it there so it will work regardless of where is is found
def save_picture(form_picture):
   
    profile_pics_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'static', 'profile_pics')
    

    if not os.path.exists(profile_pics_dir):
        os.makedirs(profile_pics_dir)
        
    picture_fn = secure_filename(form_picture.filename)
    picture_path = os.path.join(profile_pics_dir, picture_fn)



   
    output_size = (125,125)
    image = Image.open(form_picture)
    image.thumbnail(output_size)
    image.save(picture_path)
    return picture_fn

#very simple route as it when it goes through register_choose it makes it choose between professional or client.
@user.route('/register_choose')
def register_choose():
    return render_template('register_choose.html')

# this route is for the client side since I already had this before I didn't want to remove it,
#  it waits till you add all the info, and then when you press submit it thenn  saves the ima and adds it to the db
@user.route('/register', methods=['GET', 'POST'])
def register():
    form = Register()
    if form.validate_on_submit():
        picture_file = 'defaultBATMAN.png'
        if form.profile_pic.data:
            picture_file = save_picture(form.profile_pic.data)
        
        if register_user(
            form.username.data, 
            form.email.data, 
            form.password.data, 
            'Client',
            profile_pic=picture_file
        ):
            flash('Registration successful!', 'success')
            return redirect(url_for('user.login'))
        else:
            flash('Username or email already exists', 'danger')
    return render_template('register.html', form=form)

#fixed professional just like register the one right above
# this route method is exactly like regist which is above
# and this method is for when they click on professional
@user.route('/register_professional', methods=['GET', 'POST'])
def register_professional():
    form = RegisterProfessional()
    if form.validate_on_submit():
        picture_file = 'default.png'
        if form.profile_pic.data:
            picture_file = save_picture(form.profile_pic.data)
            
        if register_user(
            form.username.data, 
            form.email.data, 
            form.password.data, 
            'Professional',
            profile_pic=picture_file, 
            specialty=form.specialty.data,
            hourly_rate=form.hourly_rate.data
        ):
            flash('Registration successful!', 'success')
            return redirect(url_for('user.login'))
        else:
            flash('Username or email already exists', 'danger')
    return render_template('register_professional.html', form=form)
#login route where they can log into the account so once they go inside and 
# add their info and press submit it will check throught the db and see if they match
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

#route is used for logging out, it just makes the user logout and return to the main page
@user.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Successfully logged out!', 'success')
    return redirect(url_for('main.home'))

# I will not let them have the ability to change their profile image, if they choose an inappropriate image, not my fault
# this is for the profile which goes through the db and gets info based on the currect used which is saved once the user logs in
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
#gets all users
@user.route('/users')
@login_required
def users():
    all_users = get_all_users()
    return render_template('users.html', users=all_users)

