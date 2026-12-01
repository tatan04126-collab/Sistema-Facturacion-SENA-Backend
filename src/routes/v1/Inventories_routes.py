from flask import Blueprint, jsonify, request
from src.models.Inventories import Inventories
from src.models.Users import Users, UserStatusE, RoleE
from datetime import datetime
from src.utils.auth import token_required, role_required


Inventories_bp = Blueprint('Inventories_v1', __name__, url_prefix = '/api/v1')

@Inventories_bp.route('/Inventories', methods=['GET'])
@token_required
@role_required(RoleE.ADMIN, RoleE.SELLER, RoleE.INVENTORY)
def get_Inventories():
    page = request.args.get('page', default=1, type=int)
    per_page = request.args.get('per_page', default=10, type=int)
    inventories, total_inventories = Inventories.get_paginated(page = page, per_page = per_page)
    total_pages = (total_inventories + per_page - 1) // per_page
    return jsonify({
        'data':
                [{
                'id': inventory.id,
                'name': inventory.name,
                'description': inventory.description,
                'Brand': inventory.Brand,
                'Category': inventory.Category,
                'UnitOfMeasure': inventory.UnitOfMeasure,
                'IVA_Percentage': inventory.IVA_Percentage,
                'StockQuantity': inventory.StockQuantity,
                'UnitValue': inventory.UnitValue,
                'DueDate': inventory.DueDate,
                'EntryDate': inventory.EntryDate,
                'Category_id': inventory.Category_id
            } for inventory in inventories],
            'meta': {
                'page': page,
                'per_page': per_page,
                'total_pages': total_pages,                
                'total_inventories': total_inventories,
                'has_next': page < total_pages,
                'has_prev': page > 1
            }
        }
    ),200

@Inventories_bp.route('/Inventories/<int:inventory_id>', methods=['GET'])
@token_required
@role_required(RoleE.ADMIN, RoleE.SELLER, RoleE.INVENTORY)
def get_inventory_by_id(inventory_id):
    inventory = Inventories.get_by_id(inventory_id)
    if inventory:
        return jsonify({
            'id': inventory.id,
            'name': inventory.name,
            'description': inventory.description,
            'Brand': inventory.Brand,
            'Category': inventory.Category,
            'UnitOfMeasure': inventory.UnitOfMeasure,
            'IVA_Percentage': inventory.IVA_Percentage,
            'StockQuantity': inventory.StockQuantity,
            'UnitValue': inventory.UnitValue,
            'DueDate': inventory.DueDate,
            'EntryDate': inventory.EntryDate,
            'Category_id': inventory.Category_id
        })
    else:
        return jsonify({'message': 'Inventory not found'}), 404

@Inventories_bp.route('/Inventories', methods=['POST'])
@token_required
@role_required(RoleE.ADMIN, RoleE.INVENTORY_1)
def post_category():
    data = request.get_json()
    name = data.get('name')
    description = data.get('description')
    Brand = data.get('Brand')
    Category = data.get('Category')
    UnitOfMeasure = data.get('UnitOfMeasure')
    IVA_Percentage = data.get('IVA_Percentage')
    StockQuantity = data.get('StockQuantity')
    UnitValue = data.get('UnitValue')
    DueDate = data.get('DueDate')
    EntryDate = data.get('EntryDate')
    Category_id = data.get('Category_id')

    errors = {}

    if not name:
        errors['name'] = 'Name is required'
    else:
        existing_inventory = Inventories.get_by_name(name)
        if existing_inventory: 
            errors['name'] = 'Name already exists. Please choose a different name.'

    if not description:
        errors['description'] = 'Description is required'

    if not Brand:
        errors['Brand'] = 'Brand is required'

    if not Category:
        errors['Category'] = 'Category is required'

    if not UnitOfMeasure:
        errors['UnitOfMeasure'] = 'Unit of Measure is required'

    if IVA_Percentage is None:
        errors['IVA_Percentage'] = 'IVA Percentage is required'

    if StockQuantity is None:
        errors['StockQuantity'] = 'Stock Quantity is required'
    else:
        try:
            StockQuantity = int(StockQuantity)
            if StockQuantity < 0:
                errors['StockQuantity'] = 'Stock Quantity must be a non-negative integer'
        except ValueError:
            errors['StockQuantity'] = 'Stock Quantity must be a number'

    if UnitValue is None:
        errors['UnitValue'] = 'Unit Value is required'
    else:
        try:
            UnitValue = int(UnitValue)
            if UnitValue < 0:
                errors['UnitValue'] = 'Unit Value must be a non-negative integer'
        except ValueError:
            errors['UnitValue'] = 'Unit Value must be a number'

    if not DueDate:
        errors['DueDate'] = 'Due Date is required'
    else:
        try:
            DueDate = datetime.strptime(DueDate, '%d-%m-%Y').date()
        except ValueError:
            errors['DueDate'] = 'Due Date must be in DD-MM-YYYY format'

    if not EntryDate:
        errors['EntryDate'] = 'Entry Date is required'
    else:
        try:
            EntryDate = datetime.strptime(EntryDate, '%d-%m-%Y').date()
        except ValueError:
            errors['EntryDate'] = 'Entry Date must be in DD-MM-YYYY format'

    if errors:
        return jsonify({'Success': False,
                            'message': 'Errors in data validation',
                            'Validation-error': errors}), 400

    new_category = Inventories(name=name, description=description, Brand=Brand, Category=Category, UnitOfMeasure=UnitOfMeasure, IVA_Percentage=IVA_Percentage, StockQuantity=StockQuantity, UnitValue=UnitValue, DueDate=DueDate, EntryDate=EntryDate, Category_id=Category_id)
    Inventories.save(new_category)

    return jsonify({
        'Success': True,
        'id': new_category.id,
        'name': new_category.name,
        'description': new_category.description,
        'Brand': new_category.Brand,
        'Category': new_category.Category,
        'UnitOfMeasure': new_category.UnitOfMeasure,
        'IVA_Percentage': new_category.IVA_Percentage,
        'StockQuantity': new_category.StockQuantity,
        'UnitValue': new_category.UnitValue,
        'DueDate': new_category.DueDate,
        'EntryDate': new_category.EntryDate,
        'Category_id': new_category.Category_id
    }), 201

