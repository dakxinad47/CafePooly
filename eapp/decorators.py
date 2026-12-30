from functools import wraps

from flask import current_app, redirect, request, url_for
from flask_login import current_user

from eapp.dao.base import SYSTEM_ERROR_MSG
from eapp.models import Role, Customer

# Trang chủ của từng vai trò sau khi đăng nhập (khách hàng về '/')
ROLE_HOME = {
    Role.MANAGER: '/admin',
    Role.WAREHOUSE_STAFF: '/admin',
    Role.SERVICE_STAFF: '/service/',
    Role.CASHIER: '/cashier/',
}


def home_url(user):
    return ROLE_HOME.get(getattr(user, 'role', None), '/menu')


def role_required(*roles):
    """Chỉ cho các vai trò trong `roles` vào. Khách (Customer) không có thuộc tính role nên luôn bị chặn.
    Đường dẫn có /api/ trả JSON thay vì chuyển hướng, để JavaScript đọc được thông báo."""

    def decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            is_api = '/api/' in request.path

            if not current_user.is_authenticated:
                if is_api:
                    return {'status': 401, 'err_msg': 'Vui lòng đăng nhập!'}, 401
                return redirect(url_for('login_view', next=request.path))

            if getattr(current_user, 'role', None) not in roles:
                if is_api:
                    return {'status': 403, 'err_msg': 'Bạn không có quyền thực hiện thao tác này!'}, 403
                return 'Bạn không có quyền truy cập trang này!', 403

            return f(*args, **kwargs)

        return wrapper

    return decorator


def customer_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        is_api = '/api/' in request.path
        if not current_user.is_authenticated:
            if is_api:
                return {'status': 401, 'err_msg': 'Vui lòng đăng nhập!'}, 401
            return redirect(url_for('login_view', next=request.path))
        if not isinstance(current_user._get_current_object(), Customer):
            if is_api:
                return {'status': 403, 'err_msg': 'Chỉ dành cho khách hàng!'}, 403
            return 'Chỉ dành cho khách hàng!', 403
        return f(*args, **kwargs)

    return wrapper


def handle_api_errors(f):
    """Bắt lỗi cho API JSON: LookupError -> 404, ValueError -> 400, lỗi khác -> 500 kèm ghi log."""

    @wraps(f)
    def wrapper(*args, **kwargs):
        try:
            return f(*args, **kwargs)
        except LookupError as ex:
            return {'status': 404, 'err_msg': str(ex)}, 404
        except ValueError as ex:
            return {'status': 400, 'err_msg': str(ex)}, 400
        except Exception:
            current_app.logger.exception('Lỗi hệ thống tại %s', request.path)
            return {'status': 500, 'err_msg': SYSTEM_ERROR_MSG}, 500

    return wrapper
