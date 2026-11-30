from flask import Blueprint, jsonify, request, g

from src.models.Users import Users, RoleE
from src.utils.auth import token_required, role_required

users_bp = Blueprint('users_v1', __name__, url_prefix='/api/v1')

ASSIGNABLE_ROLES = [
    RoleE.ADMIN.value,
    RoleE.SELLER.value,
    RoleE.SELLER_1.value,
    RoleE.INVENTORY.value,
    RoleE.INVENTORY_1.value,
    RoleE.PENDING.value
]

@users_bp.route('/users/<int:user_id>/role', methods=['PUT'])
@token_required
@role_required(RoleE.ADMIN)
def assign_role(user_id):
    user = Users.get_by_id(user_id)

    if not user:
        return jsonify({'success': False, 'message': 'User not found'}), 404

    if user.id == g.current_user.id:
        return jsonify({'success': False, 'message': 'You cannot change your own role'}), 400

    data = request.get_json(silent=True) or {}
    role = data.get('role')    

    errors = {}
    if not role:
        errors['role'] = 'role is required'
    else:
        role = str(role).strip().upper()
        if role not in ASSIGNABLE_ROLES:
            errors['role'] = f'role must be one of: {", ".join(ASSIGNABLE_ROLES)}'
    if errors:
        return jsonify({'success': False,
                        'message': 'Errors in data validation',
                        'validation-errors': errors}), 400

    user.Role = role
    user.update()
    return jsonify({
        'id': user.id,
        'IdentificationNumber': user.IdentificationNumber,
        'Name': user.Name,
        'Role': user.Role,
        'UserStatus': user.UserStatus
    }), 200