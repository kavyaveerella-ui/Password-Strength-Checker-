from datetime import datetime
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from app import db

class User(UserMixin, db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(256), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationship: deleting a user deletes all their saved credentials
    credentials = db.relationship(
        'SavedCredential', 
        backref='owner', 
        lazy='dynamic', 
        cascade="all, delete-orphan"
    )
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
        
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
        
    def __repr__(self):
        return f'<User {self.username}>'

class SavedCredential(db.Model):
    __tablename__ = 'saved_credentials'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    title = db.Column(db.String(100), nullable=False)  # Name of service (e.g., 'GitHub')
    url = db.Column(db.String(200), nullable=True)     # Website address
    username = db.Column(db.String(100), nullable=False)  # Username/Email for service
    encrypted_password = db.Column(db.String(500), nullable=False)  # Fernet encrypted ciphertext
    strength_score = db.Column(db.Integer, default=0)  # Strength score (0-4)
    is_compromised = db.Column(db.Boolean, default=False)  # Has it been found in HIBP database
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f'<Credential {self.title} for {self.username}>'
