from flask import flash, redirect, render_template, request
from flask_login import login_user, logout_user

from eapp import app, dao
from eapp.decorators import home_url


@app.route('/login')
def login_view():
    return render_template('login.html')


@app.route('/login', methods=['POST'])
def login_process():
    username = request.form.get('username')
    password = request.form.get('password')

    user = dao.authenticate(username=username, password=password)

    if not user:
        flash('Tên đăng nhập hoặc mật khẩu không hợp lệ!', 'danger')
        return redirect('/login')

    login_user(user=user)

    next_url = request.args.get('next')
    # chỉ cho chuyển hướng trong site, tránh nhảy sang web lạ
    if next_url and next_url.startswith('/') and not next_url.startswith('//'):
        return redirect(next_url)

    return redirect(home_url(user))


@app.route('/register')
def register_view():
    return render_template('register.html')


@app.route('/register', methods=['POST'])
def register_process():
    """Trang đăng ký công khai — chỉ tạo tài khoản Khách hàng.
    Tạo tài khoản nhân viên do Manager thực hiện riêng ở /admin/add-staff."""
    username = request.form.get('username', '').strip()
    name = request.form.get('name', '').strip()
    password = request.form.get('password', '').strip()
    confirm = request.form.get('confirm', '').strip()
    address = request.form.get('address', '').strip()
    phone = request.form.get('phone', '').strip()

    if not username or not name or not password or not phone:
        flash('Vui lòng nhập đầy đủ họ tên, tên đăng nhập, mật khẩu và số điện thoại!', 'danger')
    elif not confirm or password != confirm:
        flash('Mật khẩu không khớp!', 'danger')
    elif dao.check_existing_username(username):
        flash(f'Username "{username}" đã tồn tại!', 'danger')
    elif dao.check_existing_phone(phone):
        flash(f'Số điện thoại "{phone}" đã được đăng ký!', 'danger')
    else:
        try:
            dao.add_customer(
                username=username,
                name=name,
                password=password,
                address=address,
                phone=phone,
            )
            return redirect('/login')
        except Exception as ex:
            flash('Đăng ký thất bại do: ' + str(ex), 'danger')

    return render_template('register.html')


@app.route('/logout')
def logout_view():
    logout_user()
    return redirect('/login')