from pydantic import BaseModel,Field
from sqlalchemy import Date
import datetime as dt

class PatientCreateSchemas(BaseModel):
    full_name:str=Field(min_length=2,max_length=250)
    username:str
    password:str 
    phone:str=Field(min_length=2,max_length=250)
    birth_date:dt.date
    address:str 
   

class PatientUpdateSchemas(BaseModel):
    full_name:str|None=None
    username:str|None=None
    password:str |None=None
    phone:str |None=None
    birth_date:dt.date|None=None
    address:str |None=None
    
