from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_wtf import CSRFProtect
import os
from flask_wtf.csrf import generate_csrf

# Initialize extensions
login_manager = LoginManager()
db = SQLAlchemy()
csrf = CSRFProtect()

def create_app():
    app = Flask(__name__)
    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev')
    # Use MySQL instead of SQLite
    app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('MYSQL_URI', 'mysql+pymysql://root:@localhost/msce_prediction_system')
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    db.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)

    # Expose csrf_token() in Jinja for non-FlaskForm POST forms
    @app.context_processor
    def inject_csrf_token():
        return dict(csrf_token=generate_csrf)

    from . import routes
    app.register_blueprint(routes.bp)

    return app 