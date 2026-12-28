import math

from flask_login import current_user

from eapp import db
from eapp.dao.base import get_max_quantity, get_service_fee, transaction
from eapp.models import (
    Cashier,
    Customer,
    Dish,
    InvoiceDetails,
    OfflineInvoice,
    OnlineInvoice,
    Staff,
)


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

    with transaction():
        invoice = OnlineInvoice(customer_id=current_user.id, paid=False, shipped=False)
        db.session.add(invoice)
        _build_invoice_details(invoice, list(cart.values()))
        invoice.tinh_tong_tien(service_fee=0)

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

    with transaction():
        invoice.paid = True

    return invoice


def mark_online_invoice_shipped(invoice_id):
    """Nhân viên phục vụ đánh dấu đơn online đã giao (bắt buộc đã thanh toán trước)."""
    invoice = db.session.get(OnlineInvoice, int(invoice_id))
    if not invoice:
        raise LookupError('Không tìm thấy đơn hàng online!')
    if not invoice.paid:
        raise ValueError('Đơn hàng chưa được thanh toán, không thể đánh dấu đã giao!')
    if invoice.shipped:
        raise ValueError('Đơn hàng này đã được giao trước đó!')

    with transaction():
        invoice.shipped = True

    return invoice


# ===== Hóa đơn offline (Nhân viên phục vụ & Thu ngân) =====
def add_offline_invoice(items):
    """Tạo hóa đơn tại quán (chưa thanh toán, chờ thu ngân) và cộng Policy.service_fee."""
    if not current_user.is_authenticated or not isinstance(current_user._get_current_object(), Staff):
        raise ValueError('Chỉ nhân viên mới được lập hóa đơn tại quán!')

    with transaction():
        invoice = OfflineInvoice(staff_id=current_user.id, paid=False)
        db.session.add(invoice)
        _build_invoice_details(invoice, items)
        invoice.tinh_tong_tien(service_fee=get_service_fee())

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

    with transaction():
        change = invoice.tinh_tien_thua(cash)
        cashier.xu_ly_thanh_toan(invoice)

    return invoice, change