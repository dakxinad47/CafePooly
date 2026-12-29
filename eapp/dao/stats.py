from datetime import date

from sqlalchemy import extract, func

from eapp import db
from eapp.models import Dish, Drink, DrinkCategory, Food, Invoice, InvoiceDetails


def count_dish_by_category():
    """Số đồ uống theo từng loại + số món ăn (cho trang chủ admin)."""
    rows = (
        db.session.query(DrinkCategory.name, func.count(Drink.id))
        .outerjoin(Drink, Drink.drink_category_id == DrinkCategory.id)
        .group_by(DrinkCategory.id, DrinkCategory.name)
        .order_by(DrinkCategory.id)
        .all()
    )
    rows.append(('Món ăn', Food.query.count()))
    return rows


def stats_revenue_by_dishes(kw=None, sort_by='quantity', order='desc', month=None, year=None):
    """Thống kê từng món (chỉ tính hóa đơn đã thanh toán): (id, name, total_qty, total_revenue)."""
    total_qty = func.sum(InvoiceDetails.quantity)
    total_revenue = func.sum(InvoiceDetails.total)

    query = (
        db.session.query(Dish.id, Dish.name, total_qty, total_revenue)
        .join(InvoiceDetails, InvoiceDetails.dish_id == Dish.id)
        .join(Invoice, Invoice.id == InvoiceDetails.invoice_id)
        .filter(Invoice.paid == True)
    )
    if kw:
        query = query.filter(Dish.name.contains(kw))
    if month:
        try:
            query = query.filter(extract('month', Invoice.date) == int(month))
        except (TypeError, ValueError):
            pass
    if year:
        try:
            query = query.filter(extract('year', Invoice.date) == int(year))
        except (TypeError, ValueError):
            pass

    sort_map = {
        'id': Dish.id,
        'quantity': total_qty,
        'revenue': total_revenue,
    }
    sort_col = sort_map.get(sort_by, total_qty)
    direction = sort_col.asc() if order == 'asc' else sort_col.desc()

    return query.group_by(Dish.id, Dish.name).order_by(direction, Dish.id.asc()).all()


def stats_revenue_by_time(time='month', year=None, sort_by='time', order='asc'):
    """Doanh thu theo ngày / tháng / năm. `time`, `sort_by`, `order` đều kiểm tra whitelist."""
    try:
        year = int(year) if year else date.today().year
    except (TypeError, ValueError):
        year = date.today().year

    if time == 'day':
        key = Invoice.date
    elif time == 'year':
        key = extract('year', Invoice.date)
    else:
        time, key = 'month', extract('month', Invoice.date)

    total_revenue = func.sum(Invoice.total)
    query = db.session.query(key, total_revenue).filter(Invoice.paid == True)
    if time != 'year':
        query = query.filter(extract('year', Invoice.date) == year)

    sort_col = total_revenue if sort_by == 'revenue' else key
    direction = sort_col.desc() if order == 'desc' else sort_col.asc()

    return query.group_by(key).order_by(direction).all()