from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime

engine = create_engine('sqlite:///snatch.db')

Base = declarative_base()

class Good(Base):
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

    def __repr__(self):
        return f"<Good(name='{self.name}', price='{self.price}', marketplace='{self.marketplace}')>"
    
Base.metadata.create_all(engine)

Session = sessionmaker(bind=engine)
session = Session()

new_good = Good(name='iPhone 17 Pro Max',
                price=200000,
                disc_price=180000,
                rating=4.8,
                reviews=4356,
                marketplace='OZON',
                delivery_date=datetime.strptime('25.02.26', '%d.%m.%y'),
                collection_date=datetime.strptime('22.02.26', '%d.%m.%y'))
session.add(new_good)
session.commit()
good = session.query(Good).filter_by(name='iPhone 17 Pro Max').first()
print(good)

session.close()

