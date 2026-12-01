from sqlalchemy import Column, Integer, String, func, DateTime, ForeignKey, Numeric
from src.models import Base, session

class Invoice(Base):
    __tablename__ = 'invoices'

    id = Column(Integer, primary_key=True, autoincrement=True)
    InvoiceNumber = Column(String(60), nullable=False)
    InvoiceDate = Column(DateTime, nullable=False)
    TaxID = Column(String(15), nullable=False)
    CompanyNumber = Column(String(25), nullable=False)
    UserName = Column(String(45), nullable=False)
    CustomerName = Column(String(55), nullable=False)
    TotalItems = Column(Integer, nullable=False)
    IVA = Column(Numeric(10, 2), nullable=False) 
    TotalAmount = Column(Numeric(10, 2), nullable=False)
    Clients_Id = Column(Integer, ForeignKey('Clients.id'), nullable=False)
    Users_Id = Column(Integer, ForeignKey('users.id'), nullable=False)

    def __init__(self, InvoiceNumber, InvoiceDate, TaxID, CompanyNumber, UserName, CustomerName, TotalItems, IVA, TotalAmount, Clients_Id, Users_Id):
        self.InvoiceNumber = InvoiceNumber
        self.InvoiceDate = InvoiceDate
        self.TaxID = TaxID
        self.CompanyNumber = CompanyNumber
        self.UserName = UserName
        self.CustomerName = CustomerName
        self.TotalItems = TotalItems
        self.IVA = IVA
        self.TotalAmount = TotalAmount
        self.Clients_Id = Clients_Id
        self.Users_Id = Users_Id

    def __repr__(self):
        return f"<Invoice(id={self.id}, InvoiceNumber='{self.InvoiceNumber}', InvoiceDate='{self.InvoiceDate}', TaxID='{self.TaxID}', CompanyNumber='{self.CompanyNumber}', UserName='{self.UserName}', CustomerName='{self.CustomerName}', TotalItems={self.TotalItems}, IVA={self.IVA}, TotalAmount={self.TotalAmount}, Clients_Id={self.Clients_Id}, Users_Id={self.Users_Id})>"

    def get_paginated (page, per_page):
        total_invoices = session.query(func.count(Invoice.id)).scalar()
        invoices = session.query(Invoice).offset((page - 1) * per_page).limit(per_page).all()
        return invoices, total_invoices

    def get_by_id(invoice_id):
        invoice = session.query(Invoice).filter_by(id=invoice_id).first()
        return invoice

    def get_by_invoice_number(invoice_number):
        invoice = session.query(Invoice).filter_by(InvoiceNumber=invoice_number).first()
        return invoice

    def save(self):
        session.add(self)
        session.commit()

    def update(self):
        session.commit()