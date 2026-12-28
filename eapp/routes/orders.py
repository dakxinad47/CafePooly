from flask import redirect, render_template, request, session, url_for
from flask_login import current_user

from eapp import app, dao
from eapp.decorators import handle_api_errors
from eapp.models import Customer


@app.route('/api/pay', methods=['POST'])
@handle_api_errors
def pay():
    cart = session.get('cart')
    invoice = dao.add_online_invoice(cart)
    del session['cart']
    return {'status': 200, 'invoice_id': invoice.id}


@app.route('/my-orders')
def my_orders():
    if not current_user.is_authenticated:
        return redirect(url_for('login_view', next=request.path))
    if not isinstance(current_user._get_current_object(), Customer):
        return 'Chỉ tài khoản khách hàng mới có trang đơn hàng online!', 403

    return render_template(
        'my_orders.html',
        orders=dao.load_online_invoices(customer_id=current_user.id),
    )


@app.route('/api/orders/<int:invoice_id>/pay', methods=['POST'])
@handle_api_errors
def pay_online_order(invoice_id):
    if not current_user.is_authenticated:
        return {'status': 401, 'err_msg': 'Vui lòng đăng nhập!'}, 401

    invoice = dao.pay_online_invoice(invoice_id)
    return {'status': 200, 'invoice_id': invoice.id, 'paid': invoice.paid}