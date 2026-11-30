from flask import Blueprint, jsonify, request
from src.models.Clients import Clients
from src.models.Users import Users, UserStatusE, RoleE
from datetime import datetime
from src.utils.auth import token_required, role_required

Clients_bp = Blueprint('Clients', __name__, url_prefix = '/api/v1')

@Clients_bp.route('/Clients', methods=['GET'])
@token_required
@role_required(RoleE.ADMIN, RoleE.SELLER, RoleE.SELLER_1)
def get_Clients():
    page = request.args.get('page', default=1, type=int)
    per_page = request.args.get('per_page', default=10, type=int)
    clients, total_clients = Clients.get_paginated(page = page, per_page = per_page)
    total_pages = (total_clients + per_page - 1) // per_page
    return jsonify({
        'data':
                [{
                'id': client.id,
                'IdentificationType': client.IdentificationType,
                'IdentificationNumber': client.IdentificationNumber,
                'Name': client.Name,
                'Address': client.Address,
                'Phone': client.Phone,
                'Email': client.Email,
                'Birthdate': client.Birthdate,
                'Age': client.Age,
                'RegistrationDate': client.RegistrationDate
            } for client in clients],
            'meta': {
                'page': page,
                'per_page': per_page,
                'total_pages': total_pages,                
                'total_clients': total_clients,
                'has_next': page < total_pages,
                'has_prev': page > 1
            }
        }
    ),200

@Clients_bp.route('/Clients/<int:client_id>', methods=['GET'])
@token_required
@role_required(RoleE.ADMIN, RoleE.SELLER, RoleE.SELLER_1)
def get_client_by_id(client_id):
    client = Clients.get_by_id(client_id)
    if client:
        return jsonify({
            'id': client.id,
            'IdentificationType': client.IdentificationType,
            'IdentificationNumber': client.IdentificationNumber,
            'Name': client.Name,
            'Address': client.Address,
            'Phone': client.Phone,
            'Email': client.Email,
            'Birthdate': client.Birthdate,
            'Age': client.Age,
            'RegistrationDate': client.RegistrationDate
        })
    else:
        return jsonify({'message': 'Client not found'}), 404
    
@Clients_bp.route('/Clients', methods=['POST'])
@token_required
@role_required(RoleE.ADMIN, RoleE.SELLER, RoleE.SELLER_1)
def post_client():
    data = request.get_json()
    IdentificationType = data.get('IdentificationType')
    IdentificationNumber = data.get('IdentificationNumber')
    Name = data.get('Name')
    Address = data.get('Address')
    Phone = data.get('Phone')
    Email = data.get('Email')
    Birthdate = data.get('Birthdate')
    Age = data.get('Age')
    RegistrationDate = data.get('RegistrationDate')

    errors = {}

    if not IdentificationType:
        errors['IdentificationType'] = 'IdentificationType is required'

    if not IdentificationNumber:
        errors['IdentificationNumber'] = 'IdentificationNumber is required' 
    else:
        existing_client = Clients.get_by_identification_number(IdentificationNumber)
        if existing_client:
            errors['IdentificationNumber'] = 'IdentificationNumber already exists'

    if not Name:
        errors['Name'] = 'Name is required'

    if not Address:
        errors['Address'] = 'Address is required'

    if not Phone:
        errors['Phone'] = 'Phone is required'

    if not Email:
        errors['Email'] = 'Email is required'

    if not Birthdate:
        errors['Birthdate'] = 'Birthdate is required'
    else: 
        try:
            Birthdate = datetime.strptime(Birthdate, '%d-%m-%Y').date()
        except ValueError:
            errors['Birthdate'] = 'Birthdate must be in DD-MM-YYYY format'

    if not Age:
        errors['Age'] = 'Age is required'

    if not RegistrationDate:
        errors['RegistrationDate'] = 'RegistrationDate is required'
    else:
        try:
            RegistrationDate = datetime.strptime(RegistrationDate, '%d-%m-%Y').date()
        except ValueError:
            errors['RegistrationDate'] = 'RegistrationDate must be in DD-MM-YYYY format'
    
    if errors:
        return jsonify ({'Success': False,
                            'message': 'Errors in data validation',
                            'Validation-error': errors}), 400

    new_clients = Clients(IdentificationType=IdentificationType, IdentificationNumber=IdentificationNumber, Name=Name, Address=Address, Phone=Phone, Email=Email, Birthdate=Birthdate, Age=Age, RegistrationDate=RegistrationDate)
    Clients.save(new_clients)

    return jsonify({
        'Success': True,
        'id': new_clients.id,
        'IdentificationType': new_clients.IdentificationType,
        'IdentificationNumber': new_clients.IdentificationNumber,
        'Name': new_clients.Name,
        'Address': new_clients.Address,
        'Phone': new_clients.Phone,
        'Email': new_clients.Email,
        'Birthdate': new_clients.Birthdate,
        'Age': new_clients.Age,
        'RegistrationDate': new_clients.RegistrationDate
    }), 201

@Clients_bp.route('/Clients/<int:client_id>', methods=['PUT'])
@token_required
@role_required(RoleE.ADMIN, RoleE.SELLER, RoleE.SELLER_1)
def update_client(client_id):
    client = Clients.get_by_id(client_id)
    if not client:
        return jsonify({'message': 'Client not found'}), 404

    data = request.get_json()
    IdentificationType = data.get('IdentificationType')
    IdentificationNumber = data.get('IdentificationNumber')
    Name = data.get('Name')
    Address = data.get('Address')
    Phone = data.get('Phone')
    Email = data.get('Email')
    Birthdate = data.get('Birthdate')
    Age = data.get('Age')
    RegistrationDate = data.get('RegistrationDate')

    errors = {}

    if not IdentificationType:
        errors['IdentificationType'] = 'IdentificationType is required'

    if not IdentificationNumber:
        errors['IdentificationNumber'] = 'IdentificationNumber is required' 
    else:
        existing_client = Clients.get_by_identification_number(IdentificationNumber)
        if existing_client and existing_client.id != client_id:
            errors['IdentificationNumber'] = 'IdentificationNumber already exists'

    if not Name:
        errors['Name'] = 'Name is required'

    if not Address:
        errors['Address'] = 'Address is required'

    if not Phone:
        errors['Phone'] = 'Phone is required'

    if not Email:
        errors['Email'] = 'Email is required'

    if not Birthdate:
        errors['Birthdate'] = 'Birthdate is required'

    if not Age:
        errors['Age'] = 'Age is required'

    if not RegistrationDate:
            errors['RegistrationDate'] = 'RegistrationDate is required'
    else:
        try:
            RegistrationDate = datetime.strptime(RegistrationDate, '%d-%m-%Y').date()
        except ValueError:
            errors['RegistrationDate'] = 'RegistrationDate must be in DD-MM-YYYY format'

    if errors:
        return jsonify({'Validation-error': errors}), 400

    client.IdentificationType = IdentificationType
    client.IdentificationNumber = IdentificationNumber
    client.Name = Name
    client.Address = Address
    client.Phone = Phone
    client.Email = Email
    client.Birthdate = Birthdate
    client.Age = Age
    client.RegistrationDate = RegistrationDate

    Clients.update(client)

    return jsonify({
        'Success': True,
        'id': client.id,
        'IdentificationType': client.IdentificationType,
        'IdentificationNumber': client.IdentificationNumber,
        'Name': client.Name,
        'Address': client.Address,
        'Phone': client.Phone,
        'Email': client.Email,
        'Birthdate': client.Birthdate,
        'Age': client.Age,
        'RegistrationDate': client.RegistrationDate
    }), 200