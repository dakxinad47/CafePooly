import math
from eapp import app, dao, login, admin, utils
from eapp.blueprints.service import service_bp
from eapp.blueprints.cashier import cashier_bp
from eapp.decorators import home_url
from eapp.models import get_user_by_id, Customer
from flask import render_template, request, redirect, flash, session, url_for
from flask_login import login_user, logout_user, current_user

app.register_blueprint(service_bp)
app.register_blueprint(cashier_bp)


def show_dishes(title, dish_type=None):
    kw = request.args.get('kw')
    cate_id = request.args.get('drink_category_id') if dish_type != 'food' else None
    try:
        page = max(1, int(request.args.get('page', 1)))
    except (TypeError, ValueError):
        page = 1

    dishes = dao.load_dish(kw=kw, cate_id=cate_id, page=page, dish_type=dish_type)
    pages = math.ceil(dao.count_dish(kw=kw, cate_id=cate_id, dish_type=dish_type)
                      / app.config['PAGE_SIZE'])

    return render_template('index.html', title=title, dishes=dishes, pages=pages,
                           kw=kw, drink_category_id=cate_id, endpoint=request.endpoint)


@app.route('/')
def index():
    return show_dishes('Trang Chủ')


@app.route('/food')
def food():
    return show_dishes('Món Ăn', dish_type='food')


@app.route('/login')
def login_view():
    return render_template('login.html')


@app.route('/login', methods=['POST'])
def login_process():
    username = request.form.get('username')
    password = request.form.get('password')

    user = dao.authenticate(username=username, password=password)

    if not user:
        flash('Tên đăng nhập hoặc mật khẩu không hợp lệ!', 'danger')
        return redirect("/login")

    login_user(user=user)

    next_url = request.args.get('next')
    # chỉ cho chuyển hướng trong site, tránh nhảy sang web lạ
    if next_url and next_url.startswith('/') and not next_url.startswith('//'):
        return redirect(next_url)

    return redirect(home_url(user))


@app.route('/register')
def register_view():
    return render_template('register.html')


@app.route('/register', methods=['POST'])
def register_process():
    """Trang đăng ký công khai — chỉ tạo tài khoản Khách hàng.
    Tạo tài khoản nhân viên do Manager thực hiện riêng ở /admin/add-staff."""
    password = request.form.get('password')
    confirm = request.form.get('confirm')
    username = request.form.get('username')
    phone = request.form.get('phone')

    if not password or not confirm or password != confirm:
        flash('Mật khẩu không khớp!', 'danger')
    elif dao.check_existing_username(username):
        flash(f'Username "{username}" đã tồn tại!', 'danger')
    elif dao.check_existing_phone(phone):
        flash(f'Số điện thoại "{phone}" đã được đăng ký!', 'danger')
    else:
        data = request.form.to_dict()
        del data['confirm']

        try:
            dao.add_customer(**data)
            return redirect('/login')
        except Exception as ex:
            flash('Đăng ký thất bại do: ' + str(ex), 'danger')

    return render_template('register.html')


@app.route('/logout')
def logout_view():
    logout_user()
    return redirect('/login')


@app.route('/cart')
def cart_view():
    return render_template('cart.html')


@app.route('/api/carts', methods=['POST'])
def add_to_cart():
    cart = session.get('cart')
    if not cart:
        cart = {}

    # tên và giá lấy từ DB, không nhận từ trình duyệt
    data = request.get_json(silent=True) or {}
    dish = dao.get_dish_by_id(data.get('id'))
    if not dish or not dish.available:
        return {'status': 404, 'err_msg': 'Món này hiện không có sẵn!'}, 404

    dish_key = str(dish.id)
    quantity = cart[dish_key]['quantity'] + 1 if dish_key in cart else 1
    current_total = sum(c['quantity'] for c in cart.values())

    max_quantity = dao.get_max_quantity()
    if current_total + 1 > max_quantity:
        return {'status': 400, 'err_msg': f'Tổng số món mỗi đơn tối đa {max_quantity} phần!'}, 400

    cart[dish_key] = {
        'id': dish.id,
        'name': dish.name,
        'price': dish.price,
        'quantity': quantity
    }

    session['cart'] = cart

    return utils.count_cart(cart)


