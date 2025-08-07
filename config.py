import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'kunci-sangat-rahasia-jangan-di-berikan-siapapun'
    SQLALCHEMY_DATABASE_URI = os.environ.get('DB_URL') or 'sqlite:///site.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False