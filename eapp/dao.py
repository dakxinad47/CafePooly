from datetime import date
import hashlib
import math

import cloudinary.uploader
from flask_login import current_user
from sqlalchemy import extract, func

from eapp import app, db
from eapp.models import (
    Cashier,
    Customer,
    Dish,
    Drink,
    DrinkCategory,
    Food,
    Invoice,
    InvoiceDetails,
    OfflineInvoice,
    OnlineInvoice,
    Policy,
    ServiceStaff,
    Staff,
)


SYSTEM_ERROR_MSG = 'Lỗi hệ thống, vui lòng thử lại sau!'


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


def load_dish(kw=None, cate_id=None, page=1, dish_type=None):
    page = max(1, int(page))
    page_size = app.config["PAGE_SIZE"]
    start = (page - 1) * page_size

    return (filter_dish(kw, cate_id, dish_type)
            .order_by(Dish.id)
            .slice(start, start + page_size)
            .all())


def load_available_dishes(kw=None, cate_id=None, dish_type=None):
    """Danh sách món còn bán cho nhân viên phục vụ lập hóa đơn tại quán."""
    return (filter_dish(kw, cate_id, dish_type, available_only=True)
            .order_by(Dish.id)
            .all())


def count_dish(kw=None, cate_id=None, dish_type=None):
    return filter_dish(kw, cate_id, dish_type).count()


def authenticate(username, password):
    if not username or not password:
        return None
    password = hashlib.md5(password.strip().encode('utf-8')).hexdigest()
    username = username.strip()

    # nhân viên và khách hàng nằm ở 2 bảng khác nhau nên tìm lần lượt
    return (Staff.query.filter(Staff.username == username, Staff.password == password).first()
            or Customer.query.filter(Customer.username == username, Customer.password == password).first())


def check_existing_username(username):
    if not username:
        return None
    username = username.strip()
    return (Staff.query.filter(Staff.username == username).first()
            or Customer.query.filter(Customer.username == username).first())


def add_staff(name, username, password, avatar):
    password = str(hashlib.md5(password.strip().encode('utf-8')).hexdigest())

    u = ServiceStaff(name=name, username=username.strip(), password=password)

    if avatar and getattr(avatar, 'filename', None):
        res = cloudinary.uploader.upload(avatar)
        u.avatar = res['secure_url']

    db.session.add(u)
    db.session.commit()
    return u


def count_dish_by_category():
    """Số đồ uống theo từng loại + số món ăn (cho trang chủ admin)."""
    rows = (db.session.query(DrinkCategory.name, func.count(Drink.id))
            .outerjoin(Drink, Drink.drink_category_id == DrinkCategory.id)
            .group_by(DrinkCategory.id, DrinkCategory.name)
            .order_by(DrinkCategory.id).all())
    rows.append(('Món ăn', Food.query.count()))
    return rows


# ===== Chính sách & Món =====
def get_dish_by_id(dish_id):
    try:
        return db.session.get(Dish, int(dish_id))
    except (TypeError, ValueError):
        return None


def get_policy():
    return Policy.query.first()


def get_max_quantity():
    """Tổng số món tối đa trong mỗi hóa đơn, lấy từ bảng Policy."""
    policy = get_policy()
    return policy.max_quantity if policy and policy.max_quantity else 10


def get_service_fee():
    """Phí phục vụ áp cho hóa đơn offline, lấy từ bảng Policy."""
    policy = get_policy()
    return float(policy.service_fee) if policy and policy.service_fee else 0.0


# ===== Giỏ hàng (session, trước khi đặt hàng online) =====
def add_to_cart(cart, dish_id):
    """Thêm 1 món vào giỏ (hoặc +1 nếu đã có). Món hết bán -> LookupError (404).
    Vượt Policy.max_quantity -> ValueError (400)."""
    dish = get_dish_by_id(dish_id)
    if not dish or not dish.available:
        raise LookupError('Món này hiện không có sẵn!')

    cart = cart or {}
    dish_key = str(dish.id)
    quantity = cart[dish_key]['quantity'] + 1 if dish_key in cart else 1

    other_total = sum(c['quantity'] for k, c in cart.items() if k != dish_key)
    max_quantity = get_max_quantity()
    if other_total + quantity > max_quantity:
        raise ValueError(f'Tổng số món mỗi đơn tối đa {max_quantity} phần!')

    cart[dish_key] = {'id': dish.id, 'name': dish.name, 'price': dish.price, 'quantity': quantity}
    return cart


