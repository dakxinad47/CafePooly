from functools import wraps

from flask import redirect, request, url_for
from flask_login import current_user

from eapp.models import Role

# Trang chủ của từng vai trò sau khi đăng nhập (khách hàng về '/')
ROLE_HOME = {
    Role.MANAGER: '/admin',
    Role.WAREHOUSE_STAFF: '/admin',
    Role.SERVICE_STAFF: '/service/',
    Role.CASHIER: '/',          # đổi thành '/cashier/' khi làm xong trang thu ngân
}


def home_url(user):
    return ROLE_HOME.get(getattr(user, 'role', None), '/')


def role_required(*roles):
    """Chỉ cho các vai trò trong `roles` vào. Khách (Customer) không có thuộc tính role nên luôn bị chặn.
    Đường dẫn có /api/ trả JSON thay vì chuyển hướng, để JavaScript đọc được thông báo."""
    def decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            is_api = '/api/' in request.path

            if not current_user.is_authenticated:
                if is_api:
                    return {'status': 401, 'err_msg': 'Vui lòng đăng nhập!'}
                return redirect(url_for('login_view', next=request.path))

            if getattr(current_user, 'role', None) not in roles:
                if is_api:
                    return {'status': 403, 'err_msg': 'Bạn không có quyền thực hiện thao tác này!'}
                return 'Bạn không có quyền truy cập trang này!', 403

            return f(*args, **kwargs)
        return wrapper
    return decorator