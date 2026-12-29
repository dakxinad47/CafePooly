from datetime import date

from flask import flash, redirect, request, url_for
from flask_admin import Admin, AdminIndexView, BaseView, expose
from flask_admin.contrib.sqla import ModelView
from flask_login import current_user, logout_user
from wtforms import FloatField, ValidationError

from eapp import app, db, dao
from eapp.models import (Role, Food, Drink, DrinkCategory, DrinkRecipe, Goods,
                         GoodsReceiptNote, GRNDetails, Policy)


def has_role(*roles):
    return current_user.is_authenticated and getattr(current_user, 'role', None) in roles


class RoleMixin:
    """Mỗi view khai báo allowed_roles; không đủ quyền thì ẩn menu và chuyển về đăng nhập."""
    allowed_roles = (Role.MANAGER,)

    def is_accessible(self):
        return has_role(*self.allowed_roles)

    def inaccessible_callback(self, name, **kwargs):
        return redirect(url_for('login_view', next=request.path))

    extra_css = ['/static/css/logo.css']


class MyAdminIndexView(RoleMixin, AdminIndexView):
    allowed_roles = (Role.MANAGER, Role.WAREHOUSE_STAFF)

    @expose('/')
    def index(self):
        return self.render('admin/index.html', stats=dao.count_dish_by_category())


admin = Admin(app=app, name='CafePooly', index_view=MyAdminIndexView())


class AdminModelView(RoleMixin, ModelView):
    pass


class WarehouseModelView(AdminModelView):          # quản lý và nhân viên kho cùng dùng
    allowed_roles = (Role.MANAGER, Role.WAREHOUSE_STAFF)


class AdminBaseView(RoleMixin, BaseView):
    pass


class DishView(AdminModelView):
    column_searchable_list = ['name']
    column_filters = ['name', 'price']
    can_export = True
    edit_modal = True
    page_size = 10
    form_excluded_columns = ['type', 'invoice_details']     # type do Food/Drink tự gán
    form_overrides = {'price': FloatField}                  # cột Float có thể không tự hiện trong form


class FoodView(DishView):
    column_list = ['id', 'name', 'goods', 'price', 'available']


class DrinkView(DishView):
    column_list = ['id', 'name', 'drink_category', 'price', 'available']


class GoodsView(WarehouseModelView):
    column_list = ['id', 'name', 'unit', 'price', 'stock_quantity']
    column_searchable_list = ['name']
    page_size = 10
    form_excluded_columns = ['food', 'grn_details', 'drink_recipes']
    form_overrides = {'price': FloatField}


class PolicyView(AdminModelView):
    form_overrides = {'service_fee': FloatField}

    def on_model_change(self, form, model, is_created):
        if model.service_fee is None or model.service_fee < 0:
            raise ValidationError('Phí phục vụ không được âm!')
        if not model.max_quantity or model.max_quantity < 1:
            raise ValidationError('Số lượng tối đa phải lớn hơn 0!')


class GRNView(WarehouseModelView):
    """Phiếu nhập hàng: 1 phiếu + nhiều dòng nguyên liệu, lưu xong cộng vào tồn kho."""
    can_edit = False        # phiếu đã lập thì không sửa/xóa, tránh lệch tồn kho
    can_delete = False
    column_list = ['id', 'date', 'staff']
    inline_models = [(GRNDetails, dict(form_columns=['id', 'goods', 'imported_quantity']))]
    form_excluded_columns = ['staff']

    def on_model_change(self, form, model, is_created):
        if not is_created:
            return
        if not model.grn_details:
            raise ValidationError('Phiếu nhập chưa có nguyên liệu nào!')
        if model.date and model.date > date.today():
            raise ValidationError('Ngày nhập không được lớn hơn ngày hiện tại!')
        for d in model.grn_details:
            if not d.goods:
                raise ValidationError('Vui lòng chọn nguyên liệu cho tất cả các dòng!')
            if not d.imported_quantity or d.imported_quantity <= 0:
                raise ValidationError('Số lượng nhập phải lớn hơn 0!')
        for d in model.grn_details:
            d.goods.stock_quantity = (d.goods.stock_quantity or 0) + d.imported_quantity
        model.staff_id = current_user.id


