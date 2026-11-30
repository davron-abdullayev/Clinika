from pydantic import BaseModel,Field
from sqlalchemy import Date
import datetime as dt

class AppointmentCreateSchemas(BaseModel):
    date:dt.date
    start_time:str
    end_time:str
    status:str=Field(min_length=2,max_length=250)
    reason:str
    doctor_note:str
    doctor_id:int
    patient_id:int

class AppointmentUpdateSchemas(BaseModel):
    date:dt.date|None=None
    start_time:str|None=None
    end_time:str|None=None
    status:str|None=None
    reason:str|None=None
    doctor_note:str|None=None
    doctor_id:int|None=None
    patient_id:int|None=None