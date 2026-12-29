from flask import render_template, request, session

from eapp import app, dao, utils
from eapp.decorators import customer_required, handle_api_errors


@app.route('/cart')
@customer_required
def cart_view():
    return render_template('cart.html')


@app.route('/api/carts', methods=['POST'])
@customer_required
@handle_api_errors
def add_to_cart():
    cart = session.get('cart')
    if not cart:
        cart = {}

    # tên và giá lấy từ DB, không nhận từ trình duyệt
    data = request.get_json(silent=True) or {}
    dish = dao.get_dish_by_id(data.get('id'))
    if not dish or not dish.available:
        raise LookupError('Món này hiện không có sẵn!')

    dish_key = str(dish.id)
    quantity = cart[dish_key]['quantity'] + 1 if dish_key in cart else 1
    current_total = sum(c['quantity'] for c in cart.values())

    max_quantity = dao.get_max_quantity()
    if current_total + 1 > max_quantity:
        raise ValueError(f'Tổng số món mỗi đơn tối đa {max_quantity} phần!')

    cart[dish_key] = {
        'id': dish.id,
        'name': dish.name,
        'price': dish.price,
        'quantity': quantity,
    }

    session['cart'] = cart

    return utils.count_cart(cart)


@app.route('/api/cart/<dish_id>', methods=['PUT'])
@customer_required
@handle_api_errors
def update_cart(dish_id):
    cart = session.get('cart')

    if cart and dish_id in cart:
        data = request.get_json(silent=True) or {}
        try:
            quantity = int(data.get('quantity'))
        except (TypeError, ValueError):
            raise ValueError('Số lượng không hợp lệ!')

        other_total = sum(c['quantity'] for k, c in cart.items() if k != dish_id)
        max_quantity = dao.get_max_quantity()
        if quantity < 1:
            raise ValueError('Số lượng phải lớn hơn 0!')
        if other_total + quantity > max_quantity:
            raise ValueError(
                f'Tổng số món mỗi đơn tối đa {max_quantity} phần (món này tối đa {max(0, max_quantity - other_total)} phần)!'
            )

        cart[dish_id]['quantity'] = quantity
        session['cart'] = cart

    return utils.count_cart(cart)


@app.route('/api/cart/<dish_id>', methods=['DELETE'])
@customer_required
@handle_api_errors
def delete_cart(dish_id):
    cart = session.get('cart')

    if cart and dish_id in cart:
        del cart[dish_id]
        session['cart'] = cart

    return utils.count_cart(cart)