@app.route('/api/cart/<dish_id>', methods=['PUT'])
def update_cart(dish_id):
    cart = session.get('cart')

    if cart and dish_id in cart:
        data = request.get_json(silent=True) or {}
        try:
            quantity = int(data.get('quantity'))
        except (TypeError, ValueError):
            return {'status': 400, 'err_msg': 'Số lượng không hợp lệ!'}, 400

        other_total = sum(c['quantity'] for k, c in cart.items() if k != dish_id)
        max_quantity = dao.get_max_quantity()
        if quantity < 1:
            return {'status': 400, 'err_msg': 'Số lượng phải lớn hơn 0!'}, 400
        if other_total + quantity > max_quantity:
            return {
                'status': 400,
                'err_msg': f'Tổng số món mỗi đơn tối đa {max_quantity} phần (món này tối đa {max(0, max_quantity - other_total)} phần)!',
            }, 400

        cart[dish_id]['quantity'] = quantity
        session['cart'] = cart

    return utils.count_cart(cart)


@app.route('/api/cart/<dish_id>', methods=['DELETE'])
def delete_cart(dish_id):
    cart = session.get('cart')

    if cart and dish_id in cart:
        del cart[dish_id]
        session['cart'] = cart

    return utils.count_cart(cart)


@app.route('/api/pay', methods=['POST'])
def pay():
    cart = session.get('cart')
    try:
        invoice = dao.add_online_invoice(cart)
    except ValueError as ex:        # lỗi nghiệp vụ: chưa đăng nhập, giỏ trống, món hết bán...
        return {'status': 400, 'err_msg': str(ex)}, 400
    except Exception as ex:
        print(ex)
        return {'status': 500, 'err_msg': 'LỖI HỆ THỐNG! VUI LÒNG QUAY LẠI SAU!'}, 500
    else:
        del session['cart']
        return {'status': 200, 'invoice_id': invoice.id}


@app.route('/my-orders')
def my_orders():
    if not current_user.is_authenticated:
        return redirect(url_for('login_view', next=request.path))
    if not isinstance(current_user._get_current_object(), Customer):
        return 'Chỉ tài khoản khách hàng mới có trang đơn hàng online!', 403

    return render_template('my_orders.html', orders=dao.load_online_invoices(customer_id=current_user.id))


@app.route('/api/orders/<int:invoice_id>/pay', methods=['POST'])
def pay_online_order(invoice_id):
    if not current_user.is_authenticated:
        return {'status': 401, 'err_msg': 'Vui lòng đăng nhập!'}, 401
    try:
        invoice = dao.pay_online_invoice(invoice_id)
    except LookupError as ex:
        return {'status': 404, 'err_msg': str(ex)}, 404
    except ValueError as ex:
        return {'status': 400, 'err_msg': str(ex)}, 400
    except Exception as ex:
        print(ex)
        return {'status': 500, 'err_msg': 'LỖI HỆ THỐNG! VUI LÒNG QUAY LẠI SAU!'}, 500

    return {'status': 200, 'invoice_id': invoice.id, 'paid': invoice.paid}


@app.context_processor
def common_attributes():
    # biến dùng chung cho mọi template (header.html cần categories và carts)
    return {
        'categories': dao.load_category(),
        'carts': utils.count_cart(session.get('cart')),
        'home_url': home_url,
        'max_quantity': dao.get_max_quantity(),
    }


@login.user_loader
def load_user(user_id):
    return get_user_by_id(user_id)


if __name__ == '__main__':
    with app.app_context():
        app.run(debug=True)