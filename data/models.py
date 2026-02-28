from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker


engine = create_engine('sqlite:///data/snatch.db')

Base = declarative_base()

class Product(Base):
    __tablename__ = 'goods'

    id = Column(Integer, primary_key=True)
    name = Column(String(250), nullable=False)
    price = Column(Float(250), nullable=False)
    disc_price = Column(Float(250), nullable=False)
    rating = Column(Float(250), nullable=True)
    reviews = Column(Integer, nullable=True)
    marketplace = Column(String(250), nullable=False)
    delivery_date = Column(DateTime, nullable=False)
    collection_date = Column(DateTime, nullable=False)
    link = Column(String(250), nullable=False)
  
class Journal(Base):
    __tablename__ = 'journal'
    
    id = Column(Integer, primary_key=True)
    request = Column(String(250), nullable=True)
    err_code = Column(Integer, nullable=True)
    timestamp = Column(DateTime, nullable=False)

def init_db():
    Base.metadata.create_all(engine)

Session = sessionmaker(autocommit=False, autoflush=False, bind=engine)

