from flask import Blueprint, jsonify, request

from src.models.Invoice import Invoice
from src.models.Invoice_Detail import InvoiceDetail
from src.utils.auth import token_required, role_required
from src.models.Users import RoleE
from src.models import session
from src.models.Inventories import Inventories
from decimal import Decimal

invoice_detail_bp = Blueprint('invoice_detail_bp', __name__, url_prefix='/api/v1')

@invoice_detail_bp.route('/InvoiceDetail', methods=['GET'])
@token_required
@role_required(RoleE.ADMIN, RoleE.SELLER_1, RoleE.SELLER)
def get_invoice_details():
    page = request.args.get('page', default=1, type=int)
    per_page = request.args.get('per_page', default=10, type=int)
    invoice_details, total_invoice_details = InvoiceDetail.get_paginated(page, per_page)
    total_pages = (total_invoice_details + per_page - 1) // per_page
    return jsonify({
        'data':
                [{
                    'id': detail.id,
                    'InvoiceID': detail.InvoiceID,
                    'ProductID': detail.ProductID,
                    'ProductName': detail.ProductName,
                    'UnitValue': float(detail.UnitValue),
                    'ProductQuantity': detail.ProductQuantity,
                    'IVAPercentage': float(detail.IVAPercentage),
                    'TotalAmount': float(detail.TotalAmount)
                } for detail in invoice_details],
                'meta': {
                    'page': page,
                    'per_page': per_page,
                    'total_pages': total_pages,
                    'total_invoice_details': total_invoice_details,
                    'has_next': page < total_pages,
                    'has_prev': page > 1
                }
        }
    ), 200

@invoice_detail_bp.route('/Invoices/<int:invoice_id>/details', methods=['GET'])
@token_required
@role_required(RoleE.ADMIN, RoleE.SELLER_1, RoleE.SELLER)
def get_details_by_invoice(invoice_id):

    invoice = Invoice.get_by_id(invoice_id)

    if not invoice:
        return jsonify({
            'success': False,
            'message': 'Invoice not found'
        }), 404

    invoice_details = InvoiceDetail.get_by_invoice_id(invoice_id)

    return jsonify({
        'InvoiceID': invoice.id,
        'TotalAmount': float(invoice.TotalAmount),
        'data': [{
            'id': detail.id,
            'InvoiceID': detail.InvoiceID,
            'ProductID': detail.ProductID,
            'ProductName': detail.ProductName,
            'UnitValue': float(detail.UnitValue),
            'ProductQuantity': detail.ProductQuantity,
            'IVAPercentage': float(detail.IVAPercentage),
            'TotalAmount': float(detail.TotalAmount)
        } for detail in invoice_details]
    }), 200

@invoice_detail_bp.route('/InvoiceDetail/<int:id>', methods=['GET'])
@token_required
@role_required(RoleE.ADMIN, RoleE.SELLER_1, RoleE.SELLER)
def get_invoice_detail(id):
    invoice_detail = InvoiceDetail.get_by_id(id)

    if invoice_detail:
        return jsonify({
            'id': invoice_detail.id,
            'InvoiceID': invoice_detail.InvoiceID,
            'ProductID': invoice_detail.ProductID,
            'ProductName': invoice_detail.ProductName,
            'UnitValue': float(invoice_detail.UnitValue),
            'ProductQuantity': invoice_detail.ProductQuantity,
            'IVAPercentage': float(invoice_detail.IVAPercentage),
            'TotalAmount': float(invoice_detail.TotalAmount)
        }), 200

    return jsonify({
        'message': 'Invoice detail not found'
    }), 404

@invoice_detail_bp.route('/Invoices/<int:invoice_id>/details', methods=['POST'])
@token_required
@role_required(RoleE.ADMIN, RoleE.SELLER_1, RoleE.SELLER)
def add_invoice_detail(invoice_id):

    invoice = Invoice.get_by_id(invoice_id)

    if not invoice:
        return jsonify({
            'success': False,
            'message': 'Invoice not found'
        }), 404

    if invoice.active == 0:
        return jsonify({
            'success': False,
            'message': 'Invoice is cancelled and cannot be modified'
        }), 409

    if invoice.completed:
        return jsonify({
            'success': False,
            'message': 'Invoice is completed and cannot be modified'
        }), 409

    data = request.get_json(silent=True) or {}

    ProductID = data.get('ProductID')
    ProductQuantity = data.get('ProductQuantity')

    errors = {}

    if ProductID is None:
        errors['ProductID'] = 'ProductID is required.'

    if ProductQuantity is None:
        errors['ProductQuantity'] = 'ProductQuantity is required.'
    else:
        try:
            ProductQuantity = int(ProductQuantity)

            if ProductQuantity <= 0:
                errors['ProductQuantity'] = (
                    'ProductQuantity must be greater than zero.'
                )

        except (ValueError, TypeError):
            errors['ProductQuantity'] = (
                'ProductQuantity must be an integer.'
            )

    product = None

    if ProductID is not None:
        product = Inventories.get_by_id(ProductID)

        if not product:
            errors['ProductID'] = 'Product not found.'

    if product and ProductQuantity is not None:
        if 'ProductQuantity' not in errors:
            if product.StockQuantity is None:
                errors['ProductQuantity'] = 'Product stock is unavailable.'
            elif ProductQuantity > product.StockQuantity:
                errors['ProductQuantity'] = (
                    f'Insufficient stock, available: {product.StockQuantity}.'
                )

    if errors:
        return jsonify({
            'success': False,
            'message': 'Errors in data validation',
            'validation-errors': errors
        }), 400

    try:
        existing_detail = InvoiceDetail.get_by_invoice_and_product(
            invoice_id,
            ProductID
        )

        UnitValue = Decimal(str(product.UnitValue))
        IVAPercentage = Decimal(str(product.IVA_Percentage or 0))

        ProductSubtotal = UnitValue * ProductQuantity
        ProductIVA = (ProductSubtotal * IVAPercentage / Decimal('100'))
        ProductTotal = ProductSubtotal + ProductIVA

        if existing_detail:
            existing_detail.ProductQuantity += ProductQuantity
            existing_detail.TotalAmount += ProductTotal

            detail = existing_detail
            status_code = 200

        else:
            detail = InvoiceDetail(
                InvoiceID=invoice.id,
                ProductID=product.id,
                ProductName=product.name,
                UnitValue=UnitValue,
                ProductQuantity=ProductQuantity,
                IVAPercentage=IVAPercentage,
                TotalAmount=ProductTotal
            )

            session.add(detail)
            status_code = 201

        product.StockQuantity -= ProductQuantity

        invoice.TotalItems += ProductQuantity
        invoice.IVA = Decimal(str(invoice.IVA or 0)) + ProductIVA
        invoice.TotalAmount = (
            Decimal(str(invoice.TotalAmount or 0)) + ProductTotal
        )

        session.commit()

        return jsonify({
            'id': detail.id,
            'InvoiceID': detail.InvoiceID,
            'ProductID': detail.ProductID,
            'ProductName': detail.ProductName,
            'UnitValue': float(detail.UnitValue),
            'ProductQuantity': detail.ProductQuantity,
            'IVAPercentage': float(detail.IVAPercentage),
            'TotalAmount': float(detail.TotalAmount)
        }), status_code

    except Exception as error:
        session.rollback()

        return jsonify({
            'success': False,
            'message': 'An error occurred while adding the product.',
            'error': str(error)
        }), 500

