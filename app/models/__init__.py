
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_bcrypt import Bcrypt
from flask_jwt_extended import JWTManager
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address


db=SQLAlchemy()
migrate=Migrate()
bcrypt=Bcrypt()
jwt=JWTManager()
limiter=Limiter(get_remote_address,default_limits=["2 per minute"])

from .user import User
from .doctor import Doctor
from .patient import Patient
from .schedule import Schedule
from .appointment import Appointment


