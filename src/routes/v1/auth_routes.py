from flask import Blueprint, jsonify, request
from src.models.Users import Users, UserStatusE, RoleE
from src.utils.auth import generate_token

auth_bp = Blueprint('auth', __name__, url_prefix='/api/v1')

@auth_bp.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    IdentificationType=data['IdentificationType']
    IdentificationNumber=data['IdentificationNumber']
    Name=data['Name']
    Address=data.get('Address')
    Phone=data.get('Phone')
    Email=data.get('Email')
    Birthdate=data.get('Birthdate')
    Age=data.get('Age')
    RegistrationDate=data.get('RegistrationDate')
    WithdrawalDate=data.get('WithdrawalDate')
    UserStatus=data.get('UserStatus')
    Role=data.get('Role')
    Password=data['Password']

    if not IdentificationNumber or not Email or not Name or not Password:
        return jsonify({'error': 'IdentificationNumber, Email, Name, and Password are required fields.'}), 400

    if len(Password) < 6:
        return jsonify({'error': 'Password must be at least 6 characters long.'}), 400

    existing_user = Users.get_by_IdentificationNumber(IdentificationNumber)
    if existing_user:
        return jsonify({'error': 'User with this IdentificationNumber already exists.'}), 400

    new_user = Users(
        IdentificationType=IdentificationType,
        IdentificationNumber=IdentificationNumber,
        Name=Name,
        Address=Address,
        Phone=Phone,
        Email=Email,
        Birthdate=Birthdate,
        Age=Age,
        RegistrationDate=RegistrationDate,
        WithdrawalDate=WithdrawalDate,
        UserStatus=UserStatus,
        Role=RoleE.PENDING.value,
        Password=Password
    )
    new_user.save()
    return jsonify({'message': 'User registered successfully.'}), 201

@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    IdentificationNumber = data.get('IdentificationNumber')
    Password = data.get('Password')

    if not IdentificationNumber or not Password:
        return jsonify({'success': False, 'message': 'IdentificationNumber and Password are required.'}), 400

    user = Users.get_by_IdentificationNumber(IdentificationNumber)
    if not user or not user.check_password(Password):
        return jsonify({'success': False, 'message': 'Invalid IdentificationNumber or Password.'}), 401

    return jsonify({
        'access_token': generate_token(user),
        'token_type': 'Bearer',
        'expires_in': 7200,
        'user': {
            'id': user.id,
            'IdentificationNumber': user.IdentificationNumber,
            'Name': user.Name,
            'role': user.Role
        }}), 200