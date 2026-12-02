from flask import Blueprint,request
from flask_restful import Resource
from pydantic import ValidationError
from app.models.doctor import Doctor
from app.models.user import UserRole
from app.schemas.schedulesxm import ScheduleCreateSchemas,ScheduleUpdateSchemas
from app.models.schedule import Schedule
from app.models import db,limiter
from pydantic import BaseModel,Field
from app.routes.decorators import role_required
from flask_jwt_extended import create_access_token,jwt_required,get_jwt_identity



schedule_bp=Blueprint('schedules',__name__,url_prefix='/schedules')

class ScheduleResource(Resource):
    @jwt_required()
    def get(self,schedule_id):
        """
        Bitta scheduleni id bo'yicha olish
        ---
        tags:
          - Schedules
        security:
          - Bearer: []
        parameters:
          - in: path
            name: schedule_id
            type: integer
            required: true
            description: Schedule id si
            example: 1
        responses:
          200:
            description: Schedule topildi.
            schema:
              type: object
              properties:
                user:
                  type: object
                  properties:
                    id:
                      type: integer
                    weekday:
                      type: integer
                    start_time:
                      type: string
                    end_time:
                      type: string
                    slot_minutes:
                      type: integer
                    doctor_id:
                      type: integer
        401:
        description: Token yo'q yoki muddati o'tgan.
        403:
        description: Ruxsat yo'q.
        404:
        description: Bunday idli schedule mavjud emas.
        """
        schedule=Schedule.query.filter_by(id=schedule_id).first()
        if schedule is None:
            return {"message":"Bunday idli schedule mavjud emas"},404
        return {
            "schedules":[schedule._dict()]
                },200

    
    @jwt_required()
    def delete(self,schedule_id):
            """
        Scheduleni o'chirish
        ---
        tags:
          - Schedules
        security:
          - Bearer: []
        parameters:
          - in: path
            name: schedule_id
            type: integer
            required: true
            description: O'chiriladigan schedule id si
            example: 1
        responses:
          200:
            description: Schedule muvaffaqiyatli o'chirildi.
            schema:
              type: object
              properties:
                message:
                  type: string
        401:
        description: Token yo'q yoki muddati o'tgan.
        403:
        description: Ruxsat yo'q.
        404:
        description: Bunday idli schedule mavjud emas.
        """
            schedule=Schedule.query.filter_by(id=schedule_id).first()
            if schedule is None:
                return {"message":"Bunday idli schedule mavjud emas"},404
            db.session.delete(schedule)
            db.session.commit()
            return {"message":"Schedule muvaffaqiyatli uchirildi"},200
   
    @jwt_required()
    def patch(self,schedule_id):
        """
        Scheduleni qisman yangilash
        ---
        tags:
          - Schedules
        security:
          - Bearer: []
        consumes:
          - application/json
        parameters:
          - in: path
            name: schedule_id
            type: integer
            required: true
            description: Yangilanadigan schedule id si
            example: 1
          - in: body
            name: body
            required: true
            description: Faqat o'zgartirmoqchi bo'lgan maydonlarni yuboring.
            schema:
              type: object
              properties:
                weekday:
                    type: integer
                start_time:
                    type: string
                end_time:
                    type: string
                slot_minutes:
                    type: integer
                doctor_id:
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
                      type: integer
                    weekday:
                        type: integer
                    start_time:
                        type: string
                    end_time:
                        type: string
                    slot_minutes:
                        type: integer
                    doctor_id:
                        type: integer
        400:
        description: Kirish ma'lumotlari noto'g'ri.
        401:
        description: Token yo'q yoki muddati o'tgan.
        403:
        description: Ruxsat yo'q.
        404:
        description: Bunday idli schedule mavjud emas.
          
        """
        try:
            data=ScheduleUpdateSchemas.model_validate(request.get_json())
            
            schedule=Schedule.query.filter_by(id=schedule_id).first()
            if schedule is None:
                return {"message":"Bunday idli schedule mavjud emas"},404
            if data.weekday is not None:
                schedule.weekday=data.weekday
            if data.start_time is not None:
                schedule.start_time=data.start_time
            if data.end_time is not None:
                schedule.end_time=data.end_time
            if data.slot_minutes is not None:
                schedule.slot_minutes=data.slot_minutes
            if data.doctor_id is not None:
                schedule.doctor_id=data.doctor_id
           
            db.session.commit()
        except ValidationError as e:
            return{"errors":e.errors(include_url=False)}
        return {"message":"Schedule muvaffaqiyatli yangilandi","schedule":schedule._dict()},200

    @jwt_required()
    def put(self,schedule_id):
        """
        Scheduleni to'liq yangilash
        ---
        tags:
          - Schedules
        security:
          - Bearer: []
        consumes:
          - application/json
        parameters:
          - in: path
            name: schedule_id
            type: integer
            required: true
          - in: body
            name: body
            required: true
            schema:
              type: object
              required:
                - weekday
                - start_time
                - end_time
                - slot_minutes
                - doctor_id
              properties:
                weekday:
                  type: integer
                  example: 0
                start_time:
                  type: string
                  example: "09:00"
                end_time:
                  type: string
                  example: "17:00"
                slot_minutes:
                  type: integer
                  example: 30
                doctor_id:
                  type: integer
                  example: 1
        responses:
          200:
            description: Schedule to'liq yangilandi.
          400:
            description: Kirish ma'lumotlari noto'g'ri.
          401:
            description: Token yo'q yoki muddati o'tgan.
          404:
            description: Schedule topilmadi.
        """
        try:
            data=ScheduleUpdateSchemas.model_validate(request.get_json())
            
            schedule=Schedule.query.filter_by(id=schedule_id).first()
            if schedule is None:
                return {"message":"Bunday idli schedule mavjud emas"},404
            
            schedule.weekday=data.weekday
            schedule.start_time=data.start_time
            schedule.end_time=data.end_time
            schedule.slot_minutes=data.slot_minutes
            schedule.doctor_id=data.doctor_id

            db.session.commit()
        except ValidationError as e:
            return{"errors":e.errors(include_url=False)}
        
        return {"message":"Schedule muvaffaqiyatli tuliq yangilandi","schedule":schedule._dict()},200

