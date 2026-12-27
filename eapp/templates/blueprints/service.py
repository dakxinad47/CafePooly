from flask import Blueprint, render_template, request

from eapp import dao
from eapp.decorators import role_required
from eapp.models import Role

service_bp = Blueprint('service', __name__, url_prefix='/service')


@service_bp.route('/')
@role_required(Role.SERVICE_STAFF)
def new_invoice():
    kw = request.args.get('kw')

    return render_template('service/new_invoice.html',
                           dishes=dao.load_available_dishes(kw=kw), kw=kw,
                           service_fee=dao.get_service_fee(),
                           max_quantity=dao.get_max_quantity())


@service_bp.route('/invoices')
@role_required(Role.SERVICE_STAFF)
def my_invoices():
    return render_template('service/invoices.html', invoices=dao.load_my_offline_invoices())


@service_bp.route('/api/invoices', methods=['POST'])
@role_required(Role.SERVICE_STAFF)
def create_invoice():
    try:
        invoice = dao.add_offline_invoice(request.json.get('items'))
    except ValueError as ex:        # lỗi nghiệp vụ: chưa chọn món, số lượng sai, món hết bán...
        return {'status': 400, 'err_msg': str(ex)}
    except Exception as ex:
        print(ex)
        return {'status': 500, 'err_msg': 'LỖI HỆ THỐNG! VUI LÒNG THỬ LẠI SAU!'}

    return {'status': 200, 'invoice_id': invoice.id, 'total': invoice.total}