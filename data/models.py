from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker


class Model:
    def __init__(self, engine=create_engine('sqlite:///data/snatch.db'),
                Base=declarative_base()):
        self.engine = engine
        self.Base = Base
        self.Session = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)
    
    def init_db(self):
        self.Base.metadata.create_all(self.engine)

db_Model = Model()

class Product(db_Model.Base):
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
  
class Journal(db_Model.Base):
    __tablename__ = 'journal'
    
    id = Column(Integer, primary_key=True)
    request = Column(String(250), nullable=True)
    err_code = Column(Integer, nullable=True)
    timestamp = Column(DateTime, nullable=False)

