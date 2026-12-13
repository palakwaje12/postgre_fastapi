#part 1:load database_erl from the .env file
import os
from dotenv import load_dotenv
load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL")
print(DATABASE_URL)

#part 2: create the engine(connection to postgresql)
from sqlalchemy import create_engine, text, Column, String, Integer
engine=create_engine(DATABASE_URL, echo=True)
with engine.connect() as conn:
    version=conn.execute(text("SELECT version()")).scalar()
    print(f"connected to {version.split(",")[0]}")

#part 3: create sessionLocal and Base
from sqlalchemy.orm import DeclarativeBase,sessionmaker
SessionLocal=sessionmaker(bind=engine)
db=SessionLocal()

class Base(DeclarativeBase):
    pass

#part 4: create the studentdb table
class Student(Base):
    __tablename__ = "student_records"
    id     =Column(String, primary_key=True)
    name   =Column(String(50),nullable=False)    #nullable=false means cannot be null
    age    =Column(Integer,nullable=False)
    course =Column(String(100),nullable=False)
    marks  =Column(Integer,nullable=False)

#bind=engine-> attach to: create the table inside this database
Base.metadata.create_all(bind=engine)      #metadata means jitne bhi tables h unse create krenge
print("Table created successfully")

#part 5: pydantic schemas for input(StudentCreate, studentUPdate)
from pydantic import BaseModel, Field, field_validator
from fastapi import HTTPException
class StudentCreate(BaseModel):    #pydantic model
    id     :str   =Field(..., examples=["S002"])
    name   :str   =Field(...,min_length=2,max_length=50)
    age    :int   =Field(...,gt=0,le=100)
    course :str   =Field(...,max_lrnght=50)
    marks  :int   =Field(..., ge=0,le=100)

    @field_validator("name")
    @classmethod
    def check_name(cls,value):
        if value.replace(" ","").isalpha():
            raise ValueError("name must contain only letters nd spaces")
        return value.title()