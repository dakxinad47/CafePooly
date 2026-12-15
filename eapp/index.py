import math
from eapp import app, dao, login
from eapp.models import get_user_by_id
from flask import render_template, request, redirect, flash
from flask_login import login_user, logout_user


@app.context_processor
def common_attributes():
    # biến dùng chung cho mọi template (header.html cần categories và carts)
    return {
        'categories': dao.load_category(),
        'carts': {'total_quantity': 0},   # tạm, làm giỏ hàng sau
    }


def show_dishes(title, dish_type=None):
    kw = request.args.get('kw')
    cate_id = request.args.get('category_id') if dish_type != 'food' else None
    page = int(request.args.get('page', 1))

    dishes = dao.load_dish(kw=kw, cate_id=cate_id, page=page, dish_type=dish_type)
    pages = math.ceil(dao.count_dish(kw=kw, cate_id=cate_id, dish_type=dish_type)
                      / app.config['PAGE_SIZE'])

    return render_template('index.html', title=title, dishes=dishes, pages=pages,
                           kw=kw, category_id=cate_id, endpoint=request.endpoint)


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

@login.user_loader
def load_user(user_id):
    return get_user_by_id(user_id)


if __name__ == '__main__':
    with app.app_context():
        app.run(debug=True)