from contextlib import contextmanager
from datetime import date
import hashlib

from eapp import db
from eapp.models import Goods, GoodsReceiptNote, GRNDetails, Policy

SYSTEM_ERROR_MSG = 'Lỗi hệ thống, vui lòng quay lại sau!'


@contextmanager
def transaction():
    """Tự commit khi thành công; lỗi thì rollback rồi ném lại exception."""
    try:
        yield
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise


def hash_password(password):
    """Giữ MD5 để các tài khoản cũ trong DB vẫn đăng nhập được."""
    return hashlib.md5(password.strip().encode('utf-8')).hexdigest()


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


def load_goods():
    """Danh sách nguyên liệu cho biểu mẫu phiếu nhập hàng."""
    return Goods.query.order_by(Goods.name.asc()).all()


def load_grns():
    """Lịch sử phiếu nhập hàng mới nhất trước."""
    return GoodsReceiptNote.query.order_by(GoodsReceiptNote.id.desc()).all()


def create_grn(receipt_date_str, items, staff_id):
    """Tạo phiếu nhập hàng (UC04): kiểm tra ngày, dòng nguyên liệu, cộng tồn kho trong 1 transaction."""
    if not receipt_date_str:
        raise ValueError('Vui lòng chọn ngày nhập!')
    try:
        receipt_date = date.fromisoformat(receipt_date_str.strip())
    except ValueError:
        raise ValueError('Ngày nhập không hợp lệ!')
    if receipt_date > date.today():
        raise ValueError('Ngày nhập không được lớn hơn ngày hiện tại!')

    if not items:
        raise ValueError('Phiếu nhập chưa có nguyên liệu nào!')

    merged = {}
    for goods_id_raw, qty_raw in items:
        try:
            goods_id = int(goods_id_raw)
        except (TypeError, ValueError):
            raise ValueError('Nguyên liệu không hợp lệ!')

        try:
            qty = int(qty_raw)
        except (TypeError, ValueError):
            raise ValueError('Số lượng nhập phải là số nguyên!')

        if qty <= 0:
            raise ValueError('Số lượng nhập phải lớn hơn 0!')

        merged[goods_id] = merged.get(goods_id, 0) + qty

    with transaction():
        grn = GoodsReceiptNote(date=receipt_date, staff_id=staff_id)
        db.session.add(grn)

        for goods_id, qty in merged.items():
            goods = db.session.get(Goods, goods_id)
            if not goods:
                raise LookupError(f'Không tìm thấy nguyên liệu #{goods_id}!')
            db.session.add(GRNDetails(
                goods_receipt_note=grn,
                goods=goods,
                imported_quantity=qty,
            ))
            goods.stock_quantity = (goods.stock_quantity or 0) + qty

    return grn


LOW_STOCK_THRESHOLD = 5


def filter_goods(kw=None, status=None, threshold=LOW_STOCK_THRESHOLD):
    """Lọc nguyên liệu theo từ khóa và trạng thái tồn kho (all/low/out)."""
    query = Goods.query

    if kw:
        query = query.filter(Goods.name.contains(kw.strip()))

    if status == 'out':
        query = query.filter(Goods.stock_quantity <= 0)
    elif status == 'low':
        query = query.filter(Goods.stock_quantity <= threshold)

    return query.order_by(Goods.stock_quantity.asc(), Goods.name.asc()).all()


def update_goods_stock(stock_map):
    """Cập nhật tồn kho hàng loạt: stock_map = {goods_id: new_qty}.
    Trả về (số dòng đã đổi, danh sách nguyên liệu dưới ngưỡng cảnh báo)."""
    cleaned = {}
    for goods_id_raw, qty_raw in stock_map.items():
        if qty_raw is None or str(qty_raw).strip() == '':
            continue
        try:
            goods_id = int(goods_id_raw)
        except (TypeError, ValueError):
            raise ValueError('Mã nguyên liệu không hợp lệ!')
        try:
            qty = int(qty_raw)
        except (TypeError, ValueError):
            raise ValueError('Số lượng tồn kho phải là số nguyên!')
        if qty < 0:
            raise ValueError('Số lượng tồn kho không được âm!')
        cleaned[goods_id] = qty

    if not cleaned:
        raise ValueError('Không có dữ liệu tồn kho hợp lệ để cập nhật!')

    updated = 0
    low_items = []
    with transaction():
        for goods_id, qty in cleaned.items():
            goods = db.session.get(Goods, goods_id)
            if not goods:
                raise LookupError(f'Không tìm thấy nguyên liệu #{goods_id}!')
            if goods.stock_quantity != qty:
                goods.stock_quantity = qty
                updated += 1
            if goods.stock_quantity <= LOW_STOCK_THRESHOLD:
                low_items.append(goods.name)

    return updated, low_items


def add_goods(name, unit, price=0, stock_quantity=0):
    name = (name or '').strip()
    unit = (unit or '').strip()
    if not name or not unit:
        raise ValueError('Tên nguyên liệu và đơn vị không được để trống!')
    try:
        price_val = float(price)
        qty_val = int(stock_quantity)
    except (TypeError, ValueError):
        raise ValueError('Đơn giá hoặc số lượng tồn không hợp lệ!')
    if price_val < 0 or qty_val < 0:
        raise ValueError('Đơn giá và số lượng tồn không được âm!')

    goods = Goods(name=name, unit=unit, price=price_val, stock_quantity=qty_val)
    with transaction():
        db.session.add(goods)
    return goods