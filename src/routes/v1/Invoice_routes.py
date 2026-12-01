# Importa las herramientas de Flask para crear rutas, recibir peticiones, devolver JSON y acceder al usuario autenticado.
from flask import Blueprint, jsonify, request, g
# Se utiliza para registrar la fecha y hora y generar el número de factura.
from datetime import datetime 
# Se utiliza para realizar cálculos monetarios con precisión decimal.
from decimal import Decimal 

# Sesión de SQLAlchemy para consultar y guardar información en la base de datos.
from src.models import session
# Modelo del encabezado de la factura.
from src.models.Invoice import Invoice
# Modelo de los productos que componen cada factura.
from src.models.Invoice_Detail import InvoiceDetail
# Modelo para consultar la información de los clientes.
from src.models.Clients import Clients
# Modelo para consultar productos y actualizar las existencias.
from src.models.Inventories import Inventories
# Decoradores que verifican el token y los permisos del usuario.
from src.utils.auth import token_required, role_required
# Se importan los roles para limitar el acceso a las rutas.
from src.models.Users import Users, UserStatusE, RoleE


# Agrupa las rutas de facturas. Todas comienzan con /api/v1/invoices.
Invoice_bp = Blueprint('invoice_bp', __name__, url_prefix='/api/v1')

# GET: permite consultar las facturas registradas, utilizando paginación.
@Invoice_bp.route('/Invoices', methods=['GET'])
@token_required
@role_required(RoleE.ADMIN, RoleE.SELLER, RoleE.SELLER_1)
    # Lee la página y la cantidad de facturas que se desean mostrar.
def get_invoices():
    page = request.args.get('page', default=1, type=int)
    per_page = request.args.get('per_page', default=10, type=int)
    invoices, total_invoices = Invoice.get_paginated(page= page, per_page=per_page)
    total_pages = (total_invoices + per_page - 1) // per_page
    return jsonify({
        'data':
                [{
                    'id': invoice.id,
                    'InvoiceNumber': invoice.InvoiceNumber,
                    'InvoiceDate': invoice.InvoiceDate.strftime('%Y-%m-%d %H:%M:%S'),
                    'TaxID': invoice.TaxID,
                    'CompanyNumber': invoice.CompanyNumber,
                    'UserName': invoice.UserName,
                    'CustomerName': invoice.CustomerName,
                    'TotalItems': invoice.TotalItems,
                    'IVA': str(invoice.IVA),
                    'TotalAmount': str(invoice.TotalAmount),
                    'Clients_Id': invoice.Clients_Id,
                    'Users_Id': invoice.Users_Id
            } for invoice in invoices],
            'meta': {
                'page': page,
                'per_page': per_page,
                'total_pages': total_pages,
                'total_invoices': total_invoices,
                'has_next': page < total_pages,
                'has_prev': page > 1
            }
        }
    ),200

# GET por ID: permite consultar una factura específica.
@Invoice_bp.route('/Invoices/<int:invoice_id>', methods=['GET'])
@token_required
@role_required(RoleE.ADMIN, RoleE.SELLER, RoleE.SELLER_1)
    # Recibe el ID de la factura desde la dirección URL.
def get_invoice(invoice_id):
    invoice = Invoice.get_by_id(invoice_id)
    if invoice:
        return jsonify({
            'id': invoice.id,
            'InvoiceNumber': invoice.InvoiceNumber,
            'InvoiceDate': invoice.InvoiceDate.strftime('%Y-%m-%d %H:%M:%S'),
            'TaxID': invoice.TaxID,
            'CompanyNumber': invoice.CompanyNumber,
            'UserName': invoice.UserName,
            'CustomerName': invoice.CustomerName,
            'TotalItems': invoice.TotalItems,
            'IVA': str(invoice.IVA),
            'TotalAmount': str(invoice.TotalAmount),
            'Clients_Id': invoice.Clients_Id,
            'Users_Id': invoice.Users_Id
        }), 200
    else:
        return jsonify({'success': False, 'message': 'Invoice not found!'}), 404

# POST: crea una factura nueva, sus detalles y actualiza el inventario.
@Invoice_bp.route('/Invoices', methods=['POST'])
@token_required
@role_required(RoleE.ADMIN, RoleE.SELLER, RoleE.SELLER_1)
    # Inicio del proceso de creación de una factura.
