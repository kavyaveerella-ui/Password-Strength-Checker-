from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from config import Config

# Instantiate database and login manager globally
db = SQLAlchemy()
login_manager = LoginManager()
login_manager.login_view = 'auth.login'
login_manager.login_message_category = 'danger'

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)
    
    # Initialize extensions with app context
    db.init_app(app)
    login_manager.init_app(app)
    
    # Import Blueprints inside factory to avoid circular imports
    from app.routes.general import bp as general_bp
    app.register_blueprint(general_bp)
    
    from app.auth.routes import bp as auth_bp
    app.register_blueprint(auth_bp, url_prefix='/auth')
    
    from app.dashboard.routes import bp as dashboard_bp
    app.register_blueprint(dashboard_bp, url_prefix='/dashboard')
    
    from app.password_checker.routes import bp as checker_bp
    app.register_blueprint(checker_bp, url_prefix='/checker')
    
    from app.password_generator.routes import bp as generator_bp
    app.register_blueprint(generator_bp, url_prefix='/generator')
    
    # Ensure SQLite database tables are created automatically during development
    with app.app_context():
        db.create_all()
        
    return app

# User loader callback for Flask-Login
@login_manager.user_loader
def load_user(user_id):
    from app.models import User
    return db.session.get(User, int(user_id))