def update_cart_quantity(cart, dish_id, quantity):
    """Sửa số lượng 1 món trong giỏ. Số lượng sai hoặc vượt mức -> ValueError (400)."""
    if not cart or dish_id not in cart:
        return cart

    if isinstance(quantity, bool):
        raise ValueError('Số lượng không hợp lệ!')
    try:
        quantity = int(quantity)
    except (TypeError, ValueError):
        raise ValueError('Số lượng không hợp lệ!')
    if quantity < 1:
        raise ValueError('Số lượng phải lớn hơn 0!')

    other_total = sum(c['quantity'] for k, c in cart.items() if k != dish_id)
    max_quantity = get_max_quantity()
    if other_total + quantity > max_quantity:
        raise ValueError(
            f'Tổng số món mỗi đơn tối đa {max_quantity} phần '
            f'(món này tối đa {max(0, max_quantity - other_total)} phần)!'
        )

    cart[dish_id]['quantity'] = quantity
    return cart


def remove_from_cart(cart, dish_id):
    if cart and dish_id in cart:
        del cart[dish_id]
    return cart


# ===== Dựng hóa đơn dùng chung (Online & Offline) =====
def _build_invoice_details(invoice, items):
    """Kiểm tra món còn bán, số lượng theo Policy, gộp món trùng và lấy giá từ DB.
    Dùng chung cho cả OnlineInvoice và OfflineInvoice (không tự commit)."""
    if not items or not isinstance(items, (list, tuple)):
        raise ValueError('Danh sách món đang trống!')

    max_quantity = get_max_quantity()
    merged = {}
    total_quantity = 0

    for item in items:
        if not isinstance(item, dict):
            raise ValueError('Dữ liệu món không hợp lệ!')

        try:
            dish_id = int(item.get('id'))
        except (TypeError, ValueError):
            raise ValueError('Mã món không hợp lệ!')

        raw_qty = item.get('quantity')
        if isinstance(raw_qty, bool):
            raise ValueError('Số lượng không hợp lệ!')
        try:
            quantity = int(raw_qty)
        except (TypeError, ValueError):
            raise ValueError('Số lượng không hợp lệ!')

        if quantity < 1:
            raise ValueError('Số lượng phải lớn hơn 0!')

        merged[dish_id] = merged.get(dish_id, 0) + quantity
        total_quantity += quantity
        if total_quantity > max_quantity:
            raise ValueError(f'Tổng số món mỗi hóa đơn tối đa {max_quantity} phần!')

    for dish_id, quantity in merged.items():
        dish = db.session.get(Dish, dish_id)
        if not dish or not dish.available:
            raise ValueError(f'Món #{dish_id} hiện không còn bán!')

        db.session.add(InvoiceDetails(
            invoice=invoice,
            dish=dish,
            quantity=quantity,
            total=dish.price * quantity,
        ))


# ===== Hóa đơn online (Khách hàng) =====
def add_online_invoice(cart):
    """Tạo hóa đơn online (chưa thanh toán, chưa giao) từ giỏ hàng trong session.
    Không áp phí phục vụ (Policy.service_fee chỉ áp cho hóa đơn offline)."""
    if not current_user.is_authenticated:
        raise ValueError('Vui lòng đăng nhập để đặt hàng!')
    if not isinstance(current_user._get_current_object(), Customer):
        raise ValueError('Chỉ tài khoản khách hàng mới đặt hàng online!')
    if not cart:
        raise ValueError('Giỏ hàng đang trống!')

    try:
        invoice = OnlineInvoice(customer_id=current_user.id, paid=False, shipped=False)
        db.session.add(invoice)
        _build_invoice_details(invoice, list(cart.values()))
        invoice.tinh_tong_tien(service_fee=0)
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise

    return invoice


def load_online_invoices(customer_id=None):
    query = OnlineInvoice.query
    if customer_id is not None:
        query = query.filter(OnlineInvoice.customer_id == customer_id)
    return query.order_by(OnlineInvoice.id.desc()).all()


def pay_online_invoice(invoice_id):
    """Mô phỏng AppThanhToanOnline: khách tự bấm thanh toán cho đơn của chính mình."""
    if not current_user.is_authenticated or not isinstance(current_user._get_current_object(), Customer):
        raise ValueError('Chỉ tài khoản khách hàng mới thanh toán đơn online!')

    invoice = db.session.get(OnlineInvoice, int(invoice_id))
    if not invoice or invoice.customer_id != current_user.id:
        raise LookupError('Không tìm thấy đơn hàng!')
    if invoice.paid:
        raise ValueError('Đơn hàng này đã được thanh toán!')

    try:
        invoice.paid = True
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise

    return invoice


