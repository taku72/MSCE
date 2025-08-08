#!/usr/bin/env python3
"""
Script to create an admin user for the MSCE Prediction System
Run this script to create the first admin account
"""

from app import create_app, db
from app.models import User

def create_admin_user(email, full_name, password):
    """Create an admin user in the database"""
    app = create_app()
    
    with app.app_context():
        # Check if user already exists
        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            print(f"User with email {email} already exists!")
            return False
        
        # Create new admin user
        admin = User(
            email=email,
            full_name=full_name,
            role='admin',
            is_active=True
        )
        admin.set_password(password)
        
        # Add to database
        db.session.add(admin)
        db.session.commit()
        
        print(f"Admin user '{full_name}' created successfully!")
        print(f"Email: {email}")
        print(f"Role: admin")
        return True

if __name__ == "__main__":
    print("=== MSCE Prediction System - Admin User Creation ===")
    print()
    
    # Get user input
    email = input("Enter admin email: ")
    full_name = input("Enter admin full name: ")
    password = input("Enter admin password: ")
    confirm_password = input("Confirm admin password: ")
    
    if password != confirm_password:
        print("Passwords do not match!")
        exit(1)
    
    if not email or not full_name or not password:
        print("All fields are required!")
        exit(1)
    
    # Create the admin user
    success = create_admin_user(email, full_name, password)
    
    if success:
        print("\nYou can now login to the system using these credentials.")
        print("Access the application at: http://localhost:5000")
    else:
        print("\nFailed to create admin user.") 