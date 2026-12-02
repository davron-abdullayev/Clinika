from flask import Blueprint,current_app,jsonify,request
from flask_bcrypt import generate_password_hash,check_password_hash
from flask_jwt_extended import create_access_token,jwt_required,get_jwt_identity
from app.models.user import User,db
from app.schemas.usersxm import UserLoginSchemas,UserRegisterSchemas
from pydantic import ValidationError
from app.routes.decorators import role_required
from app.models import limiter

auth_bp=Blueprint("auth",__name__,url_prefix='/auth')

@limiter.limit("3 per minute")
@auth_bp.post("/register")
def register():
    """
     Ro'yxatdan o'tish
    ---
    tags:
      - Auth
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
        description: Ro'yxatdan o'tdi.
        schema:
          type: object
          properties:
            message:
              type: string
            token:
              type: string
      400:
        description: Kirish ma'lumotlari noto'g'ri.
      409:
        description: Username band.
      429:
        description: Limit oshdi (daqiqada 3 ta so'rov).
    """
    try:
        data=UserRegisterSchemas.model_validate(request.get_json())
    except ValidationError as e:
        return {"errors":e.errors(include_url=False)},400

    full_name=data.full_name
    username=data.username
    password=data.password

    password_hash=generate_password_hash(password).decode('utf-8')
    user=User.query.filter_by(username=username).first()

    if user:
        current_app.logger.warning("Bunday user allqachon mavjud"),200
        return jsonify({"message":"Bunday user allaqachon mavjud "})

    new_user=User(full_name=full_name,username=username,password=password_hash)
    db.session.add(new_user)
    db.session.commit()

    token=create_access_token(identity=str(new_user.id))
    current_app.logger.info("User royhatdan utdi",201)
    return jsonify({"message":"User ro'yhatdan o'tdi","token":token},200)


@auth_bp.post("/login")
@limiter.limit("5 per minute")
def login():
    """
    Tizimga kirish (token olish)
    ---
    tags:
      - Auth
    consumes:
      - application/json
    parameters:
      - in: body
        name: body
        required: true
        schema:
          type: object
          required:
            - username
            - password
          properties:
            username:
              type: string
              example: "ali"
            password:
              type: string
              example: "12345678"
    responses:
      200:
        description: Muvaffaqiyatli login, token qaytadi.
        schema:
          type: object
          properties:
            message:
              type: string
            token:
              type: string
      400:
        description: Kirish ma'lumotlari noto'g'ri.
      401:
        description: Username yoki parol noto'g'ri.
      429:
        description: Limit oshdi (daqiqada 5 ta so'rov).
    """
    data=UserLoginSchemas.model_validate(request.get_json())
    username=data.username
    password=data.password

    user=User.query.filter_by(username=username).first()

    if not check_password_hash(user.password,password) or not user:
        current_app.logger.warning("Parol yoki username nato'g'ri",200)
        return jsonify({"message":"Parol yoki username nato'g'ri"})
    token=create_access_token(identity=str(user.id))
    current_app.logger.info("User login qildi")
    return jsonify({"message":"User login qildi","token":token})

@auth_bp.get("/me")
@jwt_required()
def profile():
    """
    Joriy foydalanuvchi profili
    ---
    tags:
      - Auth
    security:
      - Bearer: []
    responses:
      200:
        description: Token egasining ma'lumotlari.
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
      404:
        description: User topilmadi.
    """
    id=int(get_jwt_identity())
    user:User=User.query.filter_by(id=id).first()
    return jsonify({"user":user._dict()},200)



    





    
