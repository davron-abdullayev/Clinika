from pydantic import BaseModel,Field
from sqlalchemy import Date

class DoctorCreateSchemas(BaseModel):
    full_name:str=Field(min_length=2,max_length=250)
    username:str
    password:str 
    specialty:str=Field(min_length=2,max_length=250)
    room:str
    experience_years:int
    bio:str

class DoctorUpdateSchemas(BaseModel):
    full_name:str|None=None
    username:str|None=None
    specialty:str |None=None
    room:str|None=None
    experience_years:int|None=None
    bio:str|None=None