from flask import Blueprint,request
from flask_restful import Resource
from pydantic import ValidationError
from app.models.user import User
from app.schemas.doctorsxm import DoctorCreateSchemas,DoctorUpdateSchemas
from app.models.doctor import Doctor
from app.models import db, limiter
from pydantic import BaseModel,Field
from flask_jwt_extended import create_access_token,jwt_required,get_jwt_identity
from app.routes.decorators import role_required
from flask_bcrypt import generate_password_hash,check_password_hash

doctor_bp=Blueprint('doctors',__name__,url_prefix='/doctors')

class DoctorResource(Resource):
    @jwt_required()
    def get(self,doctor_id):
        doctor=Doctor.query.filter_by(id=doctor_id).first()
        if doctor is None:
            return {"message":"Bunday idli doctor mavjud emas"},404
        user = User.query.filter_by(id=doctor.user_id).first()
        if user is None:
            return {"message":"Bunday idli user mavjud emas"},404
        return {
            "doctor":[{
                "id":doctor.id,
                "full_name": user.full_name,
                "username": user.username,   
                "specialty":doctor.specialty,
                "room":doctor.room,
                "experience_years":doctor.experience_years,
                "bio":doctor.bio,
                "user_id":doctor.user_id
                }]
                },200

    @role_required(['admin'])
    def delete(self,doctor_id):
            doctor=Doctor.query.filter_by(id=doctor_id).first()
            user = User.query.filter_by(id=doctor.user_id).first()
            if user is None and doctor is None:
                return {"message":"Bunday idli doctor mavjud emas"},404
            
            db.session.delete(doctor)
            db.session.delete(user)
            db.session.commit()
            return {"message":"Doctor muvaffaqiyatli uchirildi"},200

    # xatolik
    @role_required(['admin'])
    def patch(self,doctor_id):
        try:
            doctor=Doctor.query.filter_by(id=doctor_id).first()
            if doctor is None:
                return {"message":"Bunday idli doctor mavjud emas"},404
            user: User = User.query.filter_by(id=doctor.user_id).first()
            if user is None:
                return {"message":"Bunday idli user mavjud emas"},404
        
            data=DoctorUpdateSchemas.model_validate(request.get_json())
            if data.full_name is not None:
                user.full_name=data.full_name
            if data.username is not None:
                user.username=data.username
            if data.specialty is not None:
                doctor.specialty=data.specialty
            if data.room is not None:
                doctor.room=data.room
            if data.experience_years is not None:
                doctor.experience_yaers=data.experience_yaers
            if data.bio is not None:
                doctor.bio=data.bio
    
            db.session.commit()
        except ValidationError as e:
            return{"errors":e.errors(include_url=False)}
        return {"message":"Doctor muvaffaqiyatli yangilandi","user": user._dict(),"doctor":doctor._dict()},200

    #xatolik
    @role_required(['admin'])
    def put(self,doctor_id):
        try:
            doctor=Doctor.query.filter_by(id=doctor_id).first()

            if doctor is None:
                return {"message":"Bunday idli doctor mavjud emas"},404

            user: User = User.query.filter_by(id=doctor.user_id).first()
            if user is None:
                return {"message":"Bunday idli user mavjud emas"},404

            data=DoctorUpdateSchemas.model_validate(request.get_json())

            user.full_name = data.full_name
            user.username = data.username
            doctor.specialty=data.specialty
            doctor.room=data.room
            doctor.experience_years=data.experience_years
            doctor.bio=data.bio

            db.session.commit()
        except ValidationError as e:
            return{"errors":e.errors(include_url=False)}
        
        return {"message":"Doctor muvaffaqiyatli tuliq yangilandi","user": user._dict(), "doctor":doctor._dict()},200



class DoctorCreateResource(Resource):
    @jwt_required()
    def get(self):


        doctors=Doctor.query.all()
        data
        return({
            "doctors":[doctor._dict() for doctor in doctors]},200)

   
    @role_required(['admin'])
    @limiter.limit("2 per minute")
    def post(self):
        try:
            data=DoctorCreateSchemas.model_validate(request.get_json())
            new_user = User(full_name=data.full_name, username=data.username, role='DOCTOR', password=generate_password_hash(data.password).decode())
            db.session.add(new_user)
            db.session.commit()


            new_doctor=Doctor(
                specialty=data.specialty,
                room=data.room,
                experience_years=data.experience_years,
                bio=data.bio, 
                user_id=User.query.filter_by(username=data.username).first().id)

            db.session.add(new_doctor)

            db.session.commit()
        except ValidationError as e:
            return {"errors":e.errors(include_url=False)}
        return{"message":"Doctor muvaffaqiyatli yaratildi","doctor":new_doctor._dict(),"user":new_user._dict()},201
