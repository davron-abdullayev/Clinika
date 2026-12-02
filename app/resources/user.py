
from flask import Blueprint,request
from flask_restful import Resource
from pydantic import ValidationError
from app.schemas.usersxm import UserCreateSchemas,UserUpdateSchemas
from app.models.user import User
from app.models import db,limiter
from pydantic import BaseModel,Field
from app.routes.decorators import role_required
from flask_bcrypt import generate_password_hash,check_password_hash


user_bp=Blueprint('users',__name__,url_prefix='/users')


class UserResource(Resource):
    @role_required(['admin'])
    def get(self,user_id):
        """
        Bitta userni id bo'yicha olish
        ---
        tags:
          - Users
        security:
          - Bearer: []
        parameters:
          - in: path
            name: user_id
            type: integer
            required: true
            description: User id si
            example: 1
        responses:
          200:
            description: User topildi.
            schema:
              type: object
              properties:
                user:
                  type: object
                  properties:
                    id:
                      type: integer
                    full_name:
                      type: string
                    username:
                      type: string
                    role:
                      type: string
          401:
            description: Token yo'q yoki muddati o'tgan.
          403:
            description: Ruxsat yo'q.
          404:
            description: Bunday idli user mavjud emas.
        """



        user=User.query.filter_by(id=user_id).first()
        if user is None:
            return {"message":"Bunday idli user mavjud emas"},404
        return {
            "users":[{
                "id":user.id,
                "full_name":user.full_name,
                "password":user.password
                }]
                },200
    
    
    @role_required(['admin'])
    def delete(self,user_id):
        """
        Userni o'chirish
        ---
        tags:
          - Users
        security:
          - Bearer: []
        parameters:
          - in: path
            name: user_id
            type: integer
            required: true
            description: O'chiriladigan user id si
            example: 1
        responses:
          200:
            description: User muvaffaqiyatli o'chirildi.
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
            description: Bunday idli user mavjud emas.
        """
        user=User.query.filter_by(id=user_id).first()
        if user is None:
            return {"message":"Bunday idli user mavjud emas"},404
        db.session.delete(user)
        db.session.commit()
        return {"message":"User muvaffaqiyatli uchirildi"},200

    
    @role_required(['admin'])
    def patch(self,user_id):
        """
        Userni qisman yangilash
        ---
        tags:
          - Users
        security:
          - Bearer: []
        consumes:
          - application/json
        parameters:
          - in: path
            name: user_id
            type: integer
            required: true
            description: Yangilanadigan user id si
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
                  example: "Ali Valiyev"
                username:
                  type: string
                  example: "ali"
                password:
                  type: string
                  example: "newpassword123"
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
                    full_name:
                      type: string
                    username:
                      type: string
                    role:
                      type: string
          400:
            description: Kirish ma'lumotlari noto'g'ri.
          401:
            description: Token yo'q yoki muddati o'tgan.
          403:
            description: Ruxsat yo'q.
          404:
            description: Bunday idli user mavjud emas.
          409:
            description: Username band.
        """
        try:
            data=UserUpdateSchemas.model_validate(request.get_json())
            password_hash=generate_password_hash(data.password).decode('utf-8')
            user=User.query.filter_by(id=user_id).first()
            if user is None:
                return {"message":"Bunday idli user mavjud emas"},404
            if data.full_name is not None:
                user.full_name=data.full_name
            if data.username is not None:
                user.username=data.username
            if data.password is not None:
                user.password=password_hash
            db.session.commit()
        except ValidationError as e:
            return{"errors":e.errors(include_url=False)}
        return {"message":"User muvaffaqiyatli yangilandi","user":user._dict()},200

    @role_required(['admin'])
    def put(self,user_id):
        """
        Userni to'liq yangilash
        ---
        tags:
          - Users
        security:
          - Bearer: []
        consumes:
          - application/json
        parameters:
          - in: path
            name: user_id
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
                  example: "Ali Valiyev"
                username:
                  type: string
                  example: "ali"
                password:
                  type: string
                  example: "newpassword123"
        responses:
          200:
            description: User to'liq yangilandi.
          400:
            description: Kirish ma'lumotlari noto'g'ri.
          404:
            description: User topilmadi.
          409:
            description: Username band.
        """
        try:
            data=UserUpdateSchemas.model_validate(request.get_json())
            password_hash=generate_password_hash(data.password).decode('utf-8')
            user=User.query.filter_by(id=user_id).first()
            if user is None:
                return {"message":"Bunday idli user mavjud emas"},404
            user.full_name=data.full_name
            user.username=data.username
            user.password=password_hash
            db.session.commit()
        except ValidationError as e:
            return{"errors":e.errors(include_url=False)}
        return {"message":"User muvaffaqiyatli tuliq yangilandi","user":user._dict()},200
    
class UserCreateResource(Resource):
    @role_required(['admin'])
    def get(self):
        """
        Userlar ro'yxatini qaytaradi
        ---
        tags:
          - Users
        security:
          - Bearer: []
        responses:
          200:
            description: Hamma userlar olindi.
            schema:
              type: object
              properties:
                users:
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
                      role:
                        type: string
          401:
            description: Token yo'q yoki muddati o'tgan.
          403:
            description: Ruxsat yo'q.
        """

        users=User.query.all()
        return({
            "users":[user._dict() for user in users]},200)

    @role_required(['admin'])
    @limiter.limit("1 per minute")
    def post(self):
        """
        User yaratish
        ---
        tags:
          - Users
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
              properties:
                full_name:
                  type: string
                  example: "Ali Valiyev"
                username:
                  type: string
                  example: "ali"
                password:
                  type: string
                  example: "12345678"
        responses:
          201:
            description: User muvaffaqiyatli yaratildi.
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
                    full_name:
                      type: string
                    username:
                      type: string
                    role:
                      type: string
          400:
            description: Kirish ma'lumotlari noto'g'ri.
          401:
            description: Token yo'q yoki muddati o'tgan.
          403:
            description: Ruxsat yo'q.
          409:
            description: Username band.
        """





        try:
            data=UserCreateSchemas.model_validate(request.get_json())
            password_hash=generate_password_hash(data.password).decode('utf-8')

            new_user=User(
                full_name=data.full_name,
                username=data.username,
                password=password_hash)

            db.session.add(new_user)
            db.session.commit()
        except ValidationError as e:
            return {"errors":e.errors(include_url=False)}
        return{"message":"User muvaffaqiyatli yaratildi","user":new_user._dict()},201
        







