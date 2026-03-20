""" This file does four main things:

Connects SQLAlchemy to PostgreSQL

Creates a session factory

Creates a base class for your models

Provides a database session per request (FastAPI-style) """


from sqlalchemy import create_engine #create_engine creates a connection manager to the database. it connects only when needed

from sqlalchemy.ext.declarative import declarative_base #This lets you define models as Python classes

from sqlalchemy.orm import sessionmaker #Used to create database sessions

import psycopg2
from psycopg2.extras import RealDictCursor
import time
from .config import settings 




SQLALCHEMY_DATABASE_URL = f'postgresql://{settings.database_username}:{settings.database_password}@{settings.database_hostname}:{settings.database_port}/{settings.database_name}' #tels SQLAlchemy the Db type, username, password, host, DB name

engine = create_engine(SQLALCHEMY_DATABASE_URL)#the gateway to PostgreSQL. It handles talking to psycopg2

SessionLocal = sessionmaker(autocommit= False, autoflush= False, bind= engine) #This creates a session factory. autocommit=False prevents accidental writes, one must explictly call 'db.commit()', autoflush=False: SQLAlchemy won’t auto-push changes to the DB, bind=engine Tells the session: Use this engine to talk to the database

Base = declarative_base() #this is the parent class for all models and every model must inherit from it

#Dependency
#This is a dependency function for FastAPI. it creates a new DB session, gives it to a request and closes it after the request finishes
def get_db(): 
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()



#no longer used in our application
# while True:

#     try:
#         conn = psycopg2.connect(host='localhost', database='fastapi', user='postgres', password='Olamide321', cursor_factory=RealDictCursor)
#         cursor = conn.cursor()
#         print("Database connection was successful!")
#         break
#     except Exception as error:
#         print("Connecting to db failed")
#         print("Error: ", error)
#         time.sleep(2)