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
def post_inventory():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        data = {}

    name = data.get('name')
    description = data.get('description')
    Brand = data.get('Brand')
    Category = data.get('Category')
    UnitOfMeasure = data.get('UnitOfMeasure')
    IVA_Percentage = data.get('IVA_Percentage')
    StockQuantity = data.get('StockQuantity', 0)
    UnitValue = data.get('UnitValue')
    DueDate = data.get('DueDate')
    EntryDate = data.get('EntryDate')
    Category_id = data.get('Category_id')

    errors = {}

    if not isinstance(name, str) or not name.strip():
        errors['name'] = 'Name is required'
    else:
        existing_inventory = Inventories.get_by_name(name)

        if existing_inventory:
            errors['name'] = 'Name already exists'

    if UnitValue is None:
        errors['UnitValue'] = 'Unit Value is required'
    else:
        try:
            UnitValue = int(UnitValue)

            if UnitValue < 0:
                errors['UnitValue'] = 'Unit Value must be a non-negative number'

        except (ValueError, TypeError):
            errors['UnitValue'] = 'Unit Value must be a number'

    if StockQuantity is None:
        errors['StockQuantity'] = 'Stock Quantity is required'
    else:
        try:
            StockQuantity = int(StockQuantity)

            if StockQuantity < 0:
                errors['StockQuantity'] = 'Stock Quantity must be a non-negative number'

        except (ValueError, TypeError):
            errors['StockQuantity'] = 'Stock Quantity must be a number'

    if Category_id is None:
        errors['Category_id'] = 'Category ID is required'
    else:
        try:
            Category_id = int(Category_id)

            from src.models.Categories import Categories

            category = Categories.get_by_id(Category_id)

            if not category:
                errors['Category_id'] = 'Category ID does not exist'

        except (ValueError, TypeError):
            errors['Category_id'] = 'Category ID must be a number'

    if IVA_Percentage is not None:
        try:
            IVA_Percentage = int(IVA_Percentage)

            if IVA_Percentage < 0:
                errors['IVA_Percentage'] = 'IVA Percentage must be non-negative'

        except (ValueError, TypeError):
            errors['IVA_Percentage'] = 'IVA Percentage must be a number'

    if DueDate:
        try:
            DueDate = datetime.strptime(DueDate, '%d-%m-%Y').date()
        except (ValueError, TypeError):
            errors['DueDate'] = 'Due Date must be in DD-MM-YYYY format'
    else:
        DueDate = None

    if EntryDate:
        try:
            EntryDate = datetime.strptime(EntryDate, '%d-%m-%Y').date()
        except (ValueError, TypeError):
            errors['EntryDate'] = 'Entry Date must be in DD-MM-YYYY format'
    else:
        EntryDate = None

    if errors:
        return jsonify({
            'success': False,
            'message': 'Errors in data validation',
            'validation-errors': errors
        }), 400

    new_inventory = Inventories(
        name=name,
        description=description,
        Brand=Brand,
        Category=Category,
        UnitOfMeasure=UnitOfMeasure,
        IVA_Percentage=IVA_Percentage,
        StockQuantity=StockQuantity,
        UnitValue=UnitValue,
        DueDate=DueDate,
        EntryDate=EntryDate,
        Category_id=Category_id
    )

    new_inventory.save()

    return jsonify({
        'success': True,
        'id': new_inventory.id,
        'name': new_inventory.name,
        'description': new_inventory.description,
        'Brand': new_inventory.Brand,
        'Category': new_inventory.Category,
        'UnitOfMeasure': new_inventory.UnitOfMeasure,
        'IVA_Percentage': new_inventory.IVA_Percentage,
        'StockQuantity': new_inventory.StockQuantity,
        'UnitValue': new_inventory.UnitValue,
        'DueDate': new_inventory.DueDate.strftime('%d-%m-%Y') if new_inventory.DueDate else None,
        'EntryDate': new_inventory.EntryDate.strftime('%d-%m-%Y') if new_inventory.EntryDate else None,
        'Category_id': new_inventory.Category_id
    }), 201

