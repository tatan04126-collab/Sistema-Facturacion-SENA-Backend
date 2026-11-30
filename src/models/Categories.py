from sqlalchemy import Column, Integer, String, func
from src.models import Base, session


class Categories(Base):
    __tablename__ = 'categories'

    id = Column(Integer, primary_key=True)
    name = Column(String(50), nullable=False)

    def __init__(self, name): 
        self.name = name

    def __repr__(self):
        return f"<category(id={self.id}, name='{self.name}')>"

    def get_paginated (page, per_page):
        total_categories = session.query(func.count(Categories.id)).scalar()
        categories = session.query(Categories).offset((page - 1) * per_page).limit(per_page).all()
        return categories, total_categories

    def get_by_id(category_id):
        category = session.query(Categories).filter_by(id=category_id).first()
        return category

    def get_by_name(name):
        category = session.query(Categories).filter_by(name=name).first()
        return category

    def save(self):
        session.add(self)
        session.commit()

    def update(self):
        session.commit()