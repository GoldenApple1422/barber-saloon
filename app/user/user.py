from flask_login import UserMixin
from flask_bcrypt import Bcrypt
from models.database import db

bcrypt = Bcrypt()
#I used the file that you gave during class to solve all of this same for routes and forms.
class User(UserMixin):
    def __init__(self, username, password=None):
        self.id = username
        self.username = username
        if password:
            self.hash = bcrypt.generate_password_hash(password).decode('utf-8')
        else:
            self.hash = None
        self.email = None
        self.user_type = None
        self.is_admin = False
        self.admin_type = None
        self.profile_pic = None
        self.is_flagged = False
        self.is_warned = False
        self.created_at = None
        self.updated_at = None

    def check_password(self, password):
        if self.hash:
            return bcrypt.check_password_hash(self.hash, password)
        return False

def register_user(username, email, password, user_type=None, is_admin=False, admin_type=None, profile_pic=None):
    cursor = db.get_cursor()
    
    sql = "SELECT * FROM users WHERE username = %s"
    cursor.execute(sql, (username))
    if cursor.fetchone():
        return False
    
   
    sql = "SELECT * FROM users WHERE email = %s"
    cursor.execute(sql, (email))
    if cursor.fetchone():
        return False
    
   
    user = User(username, password)
    user.email = email
    user.user_type = user_type
    user.is_admin = is_admin
    user.admin_type = admin_type
    user.profile_pic = profile_pic
    
    
    hashed = user.hash
    sql = """
    INSERT INTO users (username, email, password, user_type, is_admin, admin_type, profile_pic)
    VALUES (%s, %s, %s, %s, %s, %s, %s)
    """
    cursor.execute(sql, (username, email, hashed, user_type, is_admin, admin_type, profile_pic))
    
    return True

def get_user(username):
    cursor = db.get_cursor()
    sql = "SELECT * FROM users WHERE username = %s"
    cursor.execute(sql, (username))
    
    user_data = cursor.fetchone()
    if not user_data:
        return None
    
    user = User(username=user_data[1]) 
    user.email = user_data[2] 
    user.hash = user_data[3]  
    user.user_type = user_data[4]
    user.is_admin = user_data[5]
    user.admin_type = user_data[6]
    user.profile_pic = user_data[7]
    user.is_flagged = user_data[8]
    user.is_warned = user_data[9]
    user.created_at = user_data[10]
    user.updated_at = user_data[11]
    
    return user

def get_all_users():
    cursor = db.get_cursor()
    sql = "SELECT * FROM users"
    cursor.execute(sql)
    #the 1,2,3,4,5,6 are the username, password, fname, lname, age, specialty
    users = []
    for user_data in cursor.fetchall():
        user = User(username=user_data[1]) 
        user.email = user_data[2] 
        user.hash = user_data[3] 
        user.user_type = user_data[4]
        user.is_admin = user_data[5]
        user.admin_type = user_data[6]
        user.profile_pic = user_data[7]
        user.is_flagged = user_data[8]
        user.is_warned = user_data[9]
        user.created_at = user_data[10]
        user.updated_at = user_data[11]
        users.append(user)
    
    return users

def update_user(username, email, password, user_type):
    cursor = db.get_cursor()
    #when the user wants to change their info we must update it.
    sql = """
    UPDATE users
    SET username = %s, email = %s, password = %s, user_type = %s
    WHERE username = %s
    """
    cursor.execute(sql, (email, password, user_type, username))
    return True


