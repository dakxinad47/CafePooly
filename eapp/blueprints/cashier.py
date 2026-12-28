from flask import Blueprint, abort, render_template, request

from eapp import dao
from eapp.decorators import handle_api_errors, role_required
from eapp.models import Role

cashier_bp = Blueprint('cashier', __name__, url_prefix='/cashier')


@cashier_bp.route('/')
@role_required(Role.CASHIER)
def pending():
    return render_template(
        'cashier/pending.html',
        pending_invoices=dao.load_pending_offline_invoices(),
        paid_invoices=dao.load_paid_offline_invoices(),
        online_invoices=dao.load_online_invoices(),
    )


@cashier_bp.route('/pay/<int:invoice_id>')
@role_required(Role.CASHIER)
def pay_view(invoice_id):
    invoice = dao.get_offline_invoice_by_id(invoice_id)
    if not invoice:
        abort(404)

    subtotal = sum(ct.total for ct in invoice.invoice_details)
    service_fee = max(0, invoice.total - subtotal)

    return render_template(
        'cashier/pay.html',
        invoice=invoice,
        subtotal=subtotal,
        service_fee=service_fee,
    )


@cashier_bp.route('/api/pay/<int:invoice_id>', methods=['POST'])
@role_required(Role.CASHIER)
@handle_api_errors
def pay_process(invoice_id):
    data = request.get_json(silent=True) or {}
    cash_received = data.get('cash_received')

    invoice, change = dao.pay_offline_invoice(invoice_id, cash_received)
    return {
        'status': 200,
        'invoice_id': invoice.id,
        'total': invoice.total,
        'cash_received': float(cash_received),
        'change': change,
    }


@cashier_bp.route('/api/online/<int:invoice_id>/ship', methods=['POST'])
@role_required(Role.CASHIER)
@handle_api_errors
def ship_order(invoice_id):
    invoice = dao.mark_online_invoice_shipped(invoice_id)
    return {'status': 200, 'invoice_id': invoice.id, 'shipped': invoice.shipped}