class AddStaffView(AdminBaseView):
    """Quản lý nhân viên: xem danh sách, tìm kiếm, thêm, sửa, xóa (chỉ Manager)."""

    @expose('/', methods=['GET', 'POST'])
    def index(self):
        if request.method == 'POST':
            name = request.form.get('name', '').strip()
            username = request.form.get('username', '').strip()
            password = request.form.get('password', '')
            confirm = request.form.get('confirm', '')
            role = request.form.get('role', '')

            if not password or not confirm or password != confirm:
                flash('Mật khẩu không khớp!', 'danger')
            elif dao.check_existing_username(username):
                flash(f'Username "{username}" đã tồn tại!', 'danger')
            else:
                try:
                    dao.add_staff(
                        name=name,
                        username=username,
                        password=password,
                        role=role,
                        avatar=request.files.get('avatar'),
                    )
                    flash('Thêm nhân viên thành công!', 'success')
                    return redirect(url_for('.index'))
                except ValueError as ex:
                    flash(str(ex), 'danger')
                except Exception as ex:
                    flash('Thêm nhân viên thất bại do: ' + str(ex), 'danger')

        kw = request.args.get('kw', '').strip()
        role_filter = request.args.get('role', '').strip()
        edit_id = request.args.get('edit')
        editing_staff = dao.get_staff_by_id(edit_id) if edit_id else None

        return self.render(
            'admin/add_staff.html',
            staffs=dao.load_staff(kw=kw or None, role=role_filter or None),
            roles=Role,
            kw=kw,
            role_filter=role_filter,
            editing_staff=editing_staff,
        )

    @expose('/edit/<int:staff_id>', methods=['POST'])
    def edit(self, staff_id):
        name = request.form.get('name', '').strip()
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        confirm = request.form.get('confirm', '')
        role = request.form.get('role', '')

        if password or confirm:
            if password != confirm:
                flash('Mật khẩu xác nhận không khớp!', 'danger')
                return redirect(url_for('.index', edit=staff_id))

        try:
            dao.update_staff(
                staff_id=staff_id,
                name=name,
                username=username,
                role=role,
                password=password or None,
                avatar=request.files.get('avatar'),
            )
            flash('Cập nhật nhân viên thành công!', 'success')
            return redirect(url_for('.index'))
        except (LookupError, ValueError) as ex:
            flash(str(ex), 'danger')
            return redirect(url_for('.index', edit=staff_id))
        except Exception as ex:
            flash('Cập nhật nhân viên thất bại do: ' + str(ex), 'danger')
            return redirect(url_for('.index', edit=staff_id))


class StatsView(AdminBaseView):
    @expose('/')
    def index(self):
        tab = request.args.get('tab', 'dish')
        if tab not in ('dish', 'time'):
            tab = 'dish'

        kw = request.args.get('kw', '').strip()
        time_unit = request.args.get('time', 'month')
        if time_unit not in ('day', 'month', 'year'):
            time_unit = 'month'
        year = request.args.get('year', '').strip()

        if tab == 'time':
            sort_by = request.args.get('sort', 'time')
            if sort_by not in ('time', 'revenue'):
                sort_by = 'time'
            order = request.args.get('order', 'asc')
            if order not in ('asc', 'desc'):
                order = 'asc'
        else:
            sort_by = request.args.get('sort', 'revenue')
            if sort_by not in ('id', 'quantity', 'revenue'):
                sort_by = 'revenue'
            order = request.args.get('order', 'desc')
            if order not in ('asc', 'desc'):
                order = 'desc'

        revenue_by_dishes = (
            dao.stats_revenue_by_dishes(kw=kw or None, sort_by=sort_by, order=order)
            if tab == 'dish'
            else []
        )
        revenue_by_time = (
            dao.stats_revenue_by_time(
                time=time_unit,
                year=year or None,
                sort_by=sort_by,
                order=order,
            )
            if tab == 'time'
            else []
        )

        return self.render(
            'admin/stats.html',
            tab=tab,
            kw=kw,
            time_unit=time_unit,
            year=year,
            sort_by=sort_by,
            order=order,
            revenue_by_dishes=revenue_by_dishes,
            revenue_by_time=revenue_by_time,
        )

class LogoutView(BaseView):
    def is_accessible(self):
        return current_user.is_authenticated

    @expose('/')
    def index(self):
        logout_user()
        return redirect('/login')


# ModelView (view có DB)
admin.add_view(FoodView(Food, db.session, name='Món ăn', category='Thực đơn'))
admin.add_view(DrinkView(Drink, db.session, name='Đồ uống', category='Thực đơn'))
admin.add_view(AdminModelView(DrinkCategory, db.session, name='Loại đồ uống', category='Thực đơn'))
admin.add_view(AdminModelView(DrinkRecipe, db.session, name='Công thức', category='Thực đơn'))
admin.add_view(GoodsView(Goods, db.session, name='Tồn kho', category='Kho'))
admin.add_view(GRNView(GoodsReceiptNote, db.session, name='Phiếu nhập hàng', category='Kho'))
admin.add_view(PolicyView(Policy, db.session))
# BaseView (view thường)
admin.add_view(AddStaffView(name='Thêm nhân viên', endpoint='add-staff'))
admin.add_view(StatsView(name='Thống kê - Báo cáo', endpoint='stats'))
admin.add_view(LogoutView(name='Đăng xuất', endpoint='logout'))
