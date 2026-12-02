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
        """
        Bitta doctorni id bo'yicha olish
        ---
        tags:
          - Doctors
        security:
          - Bearer: []
        parameters:
          - in: path
            name: doctor_id
            type: integer
            required: true
            description: Doctor id si
            example: 1
        responses:
          200:
            description: Doctor topildi.
            schema:
              type: object
              properties:
                doctor:
                  type: object
                  properties:
                    id:
                      type: integer
                    full_name:
                      type: string
                    username:
                      type: string
                    password:
                      type: string
                    specialty:
                      type: string
                    room:
                      type: string
                    experience_years:
                      type: integer
                    bio:
                      type: string
                    user_id:
                      type: integer
          401:
            description: Token yo'q yoki muddati o'tgan.
          403:
            description: Ruxsat yo'q.
          404:
            description: Bunday idli doctor mavjud emas.
        """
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
            """
        Doctor o'chirish
        ---
        tags:
          - Doctors
        security:
          - Bearer: []
        parameters:
          - in: path
            name: doctor_id
            type: integer
            required: true
        responses:
          200:
            description: Doctor o'chirildi.
          404:
            description: Doctor topilmadi.
        """
            
            doctor=Doctor.query.filter_by(id=doctor_id).first()
            user = User.query.filter_by(id=doctor.user_id).first()
            if user is None and doctor is None:
                return {"message":"Bunday idli doctor mavjud emas"},404
            
            db.session.delete(doctor)
            db.session.delete(user)
            db.session.commit()
            return {"message":"Doctor muvaffaqiyatli uchirildi"},200

    
    @role_required(['admin'])
    def patch(self,doctor_id):
        """
        Doctorni qisman yangilash
        ---
        tags:
          - Doctors
        security:
          - Bearer: []
        consumes:
          - application/json
        parameters:
          - in: path
            name: doctor_id
            type: integer
            required: true
            description: Yangilanadigan doctor id si
            example: 1
          - in: body
            name: body
            required: true
            description: Faqat o'zgartirmoqchi bo'lgan maydonlarni yuboring.
            schema:
              type: object
              properties:
                full_name:
                    type: string
                username:
                    type: string
                password:
                    type: string
                specialty:
                    type: string
                room:
                    type: string
                experience_years:
                    type: integer
                bio:
                    type: string
                user_id:
                    type: integer
        responses:
          200:
            description: User muvaffaqiyatli yangilandi.
            schema:
              type: object
              properties:
                message:
                  type: string
                user:
                  type: object
                  properties:
                    id:
                    full_name:
                      type: string
                    username:
                      type: string
                    password:
                      type: string
                    specialty:
                        type: string
                    room:
                        type: string
                    experience_years:
                        type: integer
                    bio:
                        type: string
                    user_id:
                        type: integer
          400:
            description: Kirish ma'lumotlari noto'g'ri.
          401:
            description: Token yo'q yoki muddati o'tgan.
          403:
            description: Ruxsat yo'q.
          404:
            description: Bunday idli doctor mavjud emas.
         
        """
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

    
    @role_required(['admin'])
    def put(self,doctor_id):
        """
        Doctorni to'liq yangilash
        ---
        tags:
          - Doctors
        security:
          - Bearer: []
        consumes:
          - application/json
        parameters:
          - in: path
            name: doctor_id
            type: integer
            required: true
          - in: body
            name: body
            required: true
            schema:
              type: object
              required:
                - full_name
                - username
                - password
              properties:
                full_name:
                    type: string
                username:
                    type: string
                password:
                    type: string
                specialty:
                    type: string
                room:
                    type: string
                experience_years:
                    type: integer
                bio:
                    type: string
                user_id:
                    type: integer
        responses:
          200:
            description: Doctor to'liq yangilandi.
          400:
            description: Kirish ma'lumotlari noto'g'ri.
          404:
            description: Doctor topilmadi.
          
        """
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
    def get(self):
        """
        Doctorlar ro'yxatini qaytaradi
        ---
        tags:
          - Doctors
        security:
          - Bearer: []
        parameters:
          - in: query
            name: page
            type: integer
            default: 1
            description: Sahifa raqami
          - in: query
            name: per_page
            type: integer
            default: 10
            description: Bitta sahifadagi doctorlar soni
          - in: query
            name: specialty
            type: string
            description: Mutaxassislik bo'yicha filtr
          - in: query
            name: search
            type: string
            description: Qidiruv
        responses:
          200:
            description: Hamma doctorlarlar olindi.
           
            schema:
              type: object
              properties:
                doctors:
                  type: array
                  items:
                    type: object
                    properties:
                    id:
                        type: integer
                    full_name:
                        type: string
                    username:
                        type: string
                    password:
                        type: string
                    specialty:
                        type: string
                    room:
                        type: string
                    experience_years:
                        type: integer
                    bio:
                        type: string
                    user_id:
                        type: integer
          401:
            description: Token yo'q yoki muddati o'tgan.
          403:
            description: Ruxsat yo'q.
        """
        doctors=Doctor.query.all()
        page = request.args.get("page", 1, type=int)
        per_page = request.args.get("per_page", 10, type=int)


        

        start=(page-1) * per_page 
        end_page=start+per_page

        data=doctors[start:end_page]
        _list = [doctor._dict() for doctor in data]

        return {
                  "doctors":_list,
                  "per_page":per_page,
                  "total_count":len(doctors),
                  "total_pages":(len(doctors)+per_page-1)//per_page
                }
              
    @role_required(['admin'])
    @limiter.limit("2 per minute")
    def post(self):
        """
        Doctor yaratish
        ---
        tags:
          - Doctors
        security:
          - Bearer: []
        consumes:
          - application/json
        parameters:
          - in: body
            name: body
            required: true
            schema:
              type: object
              required:
                - full_name
                - username
                - password
                - specialty
                - room
                - experience_years
                - bio
                - user_id
              properties:
                full_name:
                  type: string
                username:
                  type: string
                password:
                  type: string
                specialty:
                    type: string
                room:
                    type: string
                experience_years:
                    type: integer
                bio:
                    type: string
                user_id:
                    type: integer
        responses:
          201:
            description: Doctor muvaffaqiyatli yaratildi.
            schema:
              type: object
              properties:
                message:
                  type: string
                doctor:
                  type: object
                  properties:
                    id:
                        type: integer
                    full_name:
                        type: string
                    username:
                        type: string
                    password:
                        type: string
                    specialty:
                        type: string
                    room:
                        type: string
                    experience_years:
                        type: integer
                    bio:
                        type: string
                    user_id:
                        type: integer
          400:
            description: Kirish ma'lumotlari noto'g'ri.
          401:
            description: Token yo'q yoki muddati o'tgan.
          403:
            description: Ruxsat yo'q.
          
        """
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