@Inventories_bp.route('/Inventories/<int:inventory_id>', methods=['PUT'])
@token_required
@role_required(RoleE.ADMIN, RoleE.INVENTORY_1)
def update_inventory(inventory_id):

    inventory = Inventories.get_by_id(inventory_id)

    if not inventory:
        return jsonify({
            'success': False,
            'message': 'Inventory not found'
        }), 404

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        data = {}

    errors = {}
    values = {}

    if 'name' in data:
        name = data.get('name')

        if not isinstance(name, str) or not name.strip():
            errors['name'] = 'Name is required'
        elif name != inventory.name:
            existing_inventory = Inventories.get_by_name(name)

            if existing_inventory and existing_inventory.id != inventory.id:
                errors['name'] = 'Name already exists'

        values['name'] = name

    if 'UnitValue' in data:
        UnitValue = data.get('UnitValue')

        if UnitValue is None:
            errors['UnitValue'] = 'Unit Value is required'
        else:
            try:
                UnitValue = int(UnitValue)

                if UnitValue < 0:
                    errors['UnitValue'] = 'Unit Value must be a non-negative number'
                else:
                    values['UnitValue'] = UnitValue

            except (ValueError, TypeError):
                errors['UnitValue'] = 'Unit Value must be a number'

    if 'StockQuantity' in data:
        StockQuantity = data.get('StockQuantity')

        if StockQuantity is None:
            errors['StockQuantity'] = 'Stock Quantity is required'
        else:
            try:
                StockQuantity = int(StockQuantity)

                if StockQuantity < 0:
                    errors['StockQuantity'] = 'Stock Quantity must be a non-negative number'
                else:
                    values['StockQuantity'] = StockQuantity

            except (ValueError, TypeError):
                errors['StockQuantity'] = 'Stock Quantity must be a number'

    if 'Category_id' in data:
        Category_id = data.get('Category_id')

        if Category_id is None:
            errors['Category_id'] = 'Category ID is required'
        else:
            try:
                Category_id = int(Category_id)

                from src.models.Categories import Categories

                category = Categories.get_by_id(Category_id)

                if not category:
                    errors['Category_id'] = 'Category ID does not exist'
                else:
                    values['Category_id'] = Category_id

            except (ValueError, TypeError):
                errors['Category_id'] = 'Category ID must be a number'

    if 'IVA_Percentage' in data:
        IVA_Percentage = data.get('IVA_Percentage')

        if IVA_Percentage is None:
            errors['IVA_Percentage'] = 'IVA Percentage is required'
        else:
            try:
                IVA_Percentage = int(IVA_Percentage)

                if IVA_Percentage < 0:
                    errors['IVA_Percentage'] = 'IVA Percentage must be non-negative'
                else:
                    values['IVA_Percentage'] = IVA_Percentage

            except (ValueError, TypeError):
                errors['IVA_Percentage'] = 'IVA Percentage must be a number'

    for field in ('DueDate', 'EntryDate'):
        if field in data:
            date_value = data.get(field)

            if date_value is None:
                values[field] = None
            else:
                try:
                    values[field] = datetime.strptime(
                        date_value, '%d-%m-%Y'
                    ).date()
                except (ValueError, TypeError):
                    errors[field] = f'{field} must be in DD-MM-YYYY format'

    optional_fields = (
        'description',
        'Brand',
        'Category',
        'UnitOfMeasure'
    )

    for field in optional_fields:
        if field in data:
            values[field] = data[field]

    if errors:
        return jsonify({
            'success': False,
            'message': 'Errors in data validation',
            'validation-errors': errors
        }), 400

    for field, value in values.items():
        setattr(inventory, field, value)

    Inventories.update(inventory)

    return jsonify({
        'success': True,
        'id': inventory.id,
        'name': inventory.name,
        'description': inventory.description,
        'Brand': inventory.Brand,
        'Category': inventory.Category,
        'UnitOfMeasure': inventory.UnitOfMeasure,
        'IVA_Percentage': inventory.IVA_Percentage,
        'StockQuantity': inventory.StockQuantity,
        'UnitValue': inventory.UnitValue,
        'DueDate': inventory.DueDate.strftime('%d-%m-%Y') if inventory.DueDate else None,
        'EntryDate': inventory.EntryDate.strftime('%d-%m-%Y') if inventory.EntryDate else None,
        'Category_id': inventory.Category_id
    }), 200