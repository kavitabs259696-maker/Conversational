import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

class Config:
    SECRET_KEY = 'super-secret-banking-key-for-demo-only'
    # Use SQLite database in the instance folder
    SQLALCHEMY_DATABASE_URI = 'sqlite:///' + os.path.join(BASE_DIR, 'instance', 'banking.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
