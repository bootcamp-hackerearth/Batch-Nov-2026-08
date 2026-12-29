from flask_sqlalchemy import SQLAlchemy
from pos.database.models import Base

# Reuse metadata from the existing POS SQLAlchemy models
db = SQLAlchemy(metadata=Base.metadata)
