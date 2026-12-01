from flask import Blueprint, jsonify, request
from src.models.Clients import Clients, IdentificationTypeE, ClientStatusE
from src.models.Users import  RoleE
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
    elif IdentificationType not in [item.value for item in IdentificationTypeE]:
        errors['IdentificationType'] = 'Invalid IdentificationType. Must be one of: CC, CE, NIT'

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
    elif '@' not in Email:
        errors['Email'] = 'Invalid email format'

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

    new_clients = Clients(IdentificationType=IdentificationType, IdentificationNumber=IdentificationNumber, Name=Name, Address=Address, Phone=Phone, Email=Email, Birthdate=Birthdate, Age=Age, RegistrationDate=RegistrationDate, ClientStatus=ClientStatusE.ACTIVE.value)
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
        'RegistrationDate': new_clients.RegistrationDate,
        'ClientStatus': new_clients.ClientStatus
    }), 201

@Clients_bp.route('/Clients/<int:client_id>', methods=['PUT'])
@token_required
@role_required(RoleE.ADMIN, RoleE.SELLER, RoleE.SELLER_1)
def update_client(client_id):
    client = Clients.get_by_id(client_id)
    if not client:
        return jsonify({'message': 'Client not found'}), 404

    data = request.get_json()

    errors = {}
    values = {}

    allowed_fields = [
        'IdentificationType',
        'IdentificationNumber',
        'Name',
        'Address',
        'Phone',
        'Email',
        'Birthdate',
        'Age',
        'RegistrationDate',
        'ClientStatus'
    ]

    for field in data:
        if field not in allowed_fields:
            errors[field] = 'Field is not allowed'

    if 'IdentificationType' in data:
        value = data['IdentificationType']

        if not value:
            errors['IdentificationType'] = 'IdentificationType is required'
        elif value not in [item.value for item in IdentificationTypeE]:
            errors['IdentificationType'] = 'IdentificationType must be CC, CE or NIT'
        else:
            values['IdentificationType'] = value

    if 'IdentificationNumber' in data:
        value = data['IdentificationNumber']

        if not value or not str(value).strip():
            errors['IdentificationNumber'] = 'IdentificationNumber is required'
        else:
            existing_client = Clients.get_by_identification_number(value)

            if existing_client and existing_client.id != client_id:
                errors['IdentificationNumber'] = 'IdentificationNumber already exists'
            else:
                values['IdentificationNumber'] = value

    for field in ['Name', 'Address', 'Phone', 'Email']:

        if field in data:
            value = data[field]

            if not value or not str(value).strip():
                errors[field] = f'{field} is required'
            elif field == 'Email' and '@' not in value:
                errors['Email'] = 'Email must contain @'
            else:
                values[field] = value

    if 'Birthdate' in data:
        value = data['Birthdate']

        if value is None or value == '':
            values['Birthdate'] = None
        else:
            try:
                values['Birthdate'] = datetime.strptime(
                    value,
                    '%d-%m-%Y'
                ).date()
            except (ValueError, TypeError):
                errors['Birthdate'] = 'Birthdate must be in DD-MM-YYYY format'

    if 'Age' in data:
        value = data['Age']

        if value is None or value == '':
            values['Age'] = None
        else:
            try:
                values['Age'] = int(value)
            except (ValueError, TypeError):
                errors['Age'] = 'Age must be a valid integer'

    if 'RegistrationDate' in data:
        value = data['RegistrationDate']

        if not value:
            errors['RegistrationDate'] = 'RegistrationDate is required'
        else:
            try:
                values['RegistrationDate'] = datetime.strptime(
                    value,
                    '%d-%m-%Y'
                ).date()
            except (ValueError, TypeError):
                errors['RegistrationDate'] = 'RegistrationDate must be in DD-MM-YYYY format'

    if 'ClientStatus' in data:
        value = data['ClientStatus']

        if value not in [item.value for item in ClientStatusE]:
            errors['ClientStatus'] = 'ClientStatus must be ACTIVE, INACTIVE or SUSPENDED'
        else:
            values['ClientStatus'] = value

    if errors:
        return jsonify({
            'Success': False,
            'message': 'Errors in data validation',
            'Validation-error': errors
        }), 400

    for field, value in values.items():
        setattr(client, field, value)

    client.update()

    return jsonify({
        'Success': True,
        'id': client.id,
        'IdentificationType': client.IdentificationType,
        'IdentificationNumber': client.IdentificationNumber,
        'Name': client.Name,
        'Address': client.Address,
        'Phone': client.Phone,
        'Email': client.Email,
        'Birthdate': client.Birthdate.strftime('%d-%m-%Y') if client.Birthdate else None,
        'Age': client.Age,
        'RegistrationDate': client.RegistrationDate.strftime('%d-%m-%Y') if client.RegistrationDate else None,
        'ClientStatus': client.ClientStatus
    }), 200    