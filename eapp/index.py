import math
from eapp import app, dao, login, admin, utils
from eapp.models import get_user_by_id, Customer
from flask import render_template, request, redirect, flash, session
from flask_login import login_user, logout_user, current_user


def show_dishes(title, dish_type=None):
    kw = request.args.get('kw')
    cate_id = request.args.get('drink_category_id') if dish_type != 'food' else None
    page = int(request.args.get('page', 1))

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

    next= request.args.get('next')
    # chỉ cho chuyển hướng trong site, tránh nhảy sang web lạ
    if next and next.startswith('/') and not next.startswith('//'):
        return redirect(next)

    return redirect('/')


@app.route('/register')
def register_view():
    return render_template('register.html')


@app.route('/register', methods=['POST'])
def register_process():
    password = request.form.get('password')
    confirm = request.form.get('confirm')
    username = request.form.get('username')

    if not password or not confirm or password != confirm:
        flash('Mật khẩu không khớp!', 'danger')
    elif dao.check_existing_username(username):
        flash(f'Username "{username}" đã tồn tại!', 'danger')
    else:
        data=request.form.copy()
        del data['confirm']

        try:
            dao.add_staff(**data, avatar=request.files.get('avatar'))
            return redirect('/login')
        except Exception as ex:
            flash('Thêm staff thất bại do: ' + str(ex), 'danger')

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
    dish = dao.get_dish_by_id(request.json.get('id'))
    if not dish or not dish.available:
        return {'status': 404, 'err_msg': 'Món này hiện không có sẵn!'}

    id = str(dish.id)
    quantity = cart[id]['quantity'] + 1 if id in cart else 1

    max_quantity = dao.get_max_quantity()
    if quantity > max_quantity:
        return {'status': 400, 'err_msg': f'Mỗi món tối đa {max_quantity} phần!'}

    cart[id] = {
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
        try:
            quantity = int(request.json.get('quantity'))
        except (TypeError, ValueError):
            return {'status': 400, 'err_msg': 'Số lượng không hợp lệ!'}

        max_quantity = dao.get_max_quantity()
        if quantity < 1 or quantity > max_quantity:
            return {'status': 400, 'err_msg': f'Số lượng phải từ 1 đến {max_quantity}!'}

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
        return {'status': 400, 'err_msg': str(ex)}
    except Exception as ex:
        print(ex)
        return {'status': 500, 'err_msg': 'LỖI HỆ THỐNG! VUI LÒNG QUAY LẠI SAU!'}
    else:
        del session['cart']
        return {'status': 200, 'invoice_id': invoice.id}


@app.context_processor
def common_attributes():
    # biến dùng chung cho mọi template (header.html cần categories và carts)
    return {
        'categories': dao.load_category(),
        'carts': utils.count_cart(session.get('cart'))
    }


@login.user_loader
def load_user(user_id):
    return get_user_by_id(user_id)


if __name__ == '__main__':
    with app.app_context():
        app.run(debug=True)