@Inventories_bp.route('/Inventories/<int:inventory_id>', methods=['PUT'])
@token_required
@role_required(RoleE.ADMIN, RoleE.INVENTORY_1)
def update_inventory(inventory_id):
    inventory = Inventories.get_by_id(inventory_id)
    if not inventory:
        return jsonify({'message': 'Inventory not found'}), 404

    data = request.get_json()
    name = data.get('name')
    description = data.get('description')
    Brand = data.get('Brand')
    Category = data.get('Category')
    UnitOfMeasure = data.get('UnitOfMeasure')
    IVA_Percentage = data.get('IVA_Percentage')
    StockQuantity = data.get('StockQuantity')
    UnitValue = data.get('UnitValue')
    DueDate = data.get('DueDate')
    EntryDate = data.get('EntryDate')
    Category_id = data.get('Category_id')

    errors = {}

    if not name:
        errors['name'] = 'Name is required'

    if not description:
        errors['description'] = 'Description is required'

    if not Brand:
        errors['Brand'] = 'Brand is required'

    if not Category:
        errors['Category'] = 'Category is required'

    if not UnitOfMeasure:
        errors['UnitOfMeasure'] = 'Unit of Measure is required'

    if IVA_Percentage is None:
        errors['IVA_Percentage'] = 'IVA Percentage is required'

    if StockQuantity is None:
        errors['StockQuantity'] = 'Stock Quantity is required'
    else:
        try:
            StockQuantity = int(StockQuantity)
            if StockQuantity < 0:
                errors['StockQuantity'] = 'Stock Quantity must be a non-negative integer'
        except ValueError:
            errors['StockQuantity'] = 'Stock Quantity must be a number'

    if UnitValue is None:
        errors['UnitValue'] = 'Unit Value is required'
    else:
        try:
            UnitValue = int(UnitValue)
            if UnitValue < 0:
                errors['UnitValue'] = 'Unit Value must be a non-negative integer'
        except ValueError:
            errors['UnitValue'] = 'Unit Value must be a number'

    if not DueDate:
        errors['DueDate'] = 'Due Date is required'
    else:
        try:
            DueDate = datetime.strptime(DueDate, '%d-%m-%Y').date()
        except ValueError:
            errors['DueDate'] = 'Due Date must be in DD-MM-YYYY format'

    if not EntryDate:
        errors['EntryDate'] = 'Entry Date is required'
    else:
        try:
            EntryDate = datetime.strptime(EntryDate, '%d-%m-%Y').date()
        except ValueError:
            errors['EntryDate'] = 'Entry Date must be in DD-MM-YYYY format'

    if not Category_id:
        errors['Category_id'] = 'Category ID is required'

    if errors:
        return jsonify({'Validation-error': errors}), 400

    inventory.name = name
    inventory.description = description
    inventory.Brand = Brand
    inventory.Category = Category
    inventory.UnitOfMeasure = UnitOfMeasure
    inventory.IVA_Percentage = IVA_Percentage
    inventory.StockQuantity = StockQuantity
    inventory.UnitValue = UnitValue
    inventory.DueDate = DueDate
    inventory.EntryDate = EntryDate
    inventory.Category_id = Category_id

    Inventories.update(inventory)

    return jsonify({
        'Success': True,
        'id': inventory.id,
        'name': inventory.name,
        'description': inventory.description,
        'Brand': inventory.Brand,
        'Category': inventory.Category,
        'UnitOfMeasure': inventory.UnitOfMeasure,
        'IVA_Percentage': inventory.IVA_Percentage,
        'StockQuantity': inventory.StockQuantity,
        'UnitValue': inventory.UnitValue,
        'DueDate': inventory.DueDate,
        'EntryDate': inventory.EntryDate,
        'Category_id': inventory.Category_id
    }), 200