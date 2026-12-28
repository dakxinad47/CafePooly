from flask import Blueprint, render_template, request

from eapp import dao
from eapp.decorators import handle_api_errors, role_required
from eapp.models import Role

service_bp = Blueprint('service', __name__, url_prefix='/service')


@service_bp.route('/')
@role_required(Role.SERVICE_STAFF)
def new_invoice():
    kw = request.args.get('kw')

    return render_template(
        'service/new_invoice.html',
        dishes=dao.load_available_dishes(kw=kw),
        kw=kw,
        service_fee=dao.get_service_fee(),
        max_quantity=dao.get_max_quantity(),
    )


@service_bp.route('/invoices')
@role_required(Role.SERVICE_STAFF)
def my_invoices():
    return render_template(
        'service/invoices.html',
        invoices=dao.load_my_offline_invoices(),
        online_invoices=dao.load_online_invoices(),
    )


@service_bp.route('/api/invoices', methods=['POST'])
@role_required(Role.SERVICE_STAFF)
@handle_api_errors
def create_invoice():
    data = request.get_json(silent=True) or {}
    invoice = dao.add_offline_invoice(data.get('items'))
    return {'status': 200, 'invoice_id': invoice.id, 'total': invoice.total}


@service_bp.route('/api/online/<int:invoice_id>/ship', methods=['POST'])
@role_required(Role.SERVICE_STAFF)
@handle_api_errors
def ship_order(invoice_id):
    invoice = dao.mark_online_invoice_shipped(invoice_id)
    return {'status': 200, 'invoice_id': invoice.id, 'shipped': invoice.shipped}