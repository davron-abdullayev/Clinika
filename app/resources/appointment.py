from flask import Blueprint,request
from flask_restful import Resource
from pydantic import ValidationError
from app.schemas.appointmentsxm import AppointmentCreateSchemas,AppointmentUpdateSchemas
from app.models.appointment import Appointment
from app.models import db
from pydantic import BaseModel,Field
from app.routes.decorators import role_required
from flask_jwt_extended import create_access_token,jwt_required,get_jwt_identity


appointment_bp=Blueprint('appointments',__name__,url_prefix='/appointments')

class AppointmentResource(Resource):
    @jwt_required()
    def get(self,appointment_id):
        appointment=Appointment.query.filter_by(id=appointment_id).first()
        if appointment is None:
            return {"message":"Bunday idli appointment mavjud emas"},404
        return {
            "appointments":[appointment._dict()]},200

    @role_required(['admin','doctor'])
    
    def delete(self,appointment_id):
            appointment=Appointment.query.filter_by(id=appointment_id).first()
            if appointment is None:
                return {"message":"Bunday idli appointment mavjud emas"},404
            db.session.delete(appointment)
            db.session.commit()
            return {"message":"appointment muvaffaqiyatli uchirildi"},200
    
    @jwt_required()
    def patch(self,appointment_id):
        try:
            data=AppointmentUpdateSchemas.model_validate(request.get_json())
            
            appointment=Appointment.query.filter_by(id=appointment_id).first()
            if appointment is None:
                return {"message":"Bunday idli appointment mavjud emas"},404
            if data.date is not None:
                appointment.date=data.date
            if data.start_time is not None:
                appointment.start_time=data.start_time
            if data.end_time is not None:
                appointment.end_time=data.end_time
            if data.reason is not None:
                appointment.reason=data.reason
            if data.doctor_note is not None:
                appointment.doctor_note=data.doctor_note
            if data.doctor_id is not None:
                appointment.doctor_id=data.doctor_id
            if data.patient_id is not None:
                appointment.patient_id=data.patient_id
           
            db.session.commit()
        except ValidationError as e:
            return{"errors":e.errors(include_url=False)}
        return {"message":"Appointment muvaffaqiyatli yangilandi","appointment":appointment._dict()},200

    @jwt_required()
    def put(self,appointment_id):
        try:
            data=AppointmentUpdateSchemas.model_validate(request.get_json())
            
            appointment=Appointment.query.filter_by(id=appointment_id).first()
            if appointment is None:
                return {"message":"Bunday idli appointment mavjud emas"},404
            
            appointment.date=data.date
            appointment.start_time=data.start_time
            appointment.end_time=data.end_time
            appointment.reason=data.reason
            appointment.doctor_note=data.doctor_note
            appointment.doctor_id=data.doctor_id
            appointment.patient_id=data.patient_id

            db.session.commit()
        except ValidationError as e:
            return{"errors":e.errors(include_url=False)}
        
        return {"message":"appointment muvaffaqiyatli tuliq yangilandi","appointment":appointment._dict()},200

class AppointmentCreateResource(Resource):
    @jwt_required()
    def get(self):
        appointments=Appointment.query.all()
        return({
            "appointment":[appointment._dict() for appointment in appointments]},200)

    @role_required(['patient','admin'])
    def post(self):
        try:
            data=AppointmentCreateSchemas.model_validate(request.get_json())
            new_appointment=Appointment(
                date=data.date,
                start_time=data.start_time,
                end_time=data.end_time,
                reason=data.reason,
                doctor_note=data.doctor_note,
                doctor_id=data.doctor_id,
                patient_id=data.patient_id
                )

            db.session.add(new_appointment)
            db.session.commit()
        except ValidationError as e:
            return {"errors":e.errors(include_url=False)}
        return{"message":"Appointment muvaffaqiyatli yaratildi","appointment":new_appointment._dict()},201