class ScheduleCreateResource(Resource):
    @jwt_required()
    def get(self):
        """
        Schedullar ro'yxatini qaytaradi
        ---
        tags:
          - Schedules
        security:
          - Bearer: []
        responses:
          200:
            description: Hamma schedullar olindi.
            schema:
              type: object
              properties:
                schedules:
                  type: array
                  items:
                    type: object
                    properties:
                      id:
                        type: integer
                      weekday:
                        type: integer
                      start_time:
                        type: string
                        example: "09:00:00"
                      end_time:
                        type: string
                        example: "17:00:00"
                      slot_minutes:
                        type: integer
                      doctor_id:
                        type: integer
          401:
            description: Token yo'q yoki muddati o'tgan.
        """
        schedules=Schedule.query.all()
        return({
            "schedules":[schedule._dict() for schedule in schedules]},200)

    @jwt_required()
    def post(self):
        """
        Schedule yaratish
        ---
        tags:
          - Schedules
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
                - weekday
                - start_time
                - end_time
                - slot_minutes
                - doctor_id
              properties:
                weekday:
                  type: integer
                  example: 0
                  description: 0 = dushanba ... 6 = yakshanba
                start_time:
                  type: string
                  example: "09:00"
                end_time:
                  type: string
                  example: "17:00"
                slot_minutes:
                  type: integer
                  example: 30
                doctor_id:
                  type: integer
                  example: 1
        responses:
          201:
            description: Schedule muvaffaqiyatli yaratildi.
            schema:
              type: object
              properties:
                message:
                  type: string
                schedule:
                  type: object
                  properties:
                    id:
                      type: integer
                    weekday:
                      type: integer
                    start_time:
                      type: string
                    end_time:
                      type: string
                    slot_minutes:
                      type: integer
                    doctor_id:
                      type: integer
          400:
            description: Kirish ma'lumotlari noto'g'ri.
          401:
            description: Token yo'q yoki muddati o'tgan.
          403:
            description: Ruxsat yo'q.
        """
        try:
            
            data=ScheduleCreateSchemas.model_validate(request.get_json())

            if not 0<=data.weekday<=6:
                return{"message":"weekday 0 dan 6 gacha bo'lishi kerak"},400
            doctor = db.session.get(Doctor, data.doctor_id)
            if doctor is None:
                return {"message": "Shifokor topilmadi"}, 404

            # me = db.session.get(User, int(get_jwt_identity()))
            # if me.role == UserRole.DOCTOR and doctor.user_id != me.id:
            #     return {"message": "Faqat o'z jadvalingizni yarata olasiz"}, 403

            if Schedule.query.filter_by(doctor_id=data.doctor_id, weekday=data.weekday).first():
                return {"message": "Bu kunga jadval allaqachon mavjud"}, 409
            
            new_schedule=Schedule(
                weekday=data.weekday,
                start_time=data.start_time,
                end_time=data.end_time,
                slot_minutes=data.slot_minutes,
                doctor_id=data.doctor_id
                )

            db.session.add(new_schedule)
            db.session.commit()
        except ValidationError as e:
            return {"errors":e.errors(include_url=False)}
        return{"message":"Schedule muvaffaqiyatli yaratildi","doctor":new_schedule._dict()},201

