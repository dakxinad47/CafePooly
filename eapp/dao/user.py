import cloudinary.uploader
from flask_login import current_user

from eapp import db
from eapp.dao.base import hash_password, transaction
from eapp.models import (
    Cashier,
    Customer,
    Manager,
    Role,
    ServiceStaff,
    Staff,
    WarehouseStaff,
)

_ROLE_CLASS = {
    Role.MANAGER: Manager,
    Role.CASHIER: Cashier,
    Role.SERVICE_STAFF: ServiceStaff,
    Role.WAREHOUSE_STAFF: WarehouseStaff,
}


def _parse_role(role):
    if isinstance(role, Role):
        return role
    if not isinstance(role, str):
        raise ValueError('Vai trò không hợp lệ!')
    try:
        return Role[role.strip()]
    except KeyError:
        raise ValueError('Vai trò không hợp lệ!')


def authenticate(username, password):
    if not username or not password:
        return None
    pw_hash = hash_password(password)
    username = username.strip()

    # nhân viên và khách hàng nằm ở 2 bảng khác nhau nên tìm lần lượt
    return (
        Staff.query.filter(Staff.username == username, Staff.password == pw_hash).first()
        or Customer.query.filter(Customer.username == username, Customer.password == pw_hash).first()
    )


def check_existing_username(username, exclude_staff_id=None):
    if not username:
        return None
    username = username.strip()

    staff_q = Staff.query.filter(Staff.username == username)
    if exclude_staff_id is not None:
        staff_q = staff_q.filter(Staff.id != int(exclude_staff_id))

    return staff_q.first() or Customer.query.filter(Customer.username == username).first()


def load_staff(kw=None, role=None):
    """Danh sách nhân viên, hỗ trợ tìm theo tên/username và lọc theo vai trò."""
    query = Staff.query

    if kw:
        kw = kw.strip()
        query = query.filter(Staff.name.contains(kw) | Staff.username.contains(kw))

    if role:
        try:
            role_enum = _parse_role(role)
        except ValueError:
            return []
        query = query.filter(Staff.role == role_enum)

    return query.order_by(Staff.id.asc()).all()


def get_staff_by_id(staff_id):
    try:
        return db.session.get(Staff, int(staff_id))
    except (TypeError, ValueError):
        return None


def add_staff(name, username, password, role, avatar=None):
    """Chỉ Manager gọi hàm này để tạo tài khoản nhân viên."""
    name = (name or '').strip()
    username = (username or '').strip()
    if not name or not username or not password:
        raise ValueError('Vui lòng nhập đầy đủ họ tên, tên đăng nhập và mật khẩu!')

    role_enum = _parse_role(role)
    pw_hash = hash_password(password)

    staff_cls = _ROLE_CLASS[role_enum]
    u = staff_cls(name=name, username=username, password=pw_hash)

    if avatar and getattr(avatar, 'filename', None):
        res = cloudinary.uploader.upload(avatar)
        u.avatar = res['secure_url']

    with transaction():
        db.session.add(u)

    return u


def update_staff(staff_id, name, username, role, password=None, avatar=None):
    """Cập nhật nhân viên. Để trống mật khẩu nếu không muốn đổi."""
    staff = get_staff_by_id(staff_id)
    if not staff:
        raise LookupError('Không tìm thấy nhân viên!')

    name = (name or '').strip()
    username = (username or '').strip()
    if not name or not username:
        raise ValueError('Họ tên và tên đăng nhập không được để trống!')

    if check_existing_username(username, exclude_staff_id=staff.id):
        raise ValueError(f'Username "{username}" đã tồn tại!')

    role_enum = _parse_role(role)
    if current_user.is_authenticated and staff.id == current_user.id and role_enum != Role.MANAGER:
        raise ValueError('Không thể tự hạ vai trò Quản lý của chính mình!')

    old_role = staff.role
    with transaction():
        staff.name = name
        staff.username = username

        if password:
            staff.password = hash_password(password)

        if avatar and getattr(avatar, 'filename', None):
            res = cloudinary.uploader.upload(avatar)
            staff.avatar = res['secure_url']

        db.session.flush()
        # Cập nhật role trực tiếp trên bảng để tránh cảnh báo đổi lớp polymorphic của SQLAlchemy
        if role_enum != old_role:
            db.session.execute(
                Staff.__table__.update().where(Staff.id == staff.id).values(role=role_enum)
            )

    return staff


def check_existing_phone(phone):
    if not phone:
        return None
    return Customer.query.filter(Customer.phone == phone.strip()).first()


def add_customer(username, name, password, address, phone):
    """Dùng cho trang /register công khai — ai cũng đăng ký được tài khoản Khách hàng."""
    pw_hash = hash_password(password)

    u = Customer(
        username=username.strip(),
        name=name,
        password=pw_hash,
        address=address,
        phone=phone.strip() if phone else phone,
    )

    with transaction():
        db.session.add(u)

    return u