def create_invoice():
    data = request.get_json(silent=True) or {}

    Clients_Id = data.get('Clients_Id')
    Products = data.get('Products')

    if not Clients_Id:
        return jsonify({
        'success': False,
        'message': 'Clients_Id is required.'
    }), 400

    if not isinstance(Products, list) or not Products:
        return jsonify({
        'success': False,
        'message': 'Products list is required.'
    }), 400

    client = Clients.get_by_id(Clients_Id)
    if not client:
        return jsonify({'success': False, 
                        'message': 'Client not found!'}), 404

    try:
        Users_Id = g.current_user.id
        UserName = g.current_user.Name

        ClientName = client.Name

        details = []
        Total_items = 0
        Subtotal = Decimal('0.00')
        Total_IVA = Decimal('0.00')

        for product_data in Products:

            if not isinstance(product_data, dict):
                return jsonify({
                                'success': False,
                                'message': 'Each product must be an object.'
                                 }), 400

            ProductID = product_data.get('ProductID')
            ProductQuantity = product_data.get('ProductQuantity')

            if not ProductID:
                return jsonify({'success': False, 'message': 'ProductID is required.'}), 400

            if ProductQuantity is None:
                return jsonify({'success': False, 'message': 'ProductQuantity is required.'}), 400

            try: 
                ProductQuantity = int(ProductQuantity)
            except (ValueError, TypeError):
                return jsonify({'success': False,
                                 'message': 'ProductQuantity must be an integer.'}), 400

            if ProductQuantity <= 0:
                return jsonify({'success': False,
                                 'message': 'ProductQuantity must be greater than zero.'}), 400

            product = Inventories.get_by_id(ProductID)

            if not product:
                return jsonify({'success': False,
                                 'message': f'Product {ProductID} not found.'}), 404            
            
            if any(detail['ProductID'] == product.id for detail in details):
                return jsonify({
                                'success': False,
                                'message': f'Product {ProductID} is duplicated.'
                                 }), 400

            if product.StockQuantity < ProductQuantity:
                return jsonify({'success': False,
                                 'message': f'Insufficient stock for {product.name}.'}), 400

            UnitValue = Decimal(str(product.UnitValue))
            IVAPercentage = Decimal(str(product.IVA_Percentage))

            ProductSubtotal = UnitValue * ProductQuantity
            ProductIVA = ProductSubtotal * IVAPercentage / Decimal('100.00')
            ProductTotal = ProductSubtotal + ProductIVA

            Subtotal += ProductSubtotal
            Total_IVA += ProductIVA
            Total_items += ProductQuantity

            details.append({
                'ProductID': product.id,
                'ProductName': product.name,
                'UnitValue': UnitValue,
                'ProductQuantity': ProductQuantity,
                'IVAPercentage': IVAPercentage,
                'TotalAmount': ProductTotal
                })

        TaxID = '900123456-1'
        CompanyNumber = '123456789' 

        InvoiceNumber = f'FAC-{datetime.now().strftime("%Y%m%d%H%M%S%f")}'

        new_invoice = Invoice(
            InvoiceNumber=InvoiceNumber,
            InvoiceDate=datetime.now(),
            TaxID=TaxID,
            CompanyNumber=CompanyNumber,
            UserName=UserName,
            CustomerName=ClientName,
            TotalItems=Total_items,
            IVA=Total_IVA,
            TotalAmount=Subtotal + Total_IVA,
            Clients_Id=Clients_Id,
            Users_Id=Users_Id
        )    

        session.add(new_invoice)
        session.flush()

        for detail in details:
            new_detail = InvoiceDetail(
                InvoiceID=new_invoice.id,
                ProductID=detail['ProductID'],
                ProductName=detail['ProductName'],
                UnitValue=detail['UnitValue'],
                ProductQuantity=detail['ProductQuantity'],
                IVAPercentage=detail['IVAPercentage'],
                TotalAmount=detail['TotalAmount']
            )
            session.add(new_detail)

        # Descuenta del inventario las unidades vendidas.
        for product_data in Products:
            # Consulta nuevamente el producto para actualizar sus existencias.
            product = Inventories.get_by_id(product_data['ProductID'])
            product.StockQuantity -= int(product_data['ProductQuantity'])

        session.commit()

        return jsonify({'success': True,
                         'message': 'Invoice created successfully.',
                         'InvoiceNumber': new_invoice.InvoiceNumber,
                         'InvoiceID': new_invoice.id,
                         'TotalItems': new_invoice.TotalItems,
                         'IVA': str(new_invoice.IVA),
                         'TotalAmount': str(new_invoice.TotalAmount)
        }), 201

    except Exception as errors:
        session.rollback()
        return jsonify({'success': False,
                         'message': 'An error occurred while creating the invoice.', 'error': str(errors)}), 500

# PUT: actualiza una factura existente, reemplazando sus productos y recalculando los totales.
@Invoice_bp.route('/Invoices/<int:invoice_id>', methods=['PUT'])
@token_required
@role_required(RoleE.ADMIN, RoleE.SELLER, RoleE.SELLER_1)
    # Recibe el ID de la factura que se desea modificar.
