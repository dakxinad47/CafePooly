from datetime import date
from eapp.models import DrinkCategory, Dish, Drink, Staff, Food, Invoice, InvoiceDetails, Customer, Policy, \
    OnlineInvoice
from eapp import app, db
import hashlib
from flask_login import current_user
import cloudinary.uploader
from sqlalchemy import func, extract


def load_category():
    return DrinkCategory.query.order_by(DrinkCategory.id).all()


def filter_dish(kw=None, cate_id=None, dish_type=None):
    query = Dish.query

    if dish_type:
        query = query.filter(Dish.type == dish_type)  # 'food' hoặc 'drink'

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

    return (filter_dish(kw, cate_id, dish_type)
            .order_by(Dish.id)
            .slice(start, start + page_size)
            .all())


def count_dish(kw=None, cate_id=None, dish_type=None):
    return filter_dish(kw, cate_id, dish_type).count()


def authenticate(username, password):
    password = hashlib.md5(password.strip().encode('utf-8')).hexdigest()
    username = username.strip()

    # nhân viên và khách hàng nằm ở 2 bảng khác nhau nên tìm lần lượt
    return (Staff.query.filter(Staff.username == username, Staff.password == password).first()
        or Customer.query.filter(Customer.username == username, Customer.password == password).first())


def check_existing_username(username):
    return Staff.query.filter(Staff.username == username.strip()).first()


def add_staff(name, username, password, avatar):
    password = str(hashlib.md5(password.strip().encode('utf-8')).hexdigest())

    u = Staff(name=name, username=username, password=password)

    if avatar:
        res = cloudinary.uploader.upload(avatar)
        u.avatar = res['secure_url']

    db.session.add(u)
    db.session.commit()


def count_dish_by_category():
    """Số đồ uống theo từng loại + số món ăn (cho trang chủ admin)."""
    rows = (db.session.query(DrinkCategory.name, func.count(Drink.id))
            .outerjoin(Drink, Drink.drink_category_id == DrinkCategory.id)
            .group_by(DrinkCategory.id, DrinkCategory.name)
            .order_by(DrinkCategory.id).all())
    rows.append(('Món ăn', Food.query.count()))
    return rows


def add_invoice(cart):
    if cart:
        r = Invoice(user_id=current_user.id)
        db.session.add(r)

        for c in cart.values():
            d = InvoiceDetails(quantity=c['quantity'], price=c['price'], receipt=r, product_id=c['id'])
            db.session.add(d)

        db.session.commit()


# ===== Giỏ hàng / đặt món online =====
def get_dish_by_id(dish_id):
    try:
        return db.session.get(Dish, int(dish_id))
    except (TypeError, ValueError):
        return None


def get_max_quantity():
    """Số lượng tối đa mỗi món trong giỏ, lấy từ bảng Policy."""
    policy = Policy.query.first()
    return policy.max_quantity if policy and policy.max_quantity else 100


def add_online_invoice(cart):
    """Tạo hóa đơn online (chưa thanh toán, chưa giao) từ giỏ hàng trong session.
    Giá lấy lại từ DB, không tin giá nằm trong giỏ."""
    if not current_user.is_authenticated:
        raise ValueError('Vui lòng đăng nhập để đặt hàng!')
    if not isinstance(current_user._get_current_object(), Customer):
        raise ValueError('Chỉ tài khoản khách hàng mới đặt hàng online!')
    if not cart:
        raise ValueError('Giỏ hàng đang trống!')

    try:
        invoice = OnlineInvoice(customer_id=current_user.id)
        db.session.add(invoice)

        for c in cart.values():
            dish = db.session.get(Dish, int(c['id']))
            if not dish or not dish.available:
                raise ValueError(f"Món '{c['name']}' hiện không còn bán")
            db.session.add(InvoiceDetails(invoice=invoice, dish=dish,quantity=c['quantity'],total=dish.price * c['quantity']))

        invoice.tinh_tong_tien()
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise

    return invoice


def stats_revenue_by_dishes(kw=None):
    """Doanh thu từng món (chỉ tính hóa đơn đã thanh toán)."""
    query = (db.session.query(Dish.id, Dish.name, func.sum(InvoiceDetails.total))
             .join(InvoiceDetails, InvoiceDetails.dish_id == Dish.id)
             .join(Invoice, Invoice.id == InvoiceDetails.invoice_id)
             .filter(Invoice.paid == True))
    if kw:
        query = query.filter(Dish.name.contains(kw))

    return (query.group_by(Dish.id, Dish.name)
            .order_by(func.sum(InvoiceDetails.total).desc()).all())


def stats_revenue_by_time(time='month', year=None):
    """Doanh thu theo ngày / tháng / năm. `time` chỉ nhận 3 giá trị này (tránh chèn SQL)."""
    year = int(year) if year else date.today().year

    if time == 'day':
        key = Invoice.date
    elif time == 'year':
        key = extract('year', Invoice.date)
    else:
        time, key = 'month', extract('month', Invoice.date)

    query = db.session.query(key, func.sum(Invoice.total)).filter(Invoice.paid == True)
    if time != 'year':
        query = query.filter(extract('year', Invoice.date) == year)

    return query.group_by(key).order_by(key).all()
