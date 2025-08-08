#!/usr/bin/env python3
"""
Test script for admin functionality
"""

from app import create_app, db
from app.models import User

def test_admin_creation():
    """Test creating an admin user"""
    app = create_app()
    
    with app.app_context():
        # Check if admin exists
        admin = User.query.filter_by(email='admin@msce.com').first()
        if admin:
            print("Admin user already exists!")
            print(f"Email: {admin.email}")
            print(f"Role: {admin.role}")
            print(f"Active: {admin.is_active}")
            return
        
        # Create admin user
        admin = User(
            email='admin@msce.com',
            full_name='System Administrator',
            role='admin',
            is_active=True
        )
        admin.set_password('admin123')
        
        db.session.add(admin)
        db.session.commit()
        
        print("Admin user created successfully!")
        print("Email: admin@msce.com")
        print("Password: admin123")
        print("Role: admin")

if __name__ == "__main__":
    test_admin_creation() 