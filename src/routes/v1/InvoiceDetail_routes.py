from flask import Blueprint, jsonify, request

from src.models.Invoice import Invoice
from src.models.Invoice_Detail import InvoiceDetail
from src.utils.auth import token_required, role_required
from src.models.Users import RoleE

invoice_detail_bp = Blueprint('invoice_detail_bp', __name__, url_prefix='/api/v1')

@invoice_detail_bp.route('/InvoiceDetail', methods=['GET'])
@token_required
@role_required(RoleE.ADMIN, RoleE.SELLER_1)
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

@invoice_detail_bp.route('/InvoiceDetail/<int:id>', methods=['GET'])
@token_required
@role_required(RoleE.ADMIN, RoleE.SELLER_1)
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
        })
    else:
        return jsonify({'message': 'Invoice detail not found'}), 404