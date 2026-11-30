from flask import Blueprint,request
from flask_restful import Resource
from pydantic import ValidationError
from app.schemas.patientsm import PatientCreateSchemas,PatientUpdateSchemas
from app.models.patient import Patient
from app.models import db,limiter
from app.models.user import User
from pydantic import BaseModel,Field
from app.routes.decorators import role_required
from flask_jwt_extended import create_access_token,jwt_required,get_jwt_identity
from flask_bcrypt import generate_password_hash,check_password_hash


class PatientResource(Resource):
    @jwt_required()
    def get(self,patient_id):
        patient=Patient.query.filter_by(id=patient_id).first()
        if patient is None:
            return {"message":"Bunday idli patient mavjud emas"},404
        user = User.query.filter_by(id=patient.user_id).first()
        if user is None:
            return {"message":"Bunday idli user mavjud emas"},404
        return {
            "patient": patient._dict(),
            "user":user._dict()
                },200
    
    
    @role_required(['admin'])
    def delete(self,patient_id):
        patient=Patient.query.filter_by(id=patient_id).first()
        user = User.query.filter_by(id=patient.user_id).first()
        if user is None and patient is None :
            return {"message":"Bunday idli patient mavjud emas"},404
        db.session.delete(patient)
        db.session.delete(user)
        db.session.commit()
        return {"message":"Patient muvaffaqiyatli uchirildi"},200

    @role_required(['admin','patient'])
    def patch(self,patient_id):
        try:
            patient=Patient.query.filter_by(id=patient_id).first()
            if patient is None:
                return {"message":"Bunday idli patient mavjud emas"},404
            user: User = User.query.filter_by(id=patient.user_id).first()
            if user is None:
                return {"message":"Bunday idli user mavjud emas"},404
            data=PatientUpdateSchemas.model_validate(request.get_json())
            if data.full_name is not None:
                user.full_name=data.full_name
            if data.username is not None:
                user.username=data.username
            if data.phone is not None:
                patient.full_name=data.phone
            if data.birth_date is not None:
                patient.birth_date=data.birth_date
            if data.address is not None:
                patient.address=data.address
    
            db.session.commit()
        except ValidationError as e:
            return{"errors":e.errors(include_url=False)}
        return {"message":"Patient muvaffaqiyatli yangilandi","user": user._dict(),"patient":patient._dict()},200

    @role_required(['admin','patient'])
    
    def put(self,patient_id):
        try:
            patient=Patient.query.filter_by(id=patient_id).first()
            if patient is None:
                return {"message":"Bunday idli patient mavjud emas"},404
            user: User = User.query.filter_by(id=patient.user_id).first()
            if user is None:
                return {"message":"Bunday idli user mavjud emas"},404
            data=PatientUpdateSchemas.model_validate(request.get_json())
            
            user.full_name = data.full_name

            user.username = data.username

            patient.full_name=data.phone
            
            patient.birth_date=data.birth_date
            
            patient.address=data.address


            db.session.commit()
        except ValidationError as e:
            return{"errors":e.errors(include_url=False)}
        
        return {"message":"Patient muvaffaqiyatli tuliq yangilandi","user": user._dict(),"patient":patient._dict()},200

class PatientCreateResource(Resource):
    @role_required(['admin','doctor'])
    def get(self):
        patients=Patient.query.filter_by(user_id=int(get_jwt_identity())).all()
        return({
            "patients":[patient._dict() for patient in patients]},200)

    @role_required(['admin'])
    def post(self):
        try:

            data=PatientCreateSchemas.model_validate(request.get_json())
            new_user = User(full_name=data.full_name, username=data.username, role='PATIENT', password=generate_password_hash(data.password).decode())
            db.session.add(new_user)
            db.session.commit()


            data=PatientCreateSchemas.model_validate(request.get_json())
            new_patient=Patient(
                phone=data.phone,
                birth_date=data.birth_date,
                address=data.address,
                user_id=User.query.filter_by(username=data.username).first().id)

            db.session.add(new_patient)
            db.session.commit()
        except ValidationError as e:
            return {"errors":e.errors(include_url=False)}
        return{"message":"Patient muvaffaqiyatli yaratildi","patient":new_patient._dict(),"user":new_user._dict()},201
