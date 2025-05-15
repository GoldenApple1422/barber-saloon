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
            #generates the password in has it just encrypts it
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
        # Added for professional
        self.specialty = None
        self.hourly_rate = None

    def check_password(self, password):
        if self.hash:
            return bcrypt.check_password_hash(self.hash, password)
        return False

def register_user(username, email, password, user_type=None, is_admin=False, admin_type=None, profile_pic=None, specialty=None, hourly_rate=None):
    cursor = db.get_cursor()
    
    sql = "SELECT * FROM users WHERE username = %s"
    cursor.execute(sql, (username,))
    if cursor.fetchone():
        return False
    
   
    sql = "SELECT * FROM users WHERE email = %s"
    cursor.execute(sql, (email,))
    if cursor.fetchone():
        return False
    
   
    user = User(username, password)
    user.email = email
    user.user_type = user_type
    user.is_admin = is_admin
    user.admin_type = admin_type
    user.profile_pic = profile_pic
    
    
    hashed = user.hash
    if user_type == 'Professional' and specialty and hourly_rate:
        sql = """
        INSERT INTO users (username, email, password, user_type, is_admin, admin_type, profile_pic, specialty, hourly_rate)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        cursor.execute(sql, (username, email, hashed, user_type, is_admin, admin_type, profile_pic, specialty, hourly_rate,))
    else:
        sql = """
        INSERT INTO users (username, email, password, user_type, is_admin, admin_type, profile_pic)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
        """
        cursor.execute(sql, (username, email, hashed, user_type, is_admin, admin_type, profile_pic,))
    
    return True

def get_user(username):
    cursor = db.get_cursor()
    sql = "SELECT * FROM users WHERE username = %s"
    cursor.execute(sql, (username,))
    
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
    
    # Get professional fields if they exist
    if len(user_data) > 12:
        user.specialty = user_data[12]
    if len(user_data) > 13:
        user.hourly_rate = user_data[13]
    
    return user

def get_all_users():
    cursor = db.get_cursor()
    sql = "SELECT * FROM users"
    cursor.execute(sql,)
    #the 1,2,3,4,5,6 are the username, password, fname, lname, age, specialty
    # and the default for both hourly_rate and speciatly N/A and 0 because if they are a client they should not have rights to get paid to be there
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
        user.specialty = user_data[12] or "N/A"
        user.hourly_rate = user_data[13] or 0    
        users.append(user)
    
    return users

def update_user(username, email, password, user_type, profile_pic=None, specialty=None, hourly_rate=None):
    cursor = db.get_cursor()
    
    if user_type == 'Professional' and specialty and hourly_rate:
        sql = """
        UPDATE users
        SET email = %s, password = %s, user_type = %s, profile_pic = %s, specialty = %s, hourly_rate = %s
        WHERE username = %s
        """
        cursor.execute(sql, (email, password, user_type, profile_pic, specialty, hourly_rate, username,))
    else:
        sql = """
        UPDATE users
        SET email = %s, password = %s, user_type = %s, profile_pic = %s
        WHERE username = %s
        """
        cursor.execute(sql, (email, password, user_type, profile_pic, username,))
    
    return True