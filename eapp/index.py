import math
from eapp import app, dao, login
from eapp.models import get_user_by_id
from flask import render_template, request


@login.user_loader
def load_user(user_id):
    return get_user_by_id(user_id)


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

if __name__ == '__main__':
    with app.app_context():
        app.run(debug=True)