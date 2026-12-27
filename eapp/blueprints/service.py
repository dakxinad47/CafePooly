from flask import Blueprint, render_template, request

from eapp import dao
from eapp.decorators import role_required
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
def create_invoice():
    data = request.get_json(silent=True) or {}
    try:
        invoice = dao.add_offline_invoice(data.get('items'))
    except ValueError as ex:
        return {'status': 400, 'err_msg': str(ex)}, 400
    except Exception as ex:
        print(ex)
        return {'status': 500, 'err_msg': 'LỖI HỆ THỐNG! VUI LÒNG THỬ LẠI SAU!'}, 500

    return {'status': 200, 'invoice_id': invoice.id, 'total': invoice.total}


@service_bp.route('/api/online/<int:invoice_id>/ship', methods=['POST'])
@role_required(Role.SERVICE_STAFF)
def ship_order(invoice_id):
    try:
        invoice = dao.mark_online_invoice_shipped(invoice_id)
    except LookupError as ex:
        return {'status': 404, 'err_msg': str(ex)}, 404
    except ValueError as ex:
        return {'status': 400, 'err_msg': str(ex)}, 400
    except Exception as ex:
        print(ex)
        return {'status': 500, 'err_msg': 'LỖI HỆ THỐNG! VUI LÒNG THỬ LẠI SAU!'}, 500

    return {'status': 200, 'invoice_id': invoice.id, 'shipped': invoice.shipped}
