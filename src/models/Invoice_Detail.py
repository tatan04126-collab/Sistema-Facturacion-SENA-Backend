from sqlalchemy import Column, Integer, String, func, DateTime, ForeignKey, Numeric
from src.models import Base, session

class InvoiceDetail(Base):
    __tablename__ = 'Invoice_Detail'

    id = Column(Integer, primary_key=True, autoincrement=True)
    InvoiceID = Column(Integer, ForeignKey('invoices.id'), nullable=False)
    ProductID = Column(Integer, ForeignKey('Inventories.id'), nullable=False)
    ProductName = Column(String(100), nullable=False)
    UnitValue = Column(Numeric(10, 2), nullable=False)
    ProductQuantity = Column(Integer, nullable=False)
    IVAPercentage = Column(Numeric(5, 2), nullable=False)
    TotalAmount = Column(Numeric(10, 2), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())


    def __init__(self, InvoiceID, ProductID, ProductName, UnitValue, ProductQuantity, IVAPercentage, TotalAmount):
        self.InvoiceID = InvoiceID
        self.ProductID = ProductID
        self.ProductName = ProductName
        self.UnitValue = UnitValue
        self.ProductQuantity = ProductQuantity
        self.IVAPercentage = IVAPercentage
        self.TotalAmount = TotalAmount

    def __repr__(self):
        return f"<InvoiceDetail {self.id}>"

    def get_paginated (page, per_page):
        total_invoices_Detail = session.query(func.count(InvoiceDetail.id)).scalar()
        invoices_Detail = session.query(InvoiceDetail).offset((page - 1) * per_page).limit(per_page).all()
        return invoices_Detail, total_invoices_Detail

    def get_by_id(invoice_detail_id):
        invoice = session.query(InvoiceDetail).filter_by(id=invoice_detail_id).first()
        return invoice

    def get_by_invoice_id(invoice_id):
        invoice_details = session.query(InvoiceDetail).filter_by(InvoiceID=invoice_id).all()
        return invoice_details

    def get_by_invoice_and_product(invoice_id, product_id):
        return session.query(InvoiceDetail).filter_by(
            InvoiceID=invoice_id,
            ProductID=product_id
        ).first()

    def save(self):
        session.add(self)
        session.commit()

    def update(self):
        session.commit()

    def delete(self):
        session.delete(self)
        session.commit()