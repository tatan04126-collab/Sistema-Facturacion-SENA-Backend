from sqlalchemy import Column, Integer, String, Date, func
from src.models import Base, session
from werkzeug.security import generate_password_hash, check_password_hash
import enum

class RoleE(str,enum.Enum):
    ADMIN = "ADMIN"
    SELLER = "SELLER"
    SELLER_1 = "SELLER_1"
    INVENTORY = "INVENTORY"
    INVENTORY_1 = "INVENTORY_1"
    PENDING = "PENDING"

class UserStatusE(str,enum.Enum):
    ACTIVE = "ACTIVE"
    INACTIVE = "INACTIVE"
    SUSPENDED = "SUSPENDED"

class Users(Base):
    __tablename__ = 'users'

    id = Column(Integer, primary_key=True)
    IdentificationType = Column(String(5), nullable=False)
    IdentificationNumber = Column(String(45), nullable=False)
    Name = Column(String(55), nullable=False)
    Address = Column(String(45), nullable=True)
    Phone = Column(String(25), nullable=True)
    Email = Column(String(45), nullable=True)
    Birthdate = Column(Date, nullable=True)
    Age = Column(Integer, nullable=True)
    RegistrationDate = Column(Date, nullable=False)
    WithdrawalDate = Column(Date, nullable=True)
    UserStatus = Column(String(10), nullable=False)
    Role = Column(String(30), nullable=False)
    Password_hash = Column(String(255), nullable=False)

    def __init__(self, IdentificationType, IdentificationNumber, Name, Address=None, Phone=None, Email=None, Birthdate=None, Age=None, RegistrationDate=None, WithdrawalDate=None, UserStatus= UserStatusE.ACTIVE.value, Role= RoleE.PENDING.value, Password=None):
        self.IdentificationType = IdentificationType
        self.IdentificationNumber = IdentificationNumber
        self.Name = Name
        self.Address = Address
        self.Phone = Phone
        self.Email = Email
        self.Birthdate = Birthdate
        self.Age = Age
        self.RegistrationDate = RegistrationDate
        self.WithdrawalDate = WithdrawalDate
        self.UserStatus = UserStatus
        self.Role = Role
        self.Password_hash = generate_password_hash(Password)

    def __repr__(self):
        return f"<User(id={self.id}, IdentificationType='{self.IdentificationType}', IdentificationNumber='{self.IdentificationNumber}', Name='{self.Name}', Address='{self.Address}', Phone='{self.Phone}', Email='{self.Email}', Birthdate={self.Birthdate}, Age={self.Age}, RegistrationDate={self.RegistrationDate}, WithdrawalDate={self.WithdrawalDate}, UserStatus='{self.UserStatus}', Role='{self.Role}', Password_hash='{self.Password_hash}')>"
    
    def get_paginated(page, per_page):
        total_users = session.query(func.count(Users.id)).scalar()
        users = session.query(Users).offset((page - 1) * per_page).limit(per_page).all()
        return users, total_users

    def get_by_id(user_id):
        user = session.query(Users).filter_by(id=user_id).first()
        return user

    def get_by_IdentificationNumber(IdentificationNumber):
        user = session.query(Users).filter_by(IdentificationNumber=IdentificationNumber).first()
        return user

    def check_password(self, password):
        return check_password_hash(self.Password_hash, password)

    def save(self):
        session.add(self)
        session.commit()

    def update(self):
        session.commit()