def mark_online_invoice_shipped(invoice_id):
    """Nhân viên phục vụ đánh dấu đơn online đã giao."""
    invoice = db.session.get(OnlineInvoice, int(invoice_id))
    if not invoice:
        raise LookupError('Không tìm thấy đơn hàng online!')
    if invoice.shipped:
        raise ValueError('Đơn hàng này đã được giao trước đó!')

    try:
        invoice.shipped = True
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise

    return invoice


# ===== Hóa đơn offline (Nhân viên phục vụ & Thu ngân) =====
def add_offline_invoice(items):
    """Tạo hóa đơn tại quán (chưa thanh toán, chờ thu ngân) và cộng Policy.service_fee."""
    if not current_user.is_authenticated or not isinstance(current_user._get_current_object(), Staff):
        raise ValueError('Chỉ nhân viên mới được lập hóa đơn tại quán!')

    try:
        invoice = OfflineInvoice(staff_id=current_user.id, paid=False)
        db.session.add(invoice)
        _build_invoice_details(invoice, items)
        invoice.tinh_tong_tien(service_fee=get_service_fee())
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise

    return invoice


def load_my_offline_invoices():
    if not current_user.is_authenticated:
        return []
    return (OfflineInvoice.query
            .filter(OfflineInvoice.staff_id == current_user.id)
            .order_by(OfflineInvoice.id.desc())
            .all())


def load_pending_offline_invoices():
    """Hóa đơn offline chờ thu ngân thanh toán (ưu tiên lập trước thu trước)."""
    return (OfflineInvoice.query
            .filter(OfflineInvoice.paid == False)
            .order_by(OfflineInvoice.id.asc())
            .all())


def load_paid_offline_invoices(limit=20):
    return (OfflineInvoice.query
            .filter(OfflineInvoice.paid == True)
            .order_by(OfflineInvoice.id.desc())
            .limit(limit)
            .all())


def get_offline_invoice_by_id(invoice_id):
    try:
        return db.session.get(OfflineInvoice, int(invoice_id))
    except (TypeError, ValueError):
        return None


def pay_offline_invoice(invoice_id, cash_received):
    """Thu ngân xác nhận thanh toán hóa đơn offline, trả về (invoice, change)."""
    cashier = current_user._get_current_object() if current_user.is_authenticated else None
    if not isinstance(cashier, Cashier):
        raise ValueError('Chỉ thu ngân mới được xử lý thanh toán!')

    invoice = get_offline_invoice_by_id(invoice_id)
    if not invoice:
        raise LookupError('Không tìm thấy hóa đơn!')
    if invoice.paid:
        raise ValueError('Hóa đơn này đã được thanh toán!')

    if isinstance(cash_received, bool):
        raise ValueError('Số tiền khách đưa không hợp lệ!')
    try:
        cash = float(cash_received)
    except (TypeError, ValueError):
        raise ValueError('Số tiền khách đưa không hợp lệ!')

    if not math.isfinite(cash) or cash < 0:
        raise ValueError('Số tiền khách đưa không hợp lệ!')
    if cash < invoice.total:
        raise ValueError(f'Tiền khách đưa chưa đủ! Cần ít nhất {invoice.total:,.0f} VNĐ.')

    try:
        change = invoice.tinh_tien_thua(cash)
        cashier.xu_ly_thanh_toan(invoice)
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise

    return invoice, change


# ===== Thống kê doanh thu =====
def stats_revenue_by_dishes(kw=None, sort_by='revenue', order='desc'):
    """Thống kê từng món (chỉ tính hóa đơn đã thanh toán): (id, name, total_qty, total_revenue)."""
    total_qty = func.sum(InvoiceDetails.quantity)
    total_revenue = func.sum(InvoiceDetails.total)

    query = (db.session.query(Dish.id, Dish.name, total_qty, total_revenue)
             .join(InvoiceDetails, InvoiceDetails.dish_id == Dish.id)
             .join(Invoice, Invoice.id == InvoiceDetails.invoice_id)
             .filter(Invoice.paid == True))
    if kw:
        query = query.filter(Dish.name.contains(kw))

    sort_map = {
        'id': Dish.id,
        'quantity': total_qty,
        'revenue': total_revenue,
    }
    sort_col = sort_map.get(sort_by, total_revenue)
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
