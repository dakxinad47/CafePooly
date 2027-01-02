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


class WarehouseModelView(AdminModelView):  # quản lý và nhân viên kho cùng dùng
    allowed_roles = (Role.MANAGER, Role.WAREHOUSE_STAFF)


class AdminBaseView(RoleMixin, BaseView):
    pass


class DishView(AdminModelView):
    column_searchable_list = ['name']
    column_filters = ['name', 'price']
    column_editable_list = ['available']
    can_delete = False
    can_export = True
    edit_modal = True
    page_size = 10
    form_excluded_columns = ['type', 'invoice_details']  # type do Food/Drink tự gán
    form_overrides = {'price': FloatField}  # cột Float có thể không tự hiện trong form


class FoodView(DishView):
    column_list = ['id', 'name', 'goods', 'price', 'available']


class DrinkView(DishView):
    column_list = ['id', 'name', 'drink_category', 'price', 'available']


class GoodsView(AdminBaseView):
    """Cập nhật tồn kho hàng loạt + cảnh báo nguyên liệu sắp hết (Sequence 3)."""
    allowed_roles = (Role.MANAGER, Role.WAREHOUSE_STAFF)

    @expose('/', methods=['GET', 'POST'])
    def index(self):
        if request.method == 'POST':
            stock_map = {}
            for key, value in request.form.items():
                if key.startswith('stock_'):
                    stock_map[key.replace('stock_', '', 1)] = value

            try:
                updated, low_items = dao.update_goods_stock(stock_map)
                flash(f'Đã cập nhật tồn kho ({updated} nguyên liệu thay đổi).', 'success')
                if low_items:
                    flash('Cảnh báo sắp hết hàng: ' + ', '.join(low_items), 'warning')
                return redirect(
                    url_for('.index', kw=request.args.get('kw', ''), status=request.args.get('status', 'all')))
            except (LookupError, ValueError) as ex:
                flash(str(ex), 'danger')
            except Exception as ex:
                flash('Cập nhật tồn kho thất bại do: ' + str(ex), 'danger')

        kw = request.args.get('kw', '').strip()
        status = request.args.get('status', 'all')
        if status not in ('all', 'low', 'out'):
            status = 'all'

        all_goods = dao.filter_goods()
        low_count = sum(1 for g in all_goods if g.stock_quantity < dao.LOW_STOCK_THRESHOLD)
        out_count = sum(1 for g in all_goods if g.stock_quantity <= 0)

        return self.render(
            'admin/goods.html',
            goods_list=dao.filter_goods(kw=kw or None, status=status),
            kw=kw,
            status=status,
            threshold=dao.LOW_STOCK_THRESHOLD,
            low_count=low_count,
            out_count=out_count,
            is_manager=has_role(Role.MANAGER),
        )

    @expose('/add', methods=['POST'])
    def add(self):
        if not has_role(Role.MANAGER):
            flash('Chỉ Quản lý mới được thêm nguyên liệu mới!', 'danger')
            return redirect(url_for('.index'))

        try:
            dao.add_goods(
                name=request.form.get('name'),
                unit=request.form.get('unit'),
                price=request.form.get('price') or 0,
                stock_quantity=request.form.get('stock_quantity') or 0,
            )
            flash('Thêm nguyên liệu mới thành công!', 'success')
        except ValueError as ex:
            flash(str(ex), 'danger')
        except Exception as ex:
            flash('Thêm nguyên liệu thất bại do: ' + str(ex), 'danger')

        return redirect(url_for('.index'))


class PolicyView(AdminModelView):
    form_overrides = {'service_fee': FloatField}

    def on_model_change(self, form, model, is_created):
        if model.service_fee is None or model.service_fee < 0:
            raise ValidationError('Phí phục vụ không được âm!')
        if not model.max_quantity or model.max_quantity < 1:
            raise ValidationError('Số lượng tối đa phải lớn hơn 0!')


class GRNView(AdminBaseView):
    """Ghi nhận phiếu nhập hàng đúng biểu mẫu UC04."""
    allowed_roles = (Role.MANAGER, Role.WAREHOUSE_STAFF)

    @expose('/', methods=['GET', 'POST'])
    def index(self):
        if request.method == 'POST':
            receipt_date_str = request.form.get('date', '').strip()
            goods_ids = request.form.getlist('goods_id[]')
            quantities = request.form.getlist('imported_quantity[]')
            items = list(zip(goods_ids, quantities))

            try:
                grn = dao.create_grn(receipt_date_str, items, current_user.id)
                flash(f'Ghi nhận phiếu nhập #{grn.id} thành công!', 'success')
                return redirect(url_for('.index'))
            except (LookupError, ValueError) as ex:
                flash(str(ex), 'danger')
            except Exception as ex:
                flash('Lưu phiếu nhập thất bại do: ' + str(ex), 'danger')

        return self.render(
            'admin/grn.html',
            goods_list=dao.load_goods(),
            grns=dao.load_grns(),
            today=date.today().isoformat(),
        )


class AddStaffView(AdminBaseView):
    """Quản lý nhân viên: xem danh sách, tìm kiếm, thêm, sửa(chỉ Manager)."""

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
        month = request.args.get('month', '').strip()
        year = request.args.get('year', '').strip()

        if tab == 'time':
            sort_by = request.args.get('sort', 'time')
            if sort_by not in ('time', 'revenue'):
                sort_by = 'time'
            order = request.args.get('order', 'asc')
            if order not in ('asc', 'desc'):
                order = 'asc'
        else:
            sort_by = request.args.get('sort', 'quantity')
            if sort_by not in ('id', 'quantity', 'revenue'):
                sort_by = 'quantity'
            order = request.args.get('order', 'desc')
            if order not in ('asc', 'desc'):
                order = 'desc'

        revenue_by_dishes = (
            dao.stats_revenue_by_dishes(
                kw=kw or None,
                sort_by=sort_by,
                order=order,
                month=month or None,
                year=year or None,
            )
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
        total_qty_all = sum((r[2] or 0) for r in revenue_by_dishes)

        return self.render(
            'admin/stats.html',
            tab=tab,
            kw=kw,
            time_unit=time_unit,
            month=month,
            year=year,
            sort_by=sort_by,
            order=order,
            revenue_by_dishes=revenue_by_dishes,
            revenue_by_time=revenue_by_time,
            total_qty_all=total_qty_all,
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
admin.add_view(GoodsView(name='Tồn kho', category='Kho', endpoint='goods'))
admin.add_view(GRNView(name='Phiếu nhập hàng', category='Kho', endpoint='goodsreceiptnote'))
admin.add_view(PolicyView(Policy, db.session))
# BaseView (view thường)
admin.add_view(AddStaffView(name='Nhân viên', endpoint='add-staff'))
admin.add_view(StatsView(name='Thống kê - Báo cáo', endpoint='stats'))
admin.add_view(LogoutView(name='Đăng xuất', endpoint='logout'))
