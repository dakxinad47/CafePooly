from flask import render_template, session
from flask_login import current_user

from eapp import app, dao
from eapp.decorators import customer_required, handle_api_errors


@app.route('/api/pay', methods=['POST'])
@customer_required
@handle_api_errors
def pay():
    cart = session.get('cart')
    invoice = dao.add_online_invoice(cart)
    del session['cart']
    return {'status': 200, 'invoice_id': invoice.id}


@app.route('/my-orders')
@customer_required
def my_orders():
    return render_template(
        'my_orders.html',
        orders=dao.load_online_invoices(customer_id=current_user.id),
    )


@app.route('/api/orders/<int:invoice_id>/pay', methods=['POST'])
@customer_required
@handle_api_errors
def pay_online_order(invoice_id):
    invoice = dao.pay_online_invoice(invoice_id)
    return {'status': 200, 'invoice_id': invoice.id, 'paid': invoice.paid}