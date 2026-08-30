from sqlalchemy.orm import DeclarativeBase
from flask_sqlalchemy import SQLAlchemy

class Base(DeclarativeBase):
  pass

db = SQLAlchemy(model_class=Base)

def init_sql_alchemy(app):
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///recipes.db"
    db.init_app(app)