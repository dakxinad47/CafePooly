import math

from flask import render_template, request

from eapp import app, dao
from eapp.decorators import customer_required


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
@customer_required
def menu():
    return show_dishes('Thực đơn')


@app.route('/food')
@customer_required
def food():
    return show_dishes('Món Ăn', dish_type='food')