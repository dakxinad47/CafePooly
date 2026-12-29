import math

from flask import redirect, render_template, request, url_for
from flask_login import current_user

from eapp import app, dao


def _require_login():
    """Phải đăng nhập mới xem được thực đơn đầy đủ (khách chỉ thấy trang giới thiệu ở '/')."""
    if not current_user.is_authenticated:
        return redirect(url_for('login_view', next=request.path))
    return None


def show_dishes(title, dish_type=None):
    kw = request.args.get('kw')
    cate_id = request.args.get('drink_category_id') if dish_type != 'food' else None
    try:
        page = max(1, int(request.args.get('page', 1)))
    except (TypeError, ValueError):
        page = 1

    dishes = dao.load_dish(kw=kw, cate_id=cate_id, page=page, dish_type=dish_type)
    pages = math.ceil(
        dao.count_dish(kw=kw, cate_id=cate_id, dish_type=dish_type)
        / app.config['PAGE_SIZE']
    )

    return render_template(
        'index.html',
        title=title,
        dishes=dishes,
        pages=pages,
        kw=kw,
        drink_category_id=cate_id,
        endpoint=request.endpoint,
    )


@app.route('/')
def index():
    return render_template('home.html', groups=dao.load_featured_dishes())


@app.route('/menu')
def menu():
    guard = _require_login()
    if guard:
        return guard
    return show_dishes('Thực đơn')


@app.route('/food')
def food():
    guard = _require_login()
    if guard:
        return guard
    return show_dishes('Món Ăn', dish_type='food')