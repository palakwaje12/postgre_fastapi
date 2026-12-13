"""
python will interact with postgresql directly without any fastapi routes or endpoints
"""

import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, text, Column, String, Integer
from sqlalchemy.orm import DeclarativeBase, sessionmaker

#w/o this step not poss to establish connection betw database url
#step 1: get the url from .env file
load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL")
print(f"Database URL: {DATABASE_URL}")

#step 2:engine = the road to the db
engine=create_engine(DATABASE_URL, echo=True)
with engine.connect() as conn:
    version=conn.execute(text("SELECT version()")).scalar()
    print(f"connected to {version.split(",")[0]}")

#.all()-> every row
#.first() -> only the first row
#.scalar() -> only the first value of the first row

"""DeclarativeBase-> SQLAlchemy's parent class that gives power to create tables 
we make our own base once and every table inherits from it.
like pydantic: haves BaseModel which gives validations
similiarly we hv Base which gives powers to create tables"""
class Base(DeclarativeBase):
    pass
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

#session means my req will be end to end attached to postgre
#step 4: Session=one visit,do work,commit,close
SessionLocal=sessionmaker(bind=engine)
db=SessionLocal()
if db.get(Student, "S001") is None:
    db.add(Student(id="S001",name="Palak",age=19,course="Python",marks=90))
    db.commit()  #permanent changes to the database

#read it back
for i in db.query(Student).all():    #i is object here
    print(i.id,i.name,i.age,i.marks,i.course)         #it is like object.attributename

#update
palak=db.get(Student,"S001")        #db. means ORM operations
db.commit()
print(palak.marks)
print(palak.age) 

