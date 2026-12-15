from eapp.models import DrinkCategory, Dish, Drink
from eapp import app, db


def load_category():
    return DrinkCategory.query.order_by(DrinkCategory.id).all()


def _filter_dish(kw=None, cate_id=None, dish_type=None):
    query = Dish.query

    if dish_type:
        query = query.filter(Dish.type == dish_type)   # 'food' hoặc 'drink'

    if kw:
        query = query.filter(Dish.name.contains(kw))
    if cate_id:
        # category_id chỉ có ở Drink (drink_category_id), nên lọc qua subquery
        query = query.filter(Dish.id.in_(
            db.session.query(Drink.id)
            .filter(Drink.drink_category_id == int(cate_id))
        ))

    return query


def load_dish(kw=None, cate_id=None, page=1, dish_type=None):
    page_size = app.config["PAGE_SIZE"]
    start = (page - 1) * page_size

    return (_filter_dish(kw, cate_id, dish_type)
            .order_by(Dish.id)
            .slice(start, start + page_size)
            .all())


def count_dish(kw=None, cate_id=None, dish_type=None):
    return _filter_dish(kw, cate_id, dish_type).count()