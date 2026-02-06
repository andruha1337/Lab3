from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, DECIMAL, Float, SmallInteger
from sqlalchemy.orm import relationship
from database import Base
from datetime import datetime

class Department(Base):
    __tablename__ = "Departments"

    DEPT_ID = Column(Integer, primary_key=True, index=True) 
    NAME = Column(String(20))
    INFO = Column(String(40))

    goods = relationship("Good", back_populates="department")
    workers = relationship("Worker", back_populates="department")

class Worker(Base):
    __tablename__ = "Workers"

    WORKERS_ID = Column(Integer, primary_key=True, index=True) 
    NAME = Column(String(20))
    ADDRESS = Column(String(40))
    DEPT_ID = Column(Integer, ForeignKey("Departments.DEPT_ID"))
    INFORMATION = Column(String(20))

    department = relationship("Department", back_populates="workers")

class Good(Base):
    __tablename__ = "Goods"

    GOOD_ID = Column(Integer, primary_key=True, index=True)
    NAME = Column(String(20))
    PRICE = Column(Float) 
    QUANTITY = Column(Integer)
    PRODUCER = Column(String(20))
    DEPT_ID = Column(Integer, ForeignKey("Departments.DEPT_ID"))
    DESCRIPTION = Column(String(100)) 

    department = relationship("Department", back_populates="goods")
    sales = relationship("Sale", back_populates="good")

from sqlalchemy import Date

class Sale(Base):
    __tablename__ = "Sales"

    SALE_ID = Column(Integer, primary_key=True, index=True)
    CHECK_NO = Column(Integer)
    GOOD_ID = Column(Integer, ForeignKey("Goods.GOOD_ID"))
    DATE_SALE = Column(Date, default=datetime.utcnow) 
    QUANTITY = Column(SmallInteger)

    good = relationship("Good", back_populates="sales")
