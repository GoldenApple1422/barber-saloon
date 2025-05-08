#!/usr/bin/env python3
"""
1. Admin_user: user_manager1 (password: 123) - manages regular users
2. Admin_Appoint: appoint_manager1 (password: 456) - manages appointments and reports
3. Admin_super: nasr (password: 123) - superuser that can manage all users and interactions
"""

import sys
import psycopg2
from flask_bcrypt import Bcrypt
from config import Config

bcrypt = Bcrypt()

def create_connection():
    """Create a database connection"""
    try:
        conn = psycopg2.connect(
            host=Config.HOST,
            database=Config.NAME,
            user=Config.USER,
            password=Config.PASSWORD,
            port=Config.PORT
        )
        return conn
    except Exception as e:
        print(f"Error connecting to the database: {e}")
        sys.exit(1)

def user_exists(conn, username):
    """Check if a user already exists in the database"""
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE username = %s", (username,))
    return cursor.fetchone() is not None

def create_admin_user(conn, username, password, admin_type):
    """Create an admin user in the database"""
    cursor = conn.cursor()
    hashed_password = bcrypt.generate_password_hash(password).decode('utf-8')
    
    # Create generic email based on username
    email = f"{username}@carvsalon.com"
    
    try:
        cursor.execute("""
            INSERT INTO users (username, email, password, user_type, is_admin, admin_type, created_at, updated_at)
            VALUES (%s, %s, %s, %s, %s, %s, NOW(), NOW())
        """, (username, email, hashed_password, 'Admin', True, admin_type))
        
        conn.commit()
        print(f"Successfully created admin user: {username} (Type: {admin_type})")
        return True
    except Exception as e:
        conn.rollback()
        print(f"Error creating admin user {username}: {e}")
        return False

def main():
    """Main function to initialize admin users"""
    print("Initializing admin users for CARV Salon application...")
    
    # Create database connection
    conn = create_connection()
    
    # Define admin users to create
    admin_users = [
        {"username": "user_manager1", "password": "123", "admin_type": "Admin_user"},
        {"username": "appoint_manager1", "password": "456", "admin_type": "Admin_Appoint"},
        {"username": "nasr", "password": "123", "admin_type": "Admin_super"}
    ]
    
    # Check and create admin users
    for user in admin_users:
        if user_exists(conn, user["username"]):
            print(f"Admin user {user['username']} already exists.")
        else:
            create_admin_user(conn, user["username"], user["password"], user["admin_type"])
    
    # Close the connection
    conn.close()
    print("Admin user initialization complete.")

if __name__ == "__main__":
    main() 