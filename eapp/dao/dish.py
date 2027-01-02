from eapp import app, db
from eapp.models import Dish, Drink, DrinkCategory, Food


def load_category():
    return DrinkCategory.query.order_by(DrinkCategory.id).all()


def filter_dish(kw=None, cate_id=None, dish_type=None, available_only=False):
    query = Dish.query

    if available_only:
        query = query.filter(Dish.available == True)

    if dish_type:
        query = query.filter(Dish.type == dish_type)  # 'food' hoặc 'drink'

    if kw:
        query = query.filter(Dish.name.contains(kw))

    if cate_id:
        try:
            cate_id_int = int(cate_id)
        except (TypeError, ValueError):
            return query.filter(False)
        # category_id chỉ có ở Drink (drink_category_id), nên lọc qua subquery
        query = query.filter(Dish.id.in_(
            db.session.query(Drink.id)
            .filter(Drink.drink_category_id == cate_id_int)
        ))

    return query


def load_dish(kw=None, cate_id=None, page=1, dish_type=None, available_only=True):
    page = max(1, int(page))
    page_size = app.config["PAGE_SIZE"]
    start = (page - 1) * page_size

    return (filter_dish(kw, cate_id, dish_type, available_only=available_only)
            .order_by(Dish.id)
            .slice(start, start + page_size)
            .all())


def load_available_dishes(kw=None, cate_id=None, dish_type=None):
    """Danh sách món còn bán cho nhân viên phục vụ lập hóa đơn tại quán."""
    return (filter_dish(kw, cate_id, dish_type, available_only=True)
            .order_by(Dish.id)
            .all())


def count_dish(kw=None, cate_id=None, dish_type=None, available_only=True):
    return filter_dish(kw, cate_id, dish_type, available_only=available_only).count()


def get_dish_by_id(dish_id):
    try:
        return db.session.get(Dish, int(dish_id))
    except (TypeError, ValueError):
        return None


def load_featured_dishes(limit=2):
    groups = []
    for category in DrinkCategory.query.order_by(DrinkCategory.id).all():
        drinks = (Drink.query
                  .filter(Drink.drink_category_id == category.id, Drink.available == True)
                  .limit(limit)
                  .all())
        if drinks:
            groups.append((category.name, drinks))

    foods = Food.query.filter(Food.available == True).limit(limit).all()
    if foods:
        groups.append(('Món ăn', foods))
    return groups