def update_invoice(invoice_id):
    invoice = Invoice.get_by_id(invoice_id)
    if not invoice:
        return jsonify({'success': False,
                         'message': 'Invoice not found!'}), 404

    data = request.get_json(silent=True) or {}

    Clients_Id = data.get('Clients_Id')
    Products = data.get('Products')

    if not Clients_Id:
        return jsonify({
            'success': False,
            'message': 'Clients_Id is required.'
        }), 400

    if not isinstance(Products, list) or not Products:
        return jsonify({
            'success': False,
            'message': 'Products list is required.'
        }), 400

    client = Clients.get_by_id(Clients_Id)

    if not client:
        return jsonify({
            'success': False,
            'message': 'Client not found!'
        }), 404

    try:

        # Obtener los detalles actuales de la factura
        old_details = session.query(InvoiceDetail).filter_by(
            InvoiceID=invoice.id
        ).all()

        # PASO 1: identificar las cantidades de la factura anterior que se deben devolver al inventario.
        # Calcular las cantidades que se pueden recuperar
        old_quantities = {}

        for detail in old_details:
            old_quantities[detail.ProductID] = (
                old_quantities.get(detail.ProductID, 0)
                + detail.ProductQuantity
            )

        details = []
        products_to_update = {}

        Total_items = 0
        Subtotal = Decimal('0.00')
        Total_IVA = Decimal('0.00')

        # Validar los nuevos productos y calcular importes
        for product_data in Products:

            if not isinstance(product_data, dict):
                return jsonify({
                    'success': False,
                    'message': 'Each product must be an object.'
                }), 400

            ProductID = product_data.get('ProductID')
            ProductQuantity = product_data.get('ProductQuantity')

            if not ProductID:
                return jsonify({
                    'success': False,
                    'message': 'ProductID is required.'
                }), 400

            if ProductQuantity is None:
                return jsonify({
                    'success': False,
                    'message': 'ProductQuantity is required.'
                }), 400

            try:
                ProductQuantity = int(ProductQuantity)
            except (ValueError, TypeError):
                return jsonify({
                    'success': False,
                    'message': 'ProductQuantity must be an integer.'
                }), 400

            if ProductQuantity <= 0:
                return jsonify({
                    'success': False,
                    'message': 'ProductQuantity must be greater than zero.'
                }), 400

            if ProductID in products_to_update:
                return jsonify({
                    'success': False,
                    'message': f'Product {ProductID} is duplicated.'
                }), 400

            product = Inventories.get_by_id(ProductID)

            if not product:
                return jsonify({
                    'success': False,
                    'message': f'Product {ProductID} not found.'
                }), 404

            # Existencias actuales + cantidades de esta factura
            available_stock = (
                product.StockQuantity
                + old_quantities.get(product.id, 0)
            )

            if available_stock < ProductQuantity:
                return jsonify({
                    'success': False,
                    'message': f'Insufficient stock for {product.name}.'
                }), 400

            UnitValue = Decimal(str(product.UnitValue))
            IVAPercentage = Decimal(str(product.IVA_Percentage))

            ProductSubtotal = UnitValue * ProductQuantity
            ProductIVA = (
                ProductSubtotal * IVAPercentage / Decimal('100.00')
            )
            ProductTotal = ProductSubtotal + ProductIVA

            Subtotal += ProductSubtotal
            Total_IVA += ProductIVA
            Total_items += ProductQuantity

            products_to_update[product.id] = {
                'product': product,
                'quantity': ProductQuantity
            }

            details.append({
                'ProductID': product.id,
                'ProductName': product.name,
                'UnitValue': UnitValue,
                'ProductQuantity': ProductQuantity,
                'IVAPercentage': IVAPercentage,
                'TotalAmount': ProductTotal
            })

        # Actualizar encabezado de la factura
        invoice.Clients_Id = Clients_Id
        invoice.CustomerName = client.Name
        invoice.TotalItems = Total_items
        invoice.IVA = Total_IVA
        invoice.TotalAmount = Subtotal + Total_IVA

        # PASO 3: devolver al inventario las cantidades anteriores y eliminar los detalles viejos.
        for detail in old_details:
            product = Inventories.get_by_id(detail.ProductID)

            if product:
                product.StockQuantity += detail.ProductQuantity

            session.delete(detail)

        # Guardar los nuevos detalles
        for detail in details:

            new_detail = InvoiceDetail(
                InvoiceID=invoice.id,
                ProductID=detail['ProductID'],
                ProductName=detail['ProductName'],
                UnitValue=detail['UnitValue'],
                ProductQuantity=detail['ProductQuantity'],
                IVAPercentage=detail['IVAPercentage'],
                TotalAmount=detail['TotalAmount']
            )

            session.add(new_detail)

        # Descontar las nuevas cantidades
        for item in products_to_update.values():
            product = item['product']
            product.StockQuantity -= item['quantity']

        session.commit()

        return jsonify({
            'success': True,
            'message': 'Invoice updated successfully.',
            'InvoiceID': invoice.id,
            'InvoiceNumber': invoice.InvoiceNumber,
            'TotalItems': invoice.TotalItems,
            'IVA': str(invoice.IVA),
            'TotalAmount': str(invoice.TotalAmount)
        }), 200

    except Exception as error:

        session.rollback()

        return jsonify({
            'success': False,
            'message': 'An error occurred while updating the invoice.',
            'error': str(error)
        }), 500
