#part 1:load database_url from the .env file
import os
from dotenv import load_dotenv
load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL")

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

#part 5: pydantic schemas for input(StudentCreate, studentUpdate)
from pydantic import BaseModel, Field, field_validator, computed_field, ConfigDict
from fastapi import HTTPException
class StudentCreate(BaseModel):    #pydantic model
    id     :str   =Field(..., examples=["S002"])    #... means its imp to give the name
    name   :str   =Field(...,min_length=2,max_length=50)
    age    :int   =Field(...,gt=0,le=100)
    course :str   =Field(...,max_lrnght=50)
    marks  :int   =Field(..., ge=0,le=100)

    @field_validator("name")
    @classmethod
    def check_name(cls,value):
        if not value.replace(" ","").isalpha():
            raise ValueError("name must contain only letters nd spaces")
        return value.title()   #value title means if we r writing smthing like this Palak waje so it'll return like this Palak Waje

class StudentUpdate(BaseModel):   #pydantic model
    id     :str |None   =Field(None, examples=["S002"])
    name   :str |None  =Field(None,min_length=2,max_length=50)
    age    :int |None  =Field(None,gt=0,le=100)
    course :str |None  =Field(None,max_lrnght=50)
    marks  :int |None  =Field(None, ge=0,le=100)

    @field_validator("name")
    @classmethod
    def check_name(cls,value):
        if not value.replace(" ","").isalpha():
            raise ValueError("name must contain only letters nd spaces")
        return value.title()

#part 6: pydantic schemmas for output(StudentResponse,StudentPage, Message)
#this is most basically used to show the o/p in a way we wants
#from_attributes=true lets pydantic read student.marks(an object) not only student["marks"]
class StudentResponse(StudentCreate):
    model_config=ConfigDict(from_attributes=True) #{marks=90} accessing this is quite difficult as it is dict (marks=80) this is object
    @computed_field                #fron_att=true so tht pydantic can read data from db object
    @property
    def grade(self) -> str:
        if self.marks>=90:
            return "A+"
        elif self.marks>=80:
            return "A"
        elif self.marks>=70:
            return "B"
        elif self.marks>=60:
            return "C"
        else:
            return "F"

#part 7: get_db()- one session per request
#opens a session, gives it to the endpoint, always closes it, replaces load_data/save_data
"""
wht this func does is it opens a session, pauses at yield while the endpoint does its work and once the ep gets its work done
the session will be closed
"""
def get_db():
    db=SessionLocal()   #responsibe for opening the session for our db
    try:
        yield db    #until endpoint db se vapas na aa jaye
    finally:
        db.close()    #as soon as endpoint returns from db,close the db in order to ensure security

#part 8: create the fastapi app
from fastapi import FastAPI, Path, Depends
from sqlalchemy.orm import Session
app=FastAPI()

#tags basically adds a particular endpoint to its respective group
#part 9: GET one student
@app.get("/student/{student_id}",response_model=StudentResponse, tags=["GET ROUTE"])
def get_student(
    student_id : str=Path(..., description="the Id of the student"),
    db: Session= Depends(get_db)  #we r fetching data from db not from json so we create a session for db
):    #depends get_db => before running this endpoint, run the get_db() func and give me wht it returns
    student=db.get(Student, student_id)   #in sql it will be converted like this select...where id="S001"
    if student is None:
        raise HTTPException(status_code=404, detail=f"Student with the Id '{student_id}' not found")
    return student

#part 10: POST- create a student
from sqlalchemy.exc import IntegrityError
@app.post('/CreateStudent',response_model=StudentResponse, status_code=201, tags=["POST ROUTE"])
def create_student(student : StudentCreate,
                   db : Session=Depends(get_db)):
    if db.get(Student, student.id):
        raise HTTPException(status_code=400, detail=f"student with ID'{student_id}' already exists")
    new_student=Student(**student.model_dump())    #** means whtever is in json format convert into object nd model_dump means : => = colon replaced by =
    db.add(new_student)
    try:
        db.commit()
    except IntegrityError:
        raise HTTPException(status_code=400,detail=f"roll no '{student.id}' already used by another stud")
    db.refresh(new_student)
    return new_student

#part 11:PUT update a student
@app.put('/UpdateStudent/{student_id}', tags=["PUT ROUTE"])
def update_student(student_update : StudentUpdate,
                   student_id : str=Path(..., description="id of the student"),
                   db : Session=Depends(get_db)):
    student=db.get(Student, student_id)
    if student is None:
        raise HTTPException(status_code=404,deatil=f"student with id '{student_id}' does not found")
    changes=student_update.model_dump(exclude_unset=True)   #update only the fields sent by the user
    for key, value in changes.items():
        setattr(student,key,value)
    try:
        db.commit()
    except IntegrityError:
            raise HTTPException(status_code=400,detail=f"roll no '{student.id}' already used by another stud")
    db.refresh(student)
    return student

#part 12: delete
@app.delete("/DeleteStudent/{student_id}", tags=["DELETE ROUTE"])
def DeleteStudent(student_id:str=Path(..., description="id of the student"),
                  db : Session=Depends(get_db)):
    student=db.get(Student,student_id)
    if student is None:
            raise HTTPException(status_code=404,detail=f"student with id '{student_id}' does not found")
    db.delete(student)
    db.commit()
    return {"message": f"student '{student_id}' deleted successfully"}