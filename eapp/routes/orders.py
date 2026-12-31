import time

from flask import render_template, request, session
from flask_login import current_user

from eapp import app, dao
from eapp.decorators import customer_required, handle_api_errors

ONLINE_PAYMENT_TIMEOUT_SECONDS = 5 * 60


def _get_pending_order():
    """Lấy đơn chờ thanh toán trong session. Quá hạn 5 phút thì tự xóa, không lưu DB."""
    pending = session.get('pending_order')
    if not pending:
        return None, False

    if pending.get('customer_id') != current_user.id:
        del session['pending_order']
        return None, False

    remaining = int(pending.get('expires_at', 0) - time.time())
    if remaining <= 0:
        del session['pending_order']
        return None, True

    return {
        'items': pending.get('items', {}),
        'total': pending.get('total', 0),
        'remaining_seconds': remaining,
    }, False


def _build_pending_items(cart):
    """Kiểm tra món còn bán, giới hạn số lượng và lấy lại giá từ DB trước khi tạo đơn tạm."""
    if not cart:
        raise ValueError('Giỏ hàng đang trống!')

    max_quantity = dao.get_max_quantity()
    pending_items = {}
    total_quantity = 0
    total_amount = 0

    for item in cart.values():
        dish = dao.get_dish_by_id(item.get('id'))
        if not dish or not dish.available:
            raise ValueError('Có món trong giỏ hiện không còn bán!')

        raw_qty = item.get('quantity')
        if isinstance(raw_qty, bool):
            raise ValueError('Số lượng không hợp lệ!')
        try:
            quantity = int(raw_qty)
        except (TypeError, ValueError):
            raise ValueError('Số lượng không hợp lệ!')

        if quantity < 1:
            raise ValueError('Số lượng phải lớn hơn 0!')

        total_quantity += quantity
        if total_quantity > max_quantity:
            raise ValueError(f'Tổng số món mỗi hóa đơn tối đa {max_quantity} phần!')

        line_total = dish.price * quantity
        total_amount += line_total
        pending_items[str(dish.id)] = {
            'id': dish.id,
            'name': dish.name,
            'price': dish.price,
            'quantity': quantity,
            'line_total': line_total,
        }

    return pending_items, total_amount


@app.route('/api/pay', methods=['POST'])
@customer_required
@handle_api_errors
def pay():
    existing_pending, _ = _get_pending_order()
    if existing_pending:
        raise ValueError('Bạn đang có một đơn chờ thanh toán. Vui lòng thanh toán hoặc hủy đơn đó trước!')

    pending_items, total_amount = _build_pending_items(session.get('cart'))
    now = int(time.time())
    session['pending_order'] = {
        'customer_id': current_user.id,
        'items': pending_items,
        'total': total_amount,
        'created_at': now,
        'expires_at': now + ONLINE_PAYMENT_TIMEOUT_SECONDS,
    }
    del session['cart']
    return {'status': 200, 'expires_in': ONLINE_PAYMENT_TIMEOUT_SECONDS}


@app.route('/api/pending-order/pay', methods=['POST'])
@customer_required
@handle_api_errors
def pay_pending_order():
    pending, just_expired = _get_pending_order()
    if just_expired:
        raise ValueError('Đơn hàng đã quá hạn thanh toán 5 phút và đã bị hủy (chưa lưu vào hệ thống)!')
    if not pending:
        raise LookupError('Không có đơn hàng nào đang chờ thanh toán!')

    invoice = dao.add_online_invoice(pending['items'], paid=True)
    del session['pending_order']
    return {'status': 200, 'invoice_id': invoice.id, 'paid': invoice.paid}


@app.route('/api/pending-order/cancel', methods=['POST'])
@customer_required
@handle_api_errors
def cancel_pending_order():
    data = request.get_json(silent=True) or {}
    force = bool(data.get('force'))

    pending, just_expired = _get_pending_order()
    if just_expired or not pending:
        return {'status': 200, 'cancelled': True, 'remaining_seconds': 0}

    if force:
        del session['pending_order']
        return {'status': 200, 'cancelled': True, 'remaining_seconds': 0}

    return {'status': 200, 'cancelled': False, 'remaining_seconds': pending['remaining_seconds']}


@app.route('/my-orders')
@customer_required
def my_orders():
    pending_order, expired_notice = _get_pending_order()
    return render_template(
        'my_orders.html',
        pending_order=pending_order,
        expired_notice=expired_notice,
        orders=dao.load_online_invoices(customer_id=current_user.id),
    )


@app.route('/api/orders/<int:invoice_id>/pay', methods=['POST'])
@customer_required
@handle_api_errors
def pay_online_order(invoice_id):
    invoice = dao.pay_online_invoice(invoice_id)
    return {'status': 200, 'invoice_id': invoice.id, 'paid': invoice.paid}