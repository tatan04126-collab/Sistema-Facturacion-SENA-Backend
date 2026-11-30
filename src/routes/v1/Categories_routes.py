from flask import Blueprint, jsonify, request
from src.models.Categories import Categories
from src.models.Users import Users, UserStatusE, RoleE
from src.utils.auth import token_required, role_required


Categories_bp = Blueprint('Categories_v1', __name__, url_prefix='/api/v1')

@Categories_bp.route('/categories', methods=['GET'])
@token_required
@role_required(RoleE.ADMIN)
def get_categories():
    page = request.args.get('page', default=1, type=int)
    per_page = request.args.get('per_page', default=10, type=int)
    categories, total_categories = Categories.get_paginated(page=page, per_page=per_page)
    total_pages = (total_categories + per_page - 1) // per_page
    return jsonify({
        'data':
                [{
                'id': category.id,
                'name': category.name
            } for category in categories],
            'meta': {
                'page': page,
                'per_page': per_page,
                'total_pages': total_pages,                
                'total_categories': total_categories,
                'has_next': page < total_pages,
                'has_prev': page > 1
            }
        }
    ),200

@Categories_bp.route('/categories/<int:category_id>', methods=['GET'])
@token_required
@role_required(RoleE.ADMIN)
def get_category_by_id(category_id):
    category = Categories.get_by_id(category_id)
    if category:
        return jsonify({
            'id': category.id,
            'name': category.name
        })
    else:
        return jsonify({'message': 'Category not found'}), 404

@Categories_bp.route('/categories', methods=['POST'])
@token_required
@role_required(RoleE.ADMIN)
def post_category():
    data = request.get_json()
    name = data.get('name')

    errors = {}

    if not name:
        errors['name'] = 'Name is required'
    else:
        existing_category = Categories.get_by_name(name)
        if existing_category:
            errors['name'] = 'Category with this name already exists'

    if errors:
        return jsonify({'Success': False,
                            'message': 'Errors in data validation.',
                            'Validation-error': errors}), 400

    new_category = Categories(name=name)
    Categories.save(new_category)

    return jsonify({
        'Success': True,
        'id': new_category.id,
        'name': new_category.name
    }), 201

@Categories_bp.route('/categories/<int:category_id>', methods=['PUT'])
@token_required
@role_required(RoleE.ADMIN)
def update_category(category_id):
    category = Categories.get_by_id(category_id)
    if not category:
        return jsonify({'message': 'Category not found'}), 404

    data = request.get_json()
    name = data.get('name')

    errors = {}

    if not name:
        errors['name'] = 'Name is required'
    else:
        existing_category = Categories.get_by_name(name)
        if existing_category and existing_category.id != category_id:
            errors['name'] = 'Category with this name already exists'

    if errors:
        return jsonify({'Validation-error': errors}), 400

    category.name = name

    Categories.update(category)

    return jsonify({
        'Success': True,
        'id': category.id,
        'name': category.name
    }), 200