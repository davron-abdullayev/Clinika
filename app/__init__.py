import logging
from flask import Flask 
from flask_restful import Api 
from .routes import register_bp
from app.routes.auth import auth_bp
from flask_limiter import Limiter
from flasgger import  Swagger 
from flask_limiter.util import get_remote_address
from logging.handlers import RotatingFileHandler
from app.resources.user import UserCreateResource,UserResource
from app.resources.doctor import DoctorCreateResource,DoctorResource
from app.resources.patient import PatientCreateResource,PatientResource
from app.resources.schedule import ScheduleCreateResource,ScheduleResource
from app.resources.appointment import AppointmentCreateResource,AppointmentResource
from flask_jwt_extended import create_access_token,get_jwt_identity,jwt_required
from app.models import limiter

def get_error(message,result,status_code):
    return{"message":message,"result":result,"status_code":status_code}









from .models import db,migrate,jwt,bcrypt



def create_app():
    app=Flask(__name__)

    swagger_template = {
        "swagger": "2.0",
        "info": {
            "title": "Klinika API",
            "description": "Shifokor qabuli tizimi",
            "version": "1.0",
        },
        "securityDefinitions": {
            "Bearer": {
                "type": "apiKey",
                "name": "Authorization",
                "in": "header",
                "description": "Format: Bearer <token>",
            }
        },
        "security": [{"Bearer": []}],
    }

    Swagger(app, template=swagger_template)


    

    app.config["RATELIMIT_HEADERS_ENABLED"]=True

    api=Api(app)

    file_handler=RotatingFileHandler("main.log")
    file_handler.setLevel(logging.INFO)


    formatter=logging.Formatter(
        "%(asctime)s- %(levelname)s-%(message)s",datefmt="%Y-%m-%d %H:%M:%S")

    file_handler.setFormatter(formatter)
    app.logger.addHandler(file_handler)
    app.logger.setLevel(logging.INFO)


    @app.errorhandler(404)
    def error_404(error):
        return get_error("Page not found",None,404)

    api=Api(app)

    api.add_resource(UserCreateResource,"/users/")
    api.add_resource(UserResource,"/users/<int:user_id>")

    api.add_resource(PatientCreateResource,"/patients/")
    api.add_resource(PatientResource,"/patients/<int:patient_id>")

    api.add_resource(DoctorCreateResource,"/doctors/")
    api.add_resource(DoctorResource,"/doctors/<int:doctor_id>")

    api.add_resource(ScheduleCreateResource,"/schedules/")
    api.add_resource(ScheduleResource,"/schedules/<int:schedule_id>")
    
    api.add_resource(AppointmentCreateResource,"/appointments/")
    api.add_resource(AppointmentResource,"/appointments/<int:appointment_id>")
    



    app.config['SECRET_KEY']='jdjhgjchmdsbxjmchb'

    app.config['SQLALCHEMY_DATABASE_URI']=(
    "postgresql://postgres:davron5021@localhost:5432/flask_clinika")

    app.config["WTF_CSRF_SECRET_KEY"]='yugduyejwdhgvhdwjsghvajhb'

    app.config["JWT_ACCESS_TOKEN_EXPIRES"]=7200 


    db.init_app(app)
    jwt.init_app(app)
    bcrypt.init_app(app)
    migrate.init_app(app,db)
    limiter.init_app(app)  
   


    register_bp(app)

    return app
