from contextlib import contextmanager
import hashlib

from eapp import db
from eapp.models import Policy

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