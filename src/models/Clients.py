from sqlalchemy import Column, Integer, String, Date, func
from src.models import Base, session
import enum

class IdentificationTypeE (str, enum.Enum):
    CC = 'CC'
    CE = 'CE'
    NIT = 'NIT'

class ClientStatusE(str,enum.Enum):
    ACTIVE = "ACTIVE"
    INACTIVE = "INACTIVE"
    SUSPENDED = "SUSPENDED"

class Clients(Base):
    __tablename__ = 'Clients'

    id = Column(Integer, primary_key=True)
    IdentificationType = Column(String(5), nullable=False)
    IdentificationNumber = Column(String(45), nullable=False)
    Name = Column(String(55), nullable=False)
    Address = Column(String(45), nullable=False)
    Phone = Column(String(25), nullable=False)
    Email = Column(String(45), nullable=False)
    Birthdate = Column(Date, nullable=True)
    Age = Column(Integer, nullable=True)
    RegistrationDate = Column(Date, nullable=False)
    ClientStatus = Column(String(10), nullable=False)

    def __init__(self, IdentificationType, IdentificationNumber, Name, Address, Phone, Email, Birthdate=None, Age=None, RegistrationDate=None, ClientStatus= ClientStatusE.ACTIVE.value):
        self.IdentificationType = IdentificationType
        self.IdentificationNumber = IdentificationNumber
        self.Name = Name
        self.Address = Address
        self.Phone = Phone
        self.Email = Email
        self.Birthdate = Birthdate
        self.Age = Age
        self.RegistrationDate = RegistrationDate
        self.ClientStatus = ClientStatus

    def __repr__(self):
        return f"<Client(id={self.id}, IdentificationType='{self.IdentificationType}', IdentificationNumber='{self.IdentificationNumber}', Name='{self.Name}', Address='{self.Address}', Phone='{self.Phone}', Email='{self.Email}', Birthdate={self.Birthdate}, Age={self.Age}, RegistrationDate={self.RegistrationDate}, ClientStatus='{self.ClientStatus}')>"

    def get_paginated(page, per_page):
        total_clients = session.query(func.count(Clients.id)).scalar()
        clients = session.query(Clients).offset((page - 1) * per_page).limit(per_page).all()
        return clients, total_clients

    def get_by_id(client_id):
        client = session.query(Clients).filter_by(id=client_id).first()
        return client

    def get_by_identification_number(identification_number):
        client = session.query(Clients).filter_by(IdentificationNumber=identification_number).first()
        return client

    def save(self):
        session.add(self)
        session.commit()

    def update(self):
        session.commit()