# Từ điển ngữ pháp Python / Flask / SQLAlchemy — Dự án CafePooly

Tài liệu này gom **mọi cú pháp Python, Flask, SQLAlchemy, Flask-Login, Flask-Admin và WTForms** xuất hiện trong thư mục gốc (`import_excel.py`) và `eapp/` (tổng 21 file `.py`), sắp xếp **theo khái niệm cú pháp** (không theo thứ tự file) để bạn tra cứu và hiểu rõ *tại sao code viết như vậy*.

> Lưu ý: trong trích dẫn của `eapp/__init__.py`, các giá trị nhạy cảm (khóa bí mật, mật khẩu DB, khóa API Cloudinary) được thay bằng thẻ `<...>` để đảm bảo an toàn khi lưu tài liệu trong repo; cú pháp Python được giữ nguyên hoàn toàn.

---

## Mục lục cú pháp tra cứu nhanh

| # | Nhóm cú pháp | Ví dụ ngắn | File xuất hiện tiêu biểu |
|---|---|---|---|
| 1 | [Import & tổ chức module/package](#1-import--tổ-chức-modulepackage) | `from eapp import app, db`, `# noqa: F401` | `eapp/index.py`, `eapp/dao/__init__.py`, `import_excel.py` |
| 2 | [Class, kế thừa & phương thức đặc biệt](#2-class-kế-thừa--phương-thức-đặc-biệt-dunder) | `class Staff(BaseModel, UserMixin, User):`, `__str__` | `eapp/models.py`, `eapp/admin.py` |
| 3 | [SQLAlchemy: Column, ForeignKey, relationship](#3-sqlalchemy-cột-khóa-ngoại-và-quan-hệ) | `Column(Integer, primary_key=True)`, `backref` | `eapp/models.py` |
| 4 | [SQLAlchemy: Single & Joined Table Inheritance](#4-sqlalchemy-kế-thừa-bảng-single--joined-table-inheritance) | `__mapper_args__`, `polymorphic_on`, `polymorphic_identity` | `eapp/models.py` |
| 5 | [SQLAlchemy: Truy vấn ORM & ghi dữ liệu](#5-sqlalchemy-truy-vấn-orm-và-ghi-dữ-liệu) | `.filter()`, `.in_()`, `outerjoin`, `db.session.get()` | `eapp/dao/*.py`, `import_excel.py` |
| 6 | [Decorator (`@tên_hàm`) & `functools.wraps`](#6-decorator-tên_hàm-và-functoolswraps) | `@role_required(...)`, `@handle_api_errors`, `@wraps(f)` | `eapp/decorators.py`, `eapp/routes/*.py`, `eapp/blueprints/*.py`, `eapp/admin.py` |
| 7 | [Flask Routing, Blueprint, Request/Response & Session](#7-flask-routing-blueprint-requestresponse-và-session) | `Blueprint`, `url_for('.index')`, `session['cart']` | `eapp/__init__.py`, `eapp/index.py`, `eapp/routes/*.py`, `eapp/blueprints/*.py` |
| 8 | [Flask-Login (quản lý đăng nhập)](#8-flask-login-quản-lý-đăng-nhập) | `UserMixin`, `@login.user_loader`, `_get_current_object()` | `eapp/models.py`, `eapp/index.py`, `eapp/decorators.py`, `eapp/routes/auth.py` |
| 9 | [Flask-Admin & WTForms](#9-flask-admin-và-wtforms) | `ModelView`, `BaseView`, `on_model_change`, `ValidationError` | `eapp/admin.py` |
| 10 | [Xử lý ngoại lệ (`try/except`, `raise`, `assert`)](#10-xử-lý-ngoại-lệ-tryexcept-raise-và-assert) | `except (TypeError, ValueError):`, `raise LookupError(...)` | `eapp/dao/*.py`, `eapp/decorators.py`, `eapp/admin.py`, `import_excel.py` |
| 11 | [Context Manager (`with ...`, `@contextmanager`, `yield`)](#11-context-manager-with--contextmanager-và-yield) | `with transaction():`, `with app.app_context():` | `eapp/dao/base.py`, `eapp/index.py`, `eapp/models.py`, `import_excel.py` |
| 12 | [Enum (`PyEnum`, `IntEnum`)](#12-enum-pyenum-và-intenum) | `class Role(PyEnum):`, `Role[role.strip()]` | `eapp/models.py`, `eapp/dao/user.py` |
| 13 | [Comprehension, Generator Expression & toán tử ba ngôi](#13-comprehension-generator-expression-và-toán-tử-ba-ngôi) | `{n: DrinkCategory(name=n) for (n,) in ...}`, `a if c else b` | `import_excel.py`, `eapp/admin.py`, `eapp/routes/cart.py`, `eapp/dao/stats.py` |
| 14 | [Hàm, `*args`/`**kwargs`, unpacking & docstring](#14-hàm-tham-số-đặc-biệt-unpacking-và-docstring) | `def role_required(*roles):`, `loai, ma = ...` | `eapp/decorators.py`, `eapp/admin.py`, `eapp/models.py`, `import_excel.py` |
| 15 | [Hàm dựng sẵn & thư viện chuẩn](#15-hàm-dựng-sẵn-built-ins-và-thư-viện-chuẩn) | `isinstance()`, `getattr()`, `hashlib.md5`, `math.isfinite` | Nhiều file |
| 16 | [f-string, format số & toán tử logic rút gọn](#16-f-string-format-số-và-toán-tử-logic-rút-gọn) | `f"{invoice.total:,.0f}"`, `data or {}` | `eapp/dao/*.py`, `eapp/routes/*.py`, `eapp/blueprints/*.py` |
| 17 | [Ghi chú nhỏ về tính nhất quán phát hiện khi đọc code](#17-ghi-chú-nhỏ-phát-hiện-khi-rà-cú-pháp) | `bool` là lớp con `int`, `<` vs `<=` | `eapp/dao/invoice.py`, `eapp/dao/base.py`, `eapp/admin.py` |

---

## 1. Import & tổ chức module/package

### 1.1. `import tên_module` vs `from module import tên_đối_tượng`

*Nguồn: `eapp/dao/base.py` (dòng 1–6), `eapp/dao/user.py` (dòng 1–14)*

```python
from contextlib import contextmanager
from datetime import date
import hashlib

from eapp import db
from eapp.models import Goods, GoodsReceiptNote, GRNDetails, Policy
```

```python
import cloudinary.uploader
from flask_login import current_user
```

**Giải thích từng phần:**
- `import hashlib`: nạp nguyên module; khi dùng phải viết kèm tiền tố `hashlib.md5(...)`.
- `import cloudinary.uploader`: nạp submodule `uploader` bên trong package `cloudinary`; khi gọi viết `cloudinary.uploader.upload(...)`.
- `from datetime import date`: chỉ lấy lớp `date` ra dùng trực tiếp (`date.today()`), không cần viết `datetime.date.today()`.
- Nhiều tên import dài có thể bọc trong dấu ngoặc tròn `(...)` (ví dụ `eapp/models.py` import trong `eapp/dao/user.py` dòng 6–14 hoặc `import_excel.py` dòng 5–25) — đây là cách chuẩn PEP 8 thay vì dùng dấu `\`.

**Cơ chế & lý do dùng:**
- Python lưu mọi module đã import vào bộ nhớ `sys.modules` nên dù nhiều file cùng `from eapp import db`, thực thể `db` vẫn là **một đối tượng duy nhất** (singleton).
- Thứ tự import chuẩn: thư viện chuẩn Python (`contextlib`, `datetime`, `hashlib`) → thư viện ngoài (`flask`, `cloudinary`) → module nội bộ (`eapp`, `eapp.models`). Nhờ vậy người đọc nhìn phát biết ngay phụ thuộc đến từ đâu.

### 1.2. Đổi tên khi import (`as`)

*Nguồn: `eapp/models.py` (dòng 2–3)*

```python
from sqlalchemy import Column, ForeignKey, Integer, Float, String, Boolean, Enum, Date
from enum import Enum as PyEnum, IntEnum
```

**Giải thích:**
- SQLAlchemy có lớp `Enum` (đại diện cho kiểu cột ENUM trong SQL), còn thư viện chuẩn `enum` của Python cũng có lớp tên `Enum`.
- Nếu viết `from enum import Enum` ngay dưới `from sqlalchemy import Enum`, cái sau sẽ **ghi đè** cái trước, làm mất `Enum` của SQLAlchemy.
- `as PyEnum` tạo bí danh cục bộ trong file này: `Column(Enum(Role))` dùng `Enum` của SQLAlchemy, còn `class Role(PyEnum):` dùng `Enum` của Python.

### 1.3. `__init__.py` làm "cửa ngõ" (facade / re-export)

*Nguồn: `eapp/dao/__init__.py` (dòng 1–24), đối chiếu `eapp/blueprints/__init__.py` (rỗng) và `eapp/routes/__init__.py` (rỗng)*

```python
from eapp.dao.base import (
    LOW_STOCK_THRESHOLD,
    SYSTEM_ERROR_MSG,
    add_goods,
    create_grn,
    filter_goods,
    get_max_quantity,
    get_policy,
    get_service_fee,
    hash_password,
    load_goods,
    load_grns,
    transaction,
    update_goods_stock,
)
from eapp.dao.dish import (
    count_dish,
    filter_dish,
    get_dish_by_id,
    load_available_dishes,
    load_category,
    load_dish,
    load_featured_dishes,
)
```

**Cơ chế hoạt động:**
- Trong Python, một thư mục có file `__init__.py` được xem là một **package**.
- `eapp/blueprints/__init__.py` và `eapp/routes/__init__.py` để trống chỉ nhằm đánh dấu package.
- `eapp/dao/__init__.py` chủ động import lại tất cả hàm và hằng số từ `base.py`, `dish.py`, `invoice.py`, `stats.py`, `user.py` để gắn lên không gian tên `eapp.dao`.

**Vì sao dùng cách này?**
- Ban đầu dự án có thể để toàn bộ truy vấn trong 1 file `dao.py`. Khi tách thành 5 file con theo nghiệp vụ, việc re-export trong `dao/__init__.py` giúp mọi nơi khác vẫn chỉ cần `from eapp import dao` rồi gọi `dao.load_dish(...)`, `dao.add_staff(...)`, `dao.LOW_STOCK_THRESHOLD` mà **không phải sửa import ở routes/blueprints/admin**.
- Lưu ý: nếu quên liệt kê một hàm trong `dao/__init__.py`, gọi `dao.ten_ham` sẽ báo `AttributeError: module 'eapp.dao' has no attribute 'ten_ham'`.

### 1.4. Import có hiệu ứng phụ (side-effect import) và `# noqa: F401`

*Nguồn: `eapp/index.py` (dòng 3–8)*

```python
from eapp import admin, app, dao, login, utils  # noqa: F401
from eapp.blueprints.cashier import cashier_bp
from eapp.blueprints.service import service_bp
from eapp.decorators import home_url
from eapp.models import get_user_by_id
from eapp.routes import auth, cart, orders, shop  # noqa: F401
```

**Giải thích từng phần:**
- Khi Python chạy `from eapp.routes import auth, cart, orders, shop`, toàn bộ code ở mức top-level bên trong `auth.py`, `cart.py`, `orders.py`, `shop.py` sẽ được thực thi. Nhờ đó các decorator `@app.route(...)` mới chạy và đăng ký URL vào `app`.
- Tương tự, import `admin` khiến `eapp/admin.py` chạy lệnh `admin = Admin(...)` và `admin.add_view(...)`.
- Không có dòng code nào phía sau trong `index.py` gọi trực tiếp biến `auth`, `cart`, `orders`, `shop` hay `admin`, nên công cụ kiểm tra code (linter như flake8/Ruff) sẽ cảnh báo lỗi `F401: imported but unused`.
- Chú thích `# noqa: F401` ("no quality assurance") bảo linter bỏ qua cảnh báo đó vì việc import này là **cố ý**! Nếu xóa dòng này, ứng dụng vẫn khởi động nhưng toàn bộ route `/login`, `/menu`, `/cart`, `/my-orders`, `/admin` sẽ trả lỗi 404.

---

## 2. Class, kế thừa & phương thức đặc biệt (dunder)

### 2.1. Định nghĩa class, kế thừa đơn và đa kế thừa

*Nguồn: `eapp/models.py` (dòng 12–26, 46–69, 86–97), `eapp/admin.py` (dòng 18–52)*

```python
class BaseModel(db.Model):
    """Lớp cha của mọi bảng: khóa chính int tự tăng."""
    __abstract__ = True
    id = Column(Integer, primary_key=True, autoincrement=True)


class User:
    """
    <<interface>> User — không map vào bảng DB. ...
    """
    pass
```

```python
class Staff(BaseModel, UserMixin, User):
    __tablename__ = 'staff'
    ...
```

```python
class MyAdminIndexView(RoleMixin, AdminIndexView):
    allowed_roles = (Role.MANAGER, Role.WAREHOUSE_STAFF)
```

**Giải thích từng phần:**
- `class Staff(BaseModel, UserMixin, User):` là **đa kế thừa** (multiple inheritance): `Staff` thừa hưởng từ 3 lớp cha:
  1. `BaseModel`: cung cấp ánh xạ bảng SQLAlchemy (`db.Model`) và cột `id` khóa chính tự tăng.
  2. `UserMixin`: cung cấp sẵn các thuộc tính/phương thức mà Flask-Login đòi hỏi (`is_authenticated`, `is_active`, `is_anonymous`, `get_id()`).
  3. `User`: lớp giao diện rỗng (`pass`) để khớp với thiết kế hướng đối tượng (UML class diagram), thể hiện cả `Staff` và `Customer` đều là người dùng hệ thống.
- `__abstract__ = True` trong `BaseModel` bảo SQLAlchemy **không tạo bảng tên `base_model`** trong MySQL; các cột của nó chỉ được chép sang các bảng con kế thừa nó.
- `class MyAdminIndexView(RoleMixin, AdminIndexView):` dùng **Mixin pattern**: đặt `RoleMixin` **trước** `AdminIndexView`. Theo thứ tự tìm phương thức (MRO — Method Resolution Order) từ trái sang phải của Python, khi Flask-Admin gọi `self.is_accessible()`, Python lấy bản của `RoleMixin` thay vì bản mặc định (luôn trả `True`) của `AdminIndexView`.

### 2.2. Ghi chú về `super()`

Dự án CafePooly **không sử dụng `super()`** ở bất kỳ file `.py` nào, vì các lớp con (`Food`, `Drink`, `OfflineInvoice`, `OnlineInvoice`, `Cashier`, `ServiceStaff`, `WarehouseStaff`, `Manager`, các view con của `RoleMixin`) đều không ghi đè `__init__` hoặc phương thức cha cần gọi ngược lên bản gốc.

### 2.3. Phương thức thường (`self`) và phương thức đặc biệt (`__str__`)

*Nguồn: `eapp/models.py` (dòng 63–67, 255–262, 273–274)*

```python
    def get_id(self):  # tránh trùng id với Customer khi đăng nhập
        return f"staff:{self.id}"

    def __str__(self):
        return f"{self.id} - {self.name}"
```

```python
    def calculate_total(self, service_fee=0):
        subtotal = sum(ct.total for ct in self.invoice_details)
        fee = subtotal * (service_fee or 0) / 100
        self.total = subtotal + fee
        return self.total

    def __str__(self):
        return str(self.id)
```

```python
    def calculate_change(self, cash_received):
        return cash_received - self.total
```

**Giải thích từng phần:**
- `self` là tham chiếu tới chính đối tượng (bản ghi) đang gọi phương thức. Khi gọi `invoice.calculate_total(service_fee=5)`, Python tự truyền `invoice` vào `self`.
- `__str__(self)` là phương thức đặc biệt ("dunder" = double underscore) quyết định chuỗi hiển thị khi đối tượng bị ép sang `str(...)`, in ra màn hình, hoặc hiển thị trong ô dropdown / bảng của Flask-Admin (ví dụ khi chọn `Goods` lúc sửa `Food`, Flask-Admin gọi `Goods.__str__()` để hiện tên nguyên liệu thay vì `<Goods object at 0x...>`).
- `get_id(self)` ghi đè phương thức cùng tên của `UserMixin` để trả `'staff:1'` hoặc `'customer:1'` (chi tiết ở mục 8).

### 2.4. `if __name__ == '__main__':`

*Nguồn: `eapp/index.py` (dòng 30–32), `eapp/models.py` (dòng 301–303)*

```python
if __name__ == '__main__':
    with app.app_context():
        app.run(debug=True)
```

```python
if __name__ == '__main__':
    with app.app_context():
        db.create_all()
```

**Cơ chế hoạt động:**
- Mỗi file Python có biến đặc biệt `__name__`. Nếu bạn **chạy trực tiếp** file đó (vd: `python eapp/index.py`), Python gán `__name__ == '__main__'`. Nếu file đó bị file khác `import`, `__name__` sẽ là tên module (`'eapp.index'`, `'eapp.models'`).
- Vì sao cần? Để khi `dao/user.py` import `eapp.models`, câu lệnh `db.create_all()` không tự chạy ngoài ý muốn. Chỉ khi chủ động chạy `python eapp/models.py` nó mới tạo bảng.

---

## 3. SQLAlchemy: cột, khóa ngoại và quan hệ

### 3.1. `Column(...)` và các tham số ràng buộc

*Nguồn: `eapp/models.py` (dòng 49–53, 196–200, 217, 241–244)*

```python
    username = Column(String(50), nullable=False, unique=True)
    name = Column(String(100), nullable=False)
    password = Column(String(100), nullable=False)
    avatar = Column(String(500), default="https://res.cloudinary.com/zezjptui/image/upload/v1796902307/main-sample.png")
    role = Column(Enum(Role), nullable=False, default=Role.SERVICE_STAFF)
```

```python
    date = Column(Date, default=date.today)
```

**Giải thích từng phần:**
- `Column(kiểu_dữ_liệu, ...)`: khai báo một cột trong bảng MySQL tương ứng với 1 thuộc tính Python trên model.
  - `String(50)` → `VARCHAR(50)`, `Integer` → `INT`, `Float` → `FLOAT`, `Boolean` → `TINYINT(1)`/`BOOL`, `Date` → `DATE`, `Enum(Role)` → `ENUM(...)`.
  - `primary_key=True, autoincrement=True`: khóa chính tự tăng.
  - `nullable=False`: ràng buộc `NOT NULL` (bắt buộc có giá trị).
  - `unique=True`: ràng buộc `UNIQUE` (không được trùng giữa 2 dòng).
  - `default=...`: giá trị mặc định khi tạo đối tượng mới mà không truyền.
- **Chi tiết rất hay bị hỏi vấn đáp**: vì sao viết `default=date.today` mà **không** có ngoặc `()`?
  - Nếu viết `date.today()`, Python sẽ gọi hàm **ngay lúc khởi động app** và cố định mãi mãi ngày hôm đó dù server chạy sang ngày hôm sau.
  - Truyền **tên hàm** `date.today` (callable) bảo SQLAlchemy mỗi lần `INSERT` một dòng mới thì tự gọi `date.today()` tại đúng thời điểm đó!

### 3.2. `ForeignKey` và `relationship` (`backref`, `lazy`, `uselist`)

*Nguồn: `eapp/models.py` (dòng 55–56, 174–180, 193–204, 219–220)*

```python
    offline_invoices = relationship("OfflineInvoice", backref="staff", lazy=True)
    goods_receipt_notes = relationship("GoodsReceiptNote", backref="staff", lazy=True)
```

```python
    goods = relationship(...)  # ở bảng con dùng ForeignKey
```

```python
class Goods(BaseModel):
    __tablename__ = 'goods'
    ...
    food = relationship("Food", backref="goods", uselist=False, lazy=True)
    grn_details = relationship("GRNDetails", backref="goods", lazy=True)
    drink_recipes = relationship("DrinkRecipe", backref="goods", lazy=True)
```

```python
    staff_id = Column(Integer, ForeignKey('staff.id'), nullable=False)
    grn_details = relationship("GRNDetails", backref="goods_receipt_note", lazy=True)
```

**Phân biệt `ForeignKey` và `relationship`:**
- `ForeignKey('staff.id')`: **tạo cột khóa ngoại thật trong MySQL** (`staff_id` trỏ tới cột `id` của bảng `staff`). Lưu ý chuỗi `'staff.id'` dùng **tên bảng DB** (`__tablename__`), không phải tên class (`Staff`).
- `relationship("GRNDetails", ...)`: **không tạo cột trong DB**; đây là thuộc tính ở tầng Python ORM để bạn truy cập đối tượng liên quan dễ dàng (vd `p.grn_details` trả danh sách dòng chi tiết phiếu nhập). Chuỗi `"GRNDetails"` dùng **tên class Python**.
- `backref="goods_receipt_note"`: tự động tạo thuộc tính ngược lại bên `GRNDetails` — nhờ đó viết được `GRNDetails(goods_receipt_note=grn, goods=goods, ...)` mà không cần tự khai báo `relationship` lần thứ hai ở class kia.
- `lazy=True` (tức `'select'`): SQLAlchemy chỉ chạy câu `SELECT` tải các dòng con khi code thật sự truy cập tới thuộc tính đó (vd `o.invoice_details`).
- `uselist=False` trên `Goods.food`: biến quan hệ 1–nhiều mặc định thành **1–1**. `goods.food` trả về 1 đối tượng `Food` (hoặc `None`) thay vì một list `[Food]`. Khớp với `unique=True` trên `Food.goods_id` (dòng 173).

---

## 4. SQLAlchemy: kế thừa bảng (Single & Joined Table Inheritance)

Dự án dùng **cả hai** chiến lược kế thừa ORM của SQLAlchemy trong cùng `eapp/models.py`!

### 4.1. Single Table Inheritance (1 bảng dùng chung) — `Staff`

*Nguồn: `eapp/models.py` (dòng 46–83)*

```python
class Staff(BaseModel, UserMixin, User):
    __tablename__ = 'staff'
    ...
    role = Column(Enum(Role), nullable=False, default=Role.SERVICE_STAFF)
    ...
    __mapper_args__ = {
        'polymorphic_on': role,
        'polymorphic_identity': None,  # Staff là lớp trừu tượng, chỉ các lớp con được tạo thực tế
    }
    ...

class Cashier(Staff):
    __mapper_args__ = {'polymorphic_identity': Role.CASHIER}

class ServiceStaff(Staff):
    __mapper_args__ = {'polymorphic_identity': Role.SERVICE_STAFF}

class WarehouseStaff(Staff):
    __mapper_args__ = {'polymorphic_identity': Role.WAREHOUSE_STAFF}

class Manager(Staff):
    __mapper_args__ = {'polymorphic_identity': Role.MANAGER}
```

**Cơ chế & lý do chọn:**
- 4 lớp con **không** khai báo `__tablename__`, nên tất cả lưu chung trong **một bảng `staff`**.
- `'polymorphic_on': role` chỉ định cột `role` làm "nhãn phân loại".
- Khi tạo `Cashier(...)`, SQLAlchemy tự điền `role = Role.CASHIER`. Khi query `Staff.query.first()` gặp dòng có `role = Role.MANAGER`, SQLAlchemy tự trả về đúng **instance kiểu `Manager`**, nên `isinstance(user, Cashier)` trong `dao/invoice.py` hoạt động chính xác!
- **Vì sao chọn Single Table ở đây?** Vì cả 4 vai trò nhân viên có **đúng cùng một bộ cột** (`username`, `name`, `password`, `avatar`, `role`), không có cột riêng → gộp 1 bảng giúp khỏi `JOIN` thừa khi đăng nhập.

### 4.2. Joined Table Inheritance (tách bảng cha–con) — `Dish` và `Invoice`

*Nguồn: `eapp/models.py` (dòng 150–183, 233–285)*

```python
class Dish(BaseModel):
    __tablename__ = 'dish'
    ...
    type = Column(String(20), nullable=False)
    ...
    __mapper_args__ = {
        'polymorphic_on': type,
        'polymorphic_abstract': True,  # Dish là lớp trừu tượng, chỉ Food/Drink được tạo thực tế
    }

class Food(Dish):
    __tablename__ = 'food'
    id = Column(Integer, ForeignKey('dish.id'), primary_key=True)  # bảng riêng, join qua id
    goods_id = Column(Integer, ForeignKey('goods.id'), unique=True, nullable=False)
    __mapper_args__ = {'polymorphic_identity': 'food'}

class Drink(Dish):
    __tablename__ = 'drink'
    id = Column(Integer, ForeignKey('dish.id'), primary_key=True)
    drink_category_id = Column(Integer, ForeignKey('drink_category.id'), nullable=False)
    recipes = relationship("DrinkRecipe", backref="drink", lazy=True)
    __mapper_args__ = {'polymorphic_identity': 'drink'}
```

```python
class Invoice(BaseModel):
    __tablename__ = 'invoice'
    paid = Column(Boolean, default=False)
    date = Column(Date, default=date.today)
    total = Column(Float, default=0)
    type = Column(Integer, nullable=False)
    ...
    __mapper_args__ = {
        'polymorphic_on': type,
        'polymorphic_identity': None,
    }

class OfflineInvoice(Invoice):
    __tablename__ = 'offline_invoice'
    __mapper_args__ = {'polymorphic_identity': InvoiceType.OFFLINE}
    id = Column(Integer, ForeignKey('invoice.id'), primary_key=True)
    staff_id = Column(Integer, ForeignKey('staff.id'), nullable=False)

class OnlineInvoice(Invoice):
    __tablename__ = 'online_invoice'
    __mapper_args__ = {'polymorphic_identity': InvoiceType.ONLINE}
    id = Column(Integer, ForeignKey('invoice.id'), primary_key=True)
    customer_id = Column(Integer, ForeignKey('customer.id'), nullable=False)
    shipped = Column(Boolean, default=False)
```

**Cơ chế & lý do chọn:**
- Khác với `Staff`, các lớp con **có** `__tablename__` riêng và có cột `id` vừa là `primary_key=True` vừa là `ForeignKey('bảng_cha.id')`. Đây chính là dấu hiệu nhận biết **Joined Table Inheritance**.
- Mỗi hóa đơn offline lưu phần chung (`paid`, `date`, `total`, `type=1`) ở bảng `invoice` và phần riêng (`staff_id`) ở bảng `offline_invoice` (cùng `id`).
- **Vì sao KHÔNG gộp 1 bảng?** Nếu gộp chung `invoice`, mọi hóa đơn offline phải để `customer_id = NULL` và `shipped = NULL`, còn hóa đơn online lại để `staff_id = NULL` — vừa lãng phí, vừa không đặt được ràng buộc `NOT NULL` ở mức DB. Tách bảng giúp `staff_id`, `customer_id`, `Food.goods_id`, `Drink.drink_category_id` đều bắt buộc `nullable=False`, đồng thời `InvoiceDetails` vẫn trỏ khóa ngoại vào `invoice.id` và thống kê doanh thu chỉ cần query `Invoice` là cộng được cả offline lẫn online!
- Lưu ý khác biệt nhỏ: `Dish` dùng `'polymorphic_abstract': True` (chuẩn SQLAlchemy 2.0 chặn tạo trực tiếp `Dish(...)`), còn `Staff` và `Invoice` dùng `'polymorphic_identity': None`.

---

## 5. SQLAlchemy: truy vấn ORM và ghi dữ liệu

### 5.1. `Model.query`, `.filter()`, `.contains()`, toán tử `|`, subquery `.in_()`

*Nguồn: `eapp/dao/dish.py` (dòng 10–32), `eapp/dao/user.py` (dòng 60–75)*

```python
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
```

```python
    if kw:
        kw = kw.strip()
        query = query.filter(Staff.name.contains(kw) | Staff.username.contains(kw))
```

**Giải thích từng phần:**
- `Dish.query` chưa chạy SQL ngay! Nó tạo đối tượng `Query` có tính chất **lazy** — bạn có thể nối thêm nhiều `.filter(...)` theo từng `if` mà không sợ phải gửi nhiều lần lên MySQL. Chỉ khi gọi `.all()`, `.first()`, `.count()` SQL mới thực sự chạy.
- `Dish.available == True`: trong SQLAlchemy dùng `== True` / `== False` (không dùng `is True` hay `if Dish.available:`), vì toán tử `==` trên đối tượng `Column` được nạp chồng để sinh ra mệnh đề SQL `WHERE dish.available = true`.
- `query.filter(False)`: trả về 0 dòng khi `cate_id` không phải số (sinh `WHERE false`), gọn hơn là trả list rỗng vì hàm `filter_dish` luôn hứa trả về 1 đối tượng `Query` để chỗ gọi còn `.count()` hoặc `.slice()`.
- `Dish.id.in_(db.session.query(Drink.id).filter(...))`: sinh **subquery** `WHERE dish.id IN (SELECT drink.id FROM drink WHERE drink.drink_category_id = ...)`. Phải làm vậy vì `drink_category_id` nằm ở bảng con `drink`, không có trên bảng cha `dish`.
- `|` trong `Staff.name.contains(kw) | Staff.username.contains(kw)`: toán tử `OR` của SQLAlchemy (khác với từ khóa `or` của Python — nếu viết `or`, Python sẽ dừng lại ngay ở biểu thức đầu tiên và làm hỏng câu SQL!).

### 5.2. Phân trang, sắp xếp và kết thúc truy vấn

*Nguồn: `eapp/dao/dish.py` (dòng 35–55), `eapp/dao/base.py` (dòng 48, 89, 116)*

```python
    return (filter_dish(kw, cate_id, dish_type)
            .order_by(Dish.id)
            .slice(start, start + page_size)
            .all())
```

```python
    return query.order_by(Goods.stock_quantity.asc(), Goods.name.asc()).all()
```

```python
    return filter_dish(kw, cate_id, dish_type).count()
```

```python
    goods = db.session.get(Goods, goods_id)
```

**So sánh các phương thức kết thúc:**
- `.all()`: trả về `list` (rỗng `[]` nếu không có dòng nào).
- `.first()`: trả về bản ghi đầu tiên hoặc `None` (vd `Policy.query.first()`).
- `.count()`: sinh `SELECT count(*) ...` đếm ở DB thay vì tải hết dữ liệu về Python rồi gọi `len(...)`.
- `.slice(start, end)`: sinh `LIMIT ... OFFSET ...` để chỉ tải đúng 1 trang (8 món thay vì toàn bộ thực đơn).
- `.limit(limit)`: chỉ lấy tối đa `limit` dòng đầu (vd `load_paid_offline_invoices(limit=20)`).
- `db.session.get(Model, pk)`: cách chuẩn SQLAlchemy 2.0 để tìm theo **khóa chính** (thay cho `Model.query.get(pk)` đã cũ). Nếu bản ghi đã nằm trong session identity map, nó còn không cần query lại DB!

### 5.3. Tổng hợp thống kê (`db.session.query`, `join`, `outerjoin`, `group_by`, `func`, `extract`)

*Nguồn: `eapp/dao/stats.py` (dòng 10–79)*

```python
    rows = (
        db.session.query(DrinkCategory.name, func.count(Drink.id))
        .outerjoin(Drink, Drink.drink_category_id == DrinkCategory.id)
        .group_by(DrinkCategory.id, DrinkCategory.name)
        .order_by(DrinkCategory.id)
        .all()
    )
    rows.append(('Món ăn', Food.query.count()))
```

```python
    total_qty = func.sum(InvoiceDetails.quantity)
    total_revenue = func.sum(InvoiceDetails.total)

    query = (
        db.session.query(Dish.id, Dish.name, total_qty, total_revenue)
        .join(InvoiceDetails, InvoiceDetails.dish_id == Dish.id)
        .join(Invoice, Invoice.id == InvoiceDetails.invoice_id)
        .filter(Invoice.paid == True)
    )
    if month:
        try:
            query = query.filter(extract('month', Invoice.date) == int(month))
        except (TypeError, ValueError):
            pass
```

```python
    sort_map = {
        'id': Dish.id,
        'quantity': total_qty,
        'revenue': total_revenue,
    }
    sort_col = sort_map.get(sort_by, total_qty)
    direction = sort_col.asc() if order == 'asc' else sort_col.desc()

    return query.group_by(Dish.id, Dish.name).order_by(direction, Dish.id.asc()).all()
```

**Giải thích từng phần:**
- `db.session.query(cột1, cột2, ...)`: khác với `Dish.query` (trả về object `Dish`), cách này trả về danh sách **tuple** `(id, name, total_qty, total_revenue)` đúng các cột cần thống kê.
- `.outerjoin(...)` (`LEFT OUTER JOIN`) ở `count_dish_by_category()`: đảm bảo loại đồ uống dù **chưa có đồ uống nào** vẫn hiện số `0`. Nếu dùng `.join(...)` (`INNER JOIN`), loại rỗng sẽ biến mất!
- `.join(...)` ở `stats_revenue_by_dishes()`: chỉ lấy những món đã từng xuất hiện trong hóa đơn đã thanh toán (`Invoice.paid == True`).
- `func.count(...)`, `func.sum(...)`: sinh hàm SQL `COUNT(...)`, `SUM(...)`. Lưu ý `func.count(Drink.id)` (không phải `func.count('*')`) để dòng NULL từ `outerjoin` đếm là `0` chứ không phải `1`!
- `extract('month', Invoice.date)`: sinh `EXTRACT(month FROM invoice.date)` để tách tháng hoặc năm từ cột kiểu `Date`.
- `sort_map.get(sort_by, total_qty)`: dùng **whitelist dictionary** ánh xạ chuỗi từ URL (`?sort=revenue`) sang biểu thức cột SQLAlchemy thật — ngăn hoàn toàn nguy cơ người dùng chèn chuỗi độc hại (SQL Injection) vào `ORDER BY`.

### 5.4. Ghi dữ liệu (`add`, `add_all`, `flush`, `commit`, `rollback`, Core `update`)

*Nguồn: `import_excel.py` (dòng 77, 133), `eapp/dao/base.py` (dòng 15–19), `eapp/dao/user.py` (dòng 137–142)*

```python
    db.session.add_all(cat.values())
```

```python
        db.session.flush()
        # Cập nhật role trực tiếp trên bảng để tránh cảnh báo đổi lớp polymorphic của SQLAlchemy
        if role_enum != old_role:
            db.session.execute(
                Staff.__table__.update().where(Staff.id == staff.id).values(role=role_enum)
            )
```

**Giải thích từng phần:**
- `db.session.add(obj)` / `add_all(danh_sách)`: đưa đối tượng vào hàng đợi phiên làm việc (unit of work); **chưa** ghi cố định xuống MySQL.
- `db.session.flush()`: đẩy các lệnh `INSERT`/`UPDATE` tạm xuống DB trong cùng transaction (chưa `commit`) để DB cập nhật/kiểm tra ràng buộc ngay trước câu lệnh tiếp theo.
- `db.session.commit()`: chốt vĩnh viễn mọi thay đổi trong transaction vào DB.
- `db.session.rollback()`: hủy toàn bộ thay đổi chưa commit nếu xảy ra lỗi (tránh ghi dở dang — vd tạo xong `GoodsReceiptNote` nhưng lỗi khi cộng tồn kho).
- `Staff.__table__.update().where(Staff.id == staff.id).values(role=role_enum)`: câu `UPDATE` ở tầng SQLAlchemy **Core** (viết sát SQL `UPDATE staff SET role = ... WHERE id = ...`). **Vì sao không viết đơn giản `staff.role = role_enum`?** Vì `role` là cột `polymorphic_on` định danh class (`Cashier`, `Manager`...); đổi trực tiếp qua ORM sẽ khiến SQLAlchemy cảnh báo hoặc bối rối vì đối tượng trong RAM đang là instance `Cashier` nhưng cột trong DB lại sắp thành `Manager`. Cập nhật thẳng qua bảng giải quyết gọn vấn đề đó!

---

## 6. Decorator (`@tên_hàm`) và `functools.wraps`

Decorator thực chất chỉ là cú pháp viết tắt: đặt `@dec` ngay phía trên `def foo():` tương đương Python chạy **`foo = dec(foo)`** ngay sau khi định nghĩa `foo`!

### 6.1. Decorator có sẵn của Flask, Flask-Login, Flask-Admin và stdlib

*Nguồn: `eapp/index.py` (dòng 14–27), `eapp/routes/orders.py` (dòng 8), `eapp/blueprints/cashier.py` (dòng 10), `eapp/admin.py` (dòng 35, 76), `eapp/dao/base.py` (dòng 11)*

```python
@app.context_processor
def common_attributes():
    return {
        'categories': dao.load_category(),
        'carts': utils.count_cart(session.get('cart')),
        'home_url': home_url,
        'max_quantity': dao.get_max_quantity(),
    }

@login.user_loader
def load_user(user_id):
    return get_user_by_id(user_id)
```

```python
@expose('/', methods=['GET', 'POST'])
def index(self):
```

```python
@contextmanager
def transaction():
```

**Chức năng từng decorator:**
- `@app.route(...)` / `@bp.route(...)`: đăng ký hàm xử lý với một đường dẫn URL (endpoint).
- `@app.context_processor`: đăng ký hàm chạy trước mỗi lần `render_template(...)`, gộp dictionary trả về vào ngữ cảnh của mọi template HTML.
- `@login.user_loader`: đăng ký hàm callback để Flask-Login biết cách nạp lại đối tượng `user` từ `user_id` lưu trong cookie session ở mỗi request.
- `@expose(...)` (Flask-Admin): giống `@app.route(...)` nhưng dành cho phương thức bên trong class `BaseView` / `AdminIndexView`.
- `@contextmanager` (`contextlib`): biến một hàm generator (có `yield`) thành context manager dùng được với từ khóa `with`.

### 6.2. Decorator tự viết 2 tầng (`customer_required`, `handle_api_errors`) và `@wraps(f)`

*Nguồn: `eapp/decorators.py` (dòng 1, 48–80)*

```python
from functools import wraps
...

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
```

**Giải thích từng dòng cốt lõi:**
- `def customer_required(f):` nhận hàm route gốc `f`, tạo ra hàm bọc `wrapper` có nhiệm vụ kiểm tra đăng nhập/vai trò trước, hợp lệ thì mới gọi `return f(*args, **kwargs)`, cuối cùng trả về `wrapper`.
- `*args, **kwargs` trong `wrapper`: giúp decorator bọc được **mọi** hàm route dù hàm đó không có tham số (`cart_view()`) hay có tham số URL (`update_cart(dish_id)`).
- **`@wraps(f)` dùng để làm gì?** Nếu KHÔNG có `@wraps(f)`, mọi route được bọc sẽ bị đổi thuộc tính `__name__` thành `'wrapper'`. Khi Flask đăng ký 2 route cùng tên `'wrapper'`, Flask sẽ văng lỗi `AssertionError: View function mapping is overwriting an existing endpoint function: wrapper`! `@wraps(f)` chép lại `__name__`, `__doc__` của hàm gốc `f` sang `wrapper`.
- `is_api = '/api/' in request.path`: cùng một decorator nhưng thông minh phân nhánh — nếu là trang HTML thì chuyển hướng `/login` (hoặc trả chuỗi lỗi 403), nếu là API JSON thì trả `{'status': ..., 'err_msg': ...}` để JavaScript đọc `data.err_msg`.

### 6.3. Decorator tự viết 3 tầng nhận tham số (`role_required(*roles)`)

*Nguồn: `eapp/decorators.py` (dòng 22–45)*

```python
def role_required(*roles):
    def decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            ...
            if getattr(current_user, 'role', None) not in roles:
                ...
            return f(*args, **kwargs)
        return wrapper
    return decorator
```

**Vì sao phải có 3 tầng hàm lồng nhau?**
- Khi viết `@role_required(Role.CASHIER)`, Python **gọi `role_required(Role.CASHIER)` trước**, thu được hàm `decorator`.
- Sau đó Python mới áp `@decorator` lên hàm route phía dưới: `pending = decorator(pending)` → trả về `wrapper`.
- Nếu cần decorator có thể nhận danh sách vai trò tùy ý (`Role.CASHIER`, hoặc nhiều vai trò `Role.MANAGER, Role.WAREHOUSE_STAFF`), bạn bắt buộc phải thêm lớp ngoài cùng để "giữ" `roles` trong **closure** (phạm vi bao đóng).

### 6.4. Xếp chồng nhiều decorator (thứ tự thực thi)

*Nguồn: `eapp/blueprints/cashier.py` (dòng 39–42), `eapp/routes/cart.py` (dòng 13–16)*

```python
@cashier_bp.route('/api/pay/<int:invoice_id>', methods=['POST'])
@role_required(Role.CASHIER)
@handle_api_errors
def pay_process(invoice_id):
```

**Thứ tự Python áp dụng (từ dưới lên trên):**
1. `handle_api_errors` bọc `pay_process` → bọc ngoài `try/except`.
2. `role_required(Role.CASHIER)` bọc kết quả ở bước 1 → kiểm tra quyền TRƯỚC khi vào `try/except`.
3. `cashier_bp.route(...)` đăng ký hàm đã bọc hoàn chỉnh vào Blueprint.

**Khi có request gửi tới (chạy từ ngoài vào trong):**
`kiểm tra quyền (role_required)` → `mở try/except (handle_api_errors)` → `pay_process(invoice_id)`.
Đặt `@role_required` **trên** `@handle_api_errors` rất hợp lý: người không có quyền bị chặn 401/403 ngay, không lọt vào hàm nghiệp vụ cũng không bị khối `except` vô tình nuốt response.

---

## 7. Flask Routing, Blueprint, Request/Response và Session

### 7.1. Khởi tạo ứng dụng và cấu hình

*Nguồn: `eapp/__init__.py` (dòng 1–21)*

```python
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
import cloudinary

app = Flask(__name__)
app.secret_key = '<SECRET_KEY>'
app.config["SQLALCHEMY_DATABASE_URI"] = "mysql+pymysql://root:<DB_PASSWORD>@localhost/cafedb?charset=utf8mb4"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["PAGE_SIZE"] = 8

db = SQLAlchemy(app=app)
login = LoginManager(app=app)

cloudinary.config(
    cloud_name='<CLOUD_NAME>',
    api_key='<API_KEY>',
    api_secret='<API_SECRET>'
)
```

**Giải thích từng phần:**
- `Flask(__name__)`: truyền `__name__` để Flask biết thư mục gốc `eapp/` nằm ở đâu, từ đó tự tìm `eapp/templates/` và `eapp/static/`.
- `app.secret_key`: khóa bí mật dùng để **ký số** cookie `session` và flash messages; thiếu nó, Flask báo lỗi ngay khi dùng `session` hoặc `flash()`.
- `app.config[...]`: dictionary cấu hình toàn cục; `PAGE_SIZE = 8` là khóa tự đặt để `dao/dish.py` và `routes/shop.py` cùng đọc.
- `SQLALCHEMY_TRACK_MODIFICATIONS = False`: tắt cơ chế theo dõi sự kiện thừa của Flask-SQLAlchemy để tiết kiệm RAM và tắt cảnh báo.

### 7.2. `@app.route`, `methods=`, và tham số động trên URL

*Nguồn: `eapp/routes/auth.py` (dòng 8, 13), `eapp/routes/cart.py` (dòng 48, 76), `eapp/blueprints/cashier.py` (dòng 21)*

```python
@app.route('/login')
def login_view():
    ...

@app.route('/login', methods=['POST'])
def login_process():
```

```python
@app.route('/api/cart/<dish_id>', methods=['PUT'])
@customer_required
@handle_api_errors
def update_cart(dish_id):
```

```python
@cashier_bp.route('/pay/<int:invoice_id>')
@role_required(Role.CASHIER)
def pay_view(invoice_id):
```

**Giải thích:**
- Mặc định `@app.route('/login')` chỉ nhận `GET` (xem trang). Muốn nhận gửi form/API phải khai báo `methods=['POST']`, `['PUT']`, hoặc `['DELETE']`. Hai hàm có thể dùng **chung URL `/login`** nhưng khác HTTP method!
- `<dish_id>` bắt chuỗi bất kỳ từ URL truyền vào tham số `dish_id` (kiểu `str`, khớp với key `str(dish.id)` trong `session['cart']`).
- `<int:invoice_id>` dùng converter `int`: Flask tự ép sang số nguyên; nếu ai gõ `/cashier/pay/abc`, Flask tự trả 404 luôn mà không vào hàm!

### 7.3. `Blueprint`, `url_prefix` và `register_blueprint`

*Nguồn: `eapp/blueprints/service.py` (dòng 7), `eapp/blueprints/cashier.py` (dòng 7), `eapp/index.py` (dòng 10–11)*

```python
service_bp = Blueprint('service', __name__, url_prefix='/service')
```

```python
cashier_bp = Blueprint('cashier', __name__, url_prefix='/cashier')
```

```python
app.register_blueprint(service_bp)
app.register_blueprint(cashier_bp)
```

**Cơ chế & lý do dùng:**
- `Blueprint` giống một "ứng dụng Flask mini" gom các route cùng vai trò nghiệp vụ vào một cụm độc lập.
- Nhờ `url_prefix='/service'`, route `@service_bp.route('/invoices')` tự động trở thành URL thật `/service/invoices`, và tên endpoint đầy đủ là `'service.my_invoices'`.
- Chừng nào chưa gọi `app.register_blueprint(...)` trong `index.py`, các route trong Blueprint chưa hề hoạt động.
- So với `eapp/routes/` (dùng thẳng `@app.route`), Blueprint rõ ràng hơn khi muốn gắn tiền tố URL chung cho cả khu vực nhân viên (`/service/...`, `/cashier/...`).

### 7.4. `render_template`, `redirect`, `url_for`, `abort`, `flash` và trả JSON

*Nguồn: `eapp/blueprints/cashier.py` (dòng 24–26, 47–53), `eapp/admin.py` (dòng 88–90, 200), `eapp/routes/auth.py` (dòng 21–31)*

```python
    if not invoice:
        abort(404)
```

```python
    return {
        'status': 200,
        'invoice_id': invoice.id,
        'total': invoice.total,
        'cash_received': float(cash_received),
        'change': change,
    }
```

```python
    return redirect(
        url_for('.index', kw=request.args.get('kw', ''), status=request.args.get('status', 'all')))
```

```python
    if next_url and next_url.startswith('/') and not next_url.startswith('//'):
        return redirect(next_url)

    return redirect(home_url(user))
```

**Giải thích từng phần:**
- `render_template('cashier/pay.html', invoice=invoice, ...)`: tìm file trong `eapp/templates/`, chạy bộ máy Jinja2 trộn dữ liệu vào HTML rồi trả về trình duyệt.
- `redirect(url)`: trả HTTP 302 bảo trình duyệt tự chuyển sang URL mới. Kiểm tra `next_url.startswith('/') and not next_url.startswith('//')` là mẹo bảo mật chống lỗ hổng **Open Redirect** (chặn URL dạng `//evil.com`).
- `url_for('login_view', next=request.path)`: sinh URL từ **tên hàm endpoint** thay vì gõ cứng chuỗi; nếu đổi đường dẫn URL sau này, link không bị hỏng. Dấu chấm ở `url_for('.index')` trong Flask-Admin nghĩa là "endpoint `index` của **chính view class hiện tại**".
- `abort(404)`: dừng hàm ngay lập tức và trả trang lỗi HTTP 404.
- `flash(msg, 'danger')`: lưu thông báo tạm trong `session` cho lần hiển thị kế tiếp (tới khi template gọi `get_flashed_messages()` thì tự xóa). Tham số thứ 2 (`'danger'`, `'success'`, `'warning'`) thường khớp với class màu của Bootstrap (`alert-danger`...).
- `return {'status': 400, 'err_msg': str(ex)}, 400`: trong Flask, trả về một `dict` sẽ tự được chuyển thành response `application/json` (không cần gọi `jsonify(...)` thủ công). Phần tử thứ 2 của tuple (`400`, `401`, `403`, `404`, `500`) là **mã HTTP status thật** trên header phản hồi.

### 7.5. Đối tượng `request` (đọc dữ liệu gửi lên)

*Nguồn: `eapp/routes/shop.py` (dòng 10–15, 30), `eapp/routes/cart.py` (dòng 21), `eapp/admin.py` (dòng 78–83, 154–156, 200)*

```python
    kw = request.args.get('kw')
    cate_id = request.args.get('drink_category_id') if dish_type != 'food' else None
```

```python
    if request.method == 'POST':
        stock_map = {}
        for key, value in request.form.items():
            if key.startswith('stock_'):
                stock_map[key.replace('stock_', '', 1)] = value
```

```python
    goods_ids = request.form.getlist('goods_id[]')
    quantities = request.form.getlist('imported_quantity[]')
```

```python
    data = request.get_json(silent=True) or {}
```

```python
    avatar=request.files.get('avatar'),
```

**Phân biệt các thuộc tính `request`:**
- `request.args`: tham số sau dấu `?` trên URL (query string của `GET`, vd `/menu?kw=trà&page=2`).
- `request.form`: dữ liệu từ `<form method="post">`.
  - `.get('name', '')`: lấy 1 giá trị.
  - `.items()`: duyệt toàn bộ cặp `(tên_input, giá_trị)` — rất tiện khi tên input sinh động dạng `stock_1`, `stock_2`, `stock_3` ở trang kiểm kê kho!
  - `.getlist('goods_id[]')`: lấy **tất cả** giá trị cùng `name` thành 1 `list` (vì phiếu nhập hàng có nhiều dòng `<input name="goods_id[]">`). Nếu dùng `.get()` sẽ chỉ nhận được dòng đầu tiên!
- `request.files`: file tải lên từ `<input type="file">` (phải kèm `enctype="multipart/form-data"` trên thẻ `<form>`).
- `request.get_json(silent=True) or {}`: đọc body JSON gửi từ `fetch()` của JS. Tham số `silent=True` ngăn Flask tự ném lỗi 400 nếu body rỗng hoặc sai JSON; `or {}` đảm bảo `data` luôn là dict (nếu `None` thì dùng `{}` để gọi `data.get(...)` không bị `AttributeError`).
- `request.method`: chuỗi `'GET'`, `'POST'`, ...
- `request.path`: đường dẫn hiện tại (vd `'/api/carts'`), dùng trong `decorators.py`.
- `request.endpoint`: tên hàm endpoint hiện tại (`'menu'` hoặc `'food'`), truyền sang `index.html` để phân trang giữ đúng đường dẫn.

### 7.6. `session` (lưu giỏ hàng trên trình duyệt bằng cookie có chữ ký)

*Nguồn: `eapp/routes/cart.py` (dòng 17–44, 80–83), `eapp/routes/orders.py` (dòng 12–14)*

```python
    cart = session.get('cart')
    if not cart:
        cart = {}
    ...
    session['cart'] = cart
```

```python
    del session['cart']
```

**Cơ chế hoạt động & vì sao gán lại `session['cart'] = cart`?**
- `session` của Flask lưu dữ liệu (đã JSON-serialize và ký số bằng `app.secret_key`) vào **cookie của trình duyệt**. Vì JSON chỉ nhận key kiểu chuỗi, nên `cart.py` dòng 26 dùng `dish_key = str(dish.id)`.
- Khi sửa lồng bên trong dict (`cart[dish_id]['quantity'] = quantity` hoặc `del cart[dish_id]`), Flask đôi khi không tự phát hiện dict con đã đổi. Gán lại `session['cart'] = cart` báo chắc chắn cho Flask rằng session đã thay đổi để gửi cookie mới về trình duyệt!
- `del session['cart']` xóa hẳn giỏ hàng khỏi session ngay sau khi đặt hàng thành công.

---

## 8. Flask-Login (quản lý đăng nhập)

### 8.1. `UserMixin`, ghi đè `get_id()` và `@login.user_loader`

*Nguồn: `eapp/models.py` (dòng 63–64, 96–118), `eapp/index.py` (dòng 25–27)*

```python
# trong Staff:
    def get_id(self):  # tránh trùng id với Customer khi đăng nhập
        return f"staff:{self.id}"

# trong Customer:
    def get_id(self):
        return f"customer:{self.id}"
```

```python
def get_user_by_id(user_id):
    """Gọi hàm này trong @login.user_loader."""
    if not user_id or ':' not in user_id:
        return None
    loai, ma = user_id.split(':', 1)
    if loai == 'staff':
        model = Staff
    elif loai == 'customer':
        model = Customer
    else:
        return None
    try:
        return db.session.get(model, int(ma))
    except (TypeError, ValueError):
        return None
```

```python
@login.user_loader
def load_user(user_id):
    return get_user_by_id(user_id)
```

**Vì sao phải thêm tiền tố `'staff:'` và `'customer:'`?**
- `Staff` và `Customer` nằm ở **2 bảng riêng biệt**, nên có thể cùng tồn tại `Staff.id == 1` (Quản lý) VÀ `Customer.id == 1` (Khách hàng).
- Nếu `get_id()` chỉ trả `'1'`, Flask-Login sẽ không biết người đang đăng nhập là nhân viên số 1 hay khách hàng số 1! Ghép tiền tố `'staff:1'` / `'customer:1'` rồi tách lại bằng `split(':', 1)` giải quyết triệt để xung đột đó.

### 8.2. `login_user()`, `logout_user()` và `current_user._get_current_object()`

*Nguồn: `eapp/routes/auth.py` (dòng 24, 76), `eapp/decorators.py` (dòng 56), `eapp/dao/invoice.py` (dòng 72, 95, 127, 174)*

```python
    login_user(user=user)
```

```python
    logout_user()
```

```python
if not isinstance(current_user._get_current_object(), Customer):
```

```python
cashier = current_user._get_current_object() if current_user.is_authenticated else None
if not isinstance(cashier, Cashier):
    raise ValueError('Chỉ thu ngân mới được xử lý thanh toán!')
```

**Giải thích cơ chế cực quan trọng (rất hay bị hỏi):**
- `current_user` **không** phải là đối tượng `Staff` hay `Customer` thật — nó là một **LocalProxy** (vỏ bọc của thư viện Werkzeug) tự động trỏ tới người dùng của **request hiện tại** đang chạy trên luồng đó. Nhờ cơ chế application/request context này, các hàm trong `eapp/dao/invoice.py` và `eapp/dao/user.py` đọc được `current_user` dù không nhận `current_user` làm tham số!
- Nhưng vì `current_user` là `LocalProxy`, kiểm tra `isinstance(current_user, Customer)` sẽ trả `False` trên proxy hoặc không đáng tin cậy tùy lớp. Gọi `current_user._get_current_object()` "bóc vỏ" proxy để lấy ra đúng đối tượng thật (`Customer`, `Cashier`, `Manager`, `AnonymousUserMixin`...) rồi mới `isinstance(...)`.

---

## 9. Flask-Admin và WTForms

### 9.1. `Admin`, `AdminIndexView`, `ModelView`, `BaseView`, `RoleMixin`

*Nguồn: `eapp/admin.py` (dòng 18–70, 140–145, 323–343)*

```python
class RoleMixin:
    """Mỗi view khai báo allowed_roles; không đủ quyền thì ẩn menu và chuyển về đăng nhập."""
    allowed_roles = (Role.MANAGER,)

    def is_accessible(self):
        return has_role(*self.allowed_roles)

    def inaccessible_callback(self, name, **kwargs):
        return redirect(url_for('login_view', next=request.path))

    extra_css = ['/static/css/logo.css']
```

```python
class DishView(AdminModelView):
    column_searchable_list = ['name']
    column_filters = ['name', 'price']
    can_export = True
    edit_modal = True
    page_size = 10
    form_excluded_columns = ['type', 'invoice_details']  # type do Food/Drink tự gán
    form_overrides = {'price': FloatField}  # cột Float có thể không tự hiện trong form
```

```python
class PolicyView(AdminModelView):
    form_overrides = {'service_fee': FloatField}

    def on_model_change(self, form, model, is_created):
        if model.service_fee is None or model.service_fee < 0:
            raise ValidationError('Phí phục vụ không được âm!')
        if not model.max_quantity or model.max_quantity < 1:
            raise ValidationError('Số lượng tối đa phải lớn hơn 0!')
```

```python
admin.add_view(FoodView(Food, db.session, name='Món ăn', category='Thực đơn'))
...
admin.add_view(AddStaffView(name='Nhân viên', endpoint='add-staff'))
```

**Giải thích từng phần:**
- `ModelView` (vd `FoodView`, `DrinkView`, `PolicyView`): Flask-Admin tự sinh toàn bộ giao diện Thêm / Sửa / Xóa / Tìm kiếm / Lọc / Xuất CSV chỉ từ khai báo class model và các thuộc tính cấu hình như `column_list`, `page_size`, `edit_modal`.
- `BaseView` (vd `GoodsView`, `GRNView`, `AddStaffView`, `StatsView`): không ràng buộc vào 1 bảng CRUD đơn giản mà cho phép bạn tự thiết kế giao diện & route (`@expose`) rồi gọi `self.render('admin/...')`.
- `is_accessible()`: trả `True/False` quyết định người dùng hiện tại có thấy mục trên menu admin và được vào view không. Nếu `False`, Flask-Admin gọi `inaccessible_callback(...)` (chuyển hướng sang `/login?next=...`).
- `on_model_change(self, form, model, is_created)`: hook chạy ngay trước khi `ModelView` lưu `model` xuống DB. Nếu ném `ValidationError` (từ `wtforms`), Flask-Admin tự hủy lưu và hiện thông báo đỏ ngay trên form!
- `form_overrides = {'price': FloatField}`: ép Flask-Admin dùng ô nhập số thực `FloatField` của WTForms cho cột `Float` (vì một số phiên bản Flask-Admin không tự sinh input cho kiểu `Float`).
- `form_excluded_columns = ['type', 'invoice_details']`: ẩn cột `type` vì SQLAlchemy polymorphic tự gán `'food'`/`'drink'`.
- `category='Thực đơn'`: gom nhiều view vào cùng 1 menu thả xuống trên thanh điều hướng admin.

---

## 10. Xử lý ngoại lệ (`try/except`, `raise` và `assert`)

### 10.1. Bắt nhiều ngoại lệ bằng tuple và chủ động `raise`

*Nguồn: `eapp/dao/base.py` (dòng 53–82), `eapp/dao/invoice.py` (dòng 48–54), `eapp/admin.py` (dòng 91–94), `eapp/dao/stats.py` (dòng 37–40)*

```python
    try:
        receipt_date = date.fromisoformat(receipt_date_str.strip())
    except ValueError:
        raise ValueError('Ngày nhập không hợp lệ!')
```

```python
        try:
            goods_id = int(goods_id_raw)
        except (TypeError, ValueError):
            raise ValueError('Nguyên liệu không hợp lệ!')
```

```python
            except (LookupError, ValueError) as ex:
                flash(str(ex), 'danger')
            except Exception as ex:
                flash('Cập nhật tồn kho thất bại do: ' + str(ex), 'danger')
```

```python
        try:
            query = query.filter(extract('month', Invoice.date) == int(month))
        except (TypeError, ValueError):
            pass
```

**Vì sao tầng `dao/` `raise ValueError`/`LookupError` thay vì `return None` hay `return False`?**
- `return None` chỉ nói "thất bại", không nói **thất bại vì lý do gì** (hết món? vượt quá 10 phần? hay sai số tiền?) và không phân biệt được mã lỗi HTTP.
- Dự án quy ước rõ:
  - `LookupError`: **không tìm thấy dữ liệu** (→ `@handle_api_errors` đổi thành HTTP **404**).
  - `ValueError`: **dữ liệu đầu vào / nghiệp vụ sai** (→ đổi thành HTTP **400**).
  - Mọi `Exception` khác: **lỗi hệ thống bất ngờ** (→ ghi log bằng `current_app.logger.exception(...)` rồi trả thông báo chung `SYSTEM_ERROR_MSG` kèm HTTP **500**, không lộ chi tiết kỹ thuật ra người dùng).
- Bắt tuple `(TypeError, ValueError)`: `int(None)` ném `TypeError`, còn `int('abc')` ném `ValueError` — gom chung để xử lý một lần.
- `except ...: pass`: trong `stats.py`, nếu người dùng gõ `?month=abc` trên URL, bỏ qua bộ lọc tháng thay vì làm sập trang thống kê.

### 10.2. `assert` (khẳng định điều kiện khi import dữ liệu)

*Nguồn: `import_excel.py` (dòng 89, 102, 114, 119, 129, 138)*

```python
        assert name not in dish, name
```

```python
        assert isinstance(staff[su], WarehouseStaff), su
```

```python
        assert not (bool(sh) and not bool(paid)), f'{c}: chưa thanh toán thì không thể đã giao'
```

```python
        if i.invoice_details:
            assert i.total == i.calculate_total(), c
```

**Giải thích:**
- `assert điều_kiện, thông_báo`: nếu `điều_kiện` là `False`, Python ném ngay `AssertionError(thông_báo)` và dừng script.
- Chỉ nên dùng `assert` trong script kiểm tra/nạp dữ liệu (`import_excel.py`) hoặc test — **không** dùng để validate dữ liệu người dùng trên web (vì khi chạy Python với cờ `-O`, mọi `assert` đều bị bỏ qua). Ở web, dự án dùng `if ...: raise ValueError(...)`.

---

## 11. Context Manager (`with ...`, `@contextmanager` và `yield`)

### 11.1. Tự viết context manager `transaction()`

*Nguồn: `eapp/dao/base.py` (dòng 1, 11–19), cách dùng ở `eapp/dao/invoice.py` (dòng 77–81)*

```python
from contextlib import contextmanager
...

@contextmanager
def transaction():
    """Tự commit khi thành công; lỗi thì rollback rồi ném lại exception."""
    try:
        yield
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise
```

```python
    with transaction():
        invoice = OnlineInvoice(customer_id=current_user.id, paid=False, shipped=False)
        db.session.add(invoice)
        _build_invoice_details(invoice, list(cart.values()))
        invoice.calculate_total(service_fee=0)
```

**Cơ chế từng bước (rất hay được hỏi):**
1. Khi bước vào `with transaction():`, Python chạy phần code **trước** `yield` (ở đây vào khối `try:`).
2. Gặp `yield`, hàm tạm dừng và **nhường quyền điều khiển** cho các dòng lệnh thụt lề bên trong `with` (tạo hóa đơn, thêm chi tiết, tính tổng).
3. Nếu khối `with` chạy xong **không lỗi**: quay lại dòng ngay sau `yield` → chạy `db.session.commit()`.
4. Nếu có **bất kỳ lỗi nào** xảy ra bên trong `with`: Python ném lỗi đó vào ngay chỗ `yield` → rơi xuống `except Exception:` → chạy `db.session.rollback()` để hoàn tác sạch sẽ, sau đó `raise` (đứng một mình, gọi là *re-raise*) để **ném tiếp đúng exception gốc đó** ra ngoài cho `@handle_api_errors` hoặc `flash()` bắt và báo cho người dùng!
- Không có `raise` trần ở cuối thì lỗi sẽ bị "nuốt" mất — người dùng tưởng đặt hàng thành công dù DB đã rollback!

### 11.2. `with app.app_context():`

*Nguồn: `eapp/index.py` (dòng 31), `eapp/models.py` (dòng 302), `import_excel.py` (dòng 61)*

```python
with app.app_context():
    db.create_all()
```

**Vì sao cần?** Flask-SQLAlchemy cần biết đang làm việc với ứng dụng Flask nào (`current_app`) để đọc `SQLALCHEMY_DATABASE_URI`. Khi có HTTP request đang chạy, Flask tự mở context sẵn; nhưng khi chạy script ngoài (`import_excel.py`, `models.py`), không có request nào cả nên phải tự mở bằng `with app.app_context():` (và khi thoát khối `with`, Flask tự dọn sạch phiên DB).

---

## 12. Enum (`PyEnum` và `IntEnum`)

*Nguồn: `eapp/models.py` (dòng 31–41), `eapp/dao/user.py` (dòng 24–33)*

```python
class Role(PyEnum):
    MANAGER = 1          # Manager
    CASHIER = 2          # Cashier
    SERVICE_STAFF = 3    # ServiceStaff
    WAREHOUSE_STAFF = 4  # WarehouseStaff


class InvoiceType(IntEnum):
    """Giá trị cho cột Invoice.type (int) — IntEnum vẫn lưu xuống DB là số nguyên thường."""
    OFFLINE = 1
    ONLINE = 2
```

```python
def _parse_role(role):
    if isinstance(role, Role):
        return role
    if not isinstance(role, str):
        raise ValueError('Vai trò không hợp lệ!')
    try:
        return Role[role.strip()]
    except KeyError:
        raise ValueError('Vai trò không hợp lệ!')
```

**Giải thích từng phần:**
- `PyEnum` tạo tập hằng số đặt tên có kiểu riêng: tránh gõ sai chuỗi `'CASHIER'`/`'CASHIRE'` rải rác khắp nơi. Mỗi phần tử có `.name` (vd `'MANAGER'`) và `.value` (`1`).
- `IntEnum` vừa là `Enum` vừa là `int` → so sánh được trực tiếp với số nguyên (`InvoiceType.OFFLINE == 1` là `True`) và SQLAlchemy lưu thẳng số `1`, `2` xuống cột `Integer` của bảng `invoice`.
- `Role[role.strip()]` (dùng ngoặc vuông `[]`, khác với ngoặc tròn `()`): tra cứu **theo tên** (`Role['CASHIER']` → `Role.CASHIER`). Nếu muốn tra theo giá trị số thì mới dùng `Role(2)`. Nếu tên không tồn tại, `Role[...]` ném `KeyError` → hàm `_parse_role` bắt và đổi thành `ValueError` cho đúng quy ước lỗi tầng DAO.

---

## 13. Comprehension, Generator Expression và toán tử ba ngôi

### 13.1. Dict comprehension

*Nguồn: `import_excel.py` (dòng 76, 79–82, 140–147)*

```python
    cat = {n: DrinkCategory(name=n) for (n,) in rows('drink_category')}
```

```python
    goods = {
        strip_text(n): Goods(name=strip_text(n), unit=u, price=p, stock_quantity=q)
        for n, u, p, q in rows('goods')
    }
```

```python
    print({
        m.__name__: m.query.count()
        for m in [
            Staff, Customer, DrinkCategory, Goods, Dish, Food, Drink,
            DrinkRecipe, GoodsReceiptNote, GRNDetails, Invoice,
            OfflineInvoice, OnlineInvoice, InvoiceDetails, Policy,
        ]
    })
```

**Giải thích:**
- `{key: value for biến in nguồn}` tạo ngay một dictionary trong 1 biểu thức ngắn gọn thay vì tạo dict rỗng rồi `for ...: d[k] = v`.
- Ở dòng 76, mỗi dòng trong sheet `drink_category` là 1 tuple có đúng 1 phần tử (vd `('Cà Phê',)`). Viết `for (n,) in ...` (có dấu phẩy!) giải nén luôn chuỗi `'Cà Phê'` ra khỏi tuple.
- Ở dòng 141, `m.__name__` lấy tên class dưới dạng chuỗi (`'Staff'`, `'Customer'`...) để làm key in thống kê số dòng vừa import.

### 13.2. Generator expression bên trong `sum(...)`

*Nguồn: `eapp/admin.py` (dòng 102–103, 303), `eapp/routes/cart.py` (dòng 28, 60), `import_excel.py` (dòng 33)*

```python
    ncols = sum(1 for cell in ws[1] if cell.value is not None)
```

```python
    low_count = sum(1 for g in all_goods if g.stock_quantity < dao.LOW_STOCK_THRESHOLD)
    out_count = sum(1 for g in all_goods if g.stock_quantity <= 0)
```

```python
    total_qty_all = sum((r[2] or 0) for r in revenue_by_dishes)
```

```python
    other_total = sum(c['quantity'] for k, c in cart.items() if k != dish_id)
```

**Cơ chế & lý do dùng:**
- Không có cặp ngoặc vuông `[...]` bao quanh → đây là **generator expression**: tính từng phần tử rồi cộng thẳng vào `sum()`, **không** tốn bộ nhớ tạo list trung gian.
- `sum(1 for ... if điều_kiện)` là mẹo Python kinh điển để **đếm số phần tử thỏa điều kiện**.
- `r[2] or 0` bảo vệ tránh `TypeError: unsupported operand type(s) for +: 'int' and 'NoneType'` nếu SQL `SUM(...)` trả về `None`.

### 13.3. Toán tử ba ngôi (`a if điều_kiện else b`)

*Nguồn: `eapp/dao/base.py` (dòng 34, 40), `eapp/dao/stats.py` (dòng 52, 74–76), `eapp/routes/cart.py` (dòng 27), `eapp/admin.py` (dòng 210)*

```python
    return policy.max_quantity if policy and policy.max_quantity else 10
```

```python
    direction = sort_col.asc() if order == 'asc' else sort_col.desc()
```

```python
    quantity = cart[dish_key]['quantity'] + 1 if dish_key in cart else 1
```

```python
    editing_staff = dao.get_staff_by_id(edit_id) if edit_id else None
```

**Lưu ý khi đọc:** khác với C/JS (`điều_kiện ? a : b`), Python đặt **kết quả khi đúng ở trước**: `khi_đúng if điều_kiện else khi_sai`. Cả 2 vế được đánh giá lười (chỉ vế được chọn mới chạy, nên `dao.get_staff_by_id(edit_id)` chỉ gọi khi `edit_id` có giá trị).

---

## 14. Hàm, tham số đặc biệt, unpacking và docstring

### 14.1. Tham số mặc định và tham số có tên (keyword arguments)

*Nguồn: `eapp/dao/dish.py` (dòng 9, 64), `eapp/dao/invoice.py` (dòng 85)*

```python
def filter_dish(kw=None, cate_id=None, dish_type=None, available_only=False):
```

```python
def load_featured_dishes(limit=2):
```

```python
def load_online_invoices(customer_id=None):
```

- Cho phép gọi hàm linh hoạt: `dao.load_online_invoices()` (lấy tất cả cho thu ngân) hoặc `dao.load_online_invoices(customer_id=current_user.id)` (lọc theo khách hàng ở trang `/my-orders`).
- Tránh đặt giá trị mặc định là `[]` hoặc `{}` (mutable default argument) — dự án dùng đúng `None` / `False` / `0` / `2`.

### 14.2. `*roles`, `*args`, `**kwargs` (gom và rải tham số)

*Nguồn: `eapp/admin.py` (dòng 14–15, 22–26), `eapp/decorators.py` (dòng 22, 28)*

```python
def has_role(*roles):
    return current_user.is_authenticated and getattr(current_user, 'role', None) in roles

class RoleMixin:
    allowed_roles = (Role.MANAGER,)

    def is_accessible(self):
        return has_role(*self.allowed_roles)

    def inaccessible_callback(self, name, **kwargs):
        return redirect(url_for('login_view', next=request.path))
```

**Hai chiều sử dụng dấu `*`:**
- Ở **định nghĩa hàm** (`def has_role(*roles):`): dấu `*` **gom** mọi tham số vị trí thành 1 tuple `roles` — nhờ vậy gọi được cả `has_role(Role.MANAGER)` lẫn `has_role(Role.MANAGER, Role.WAREHOUSE_STAFF)`.
- Ở **chỗ gọi hàm** (`has_role(*self.allowed_roles)`): dấu `*` **rải (unpack)** tuple `(Role.MANAGER, Role.WAREHOUSE_STAFF)` ra thành 2 tham số rời. Nếu quên dấu `*`, `roles` sẽ thành tuple lồng 1 lớp `((Role.MANAGER,),)` và kiểm tra `in roles` luôn trả `False`!
- `**kwargs`: gom mọi tham số có tên (`key=value`) thành dictionary.

### 14.3. Giải nén tuple (unpacking) trong vòng lặp & gán biến

*Nguồn: `eapp/utils.py` (dòng 2), `eapp/blueprints/cashier.py` (dòng 45), `eapp/models.py` (dòng 109), `import_excel.py` (dòng 113), `eapp/dao/base.py` (dòng 153)*

```python
    total_amount, total_quantity = 0, 0
```

```python
    loai, ma = user_id.split(':', 1)
```

```python
    return updated, low_items
```

```python
    invoice, change = dao.pay_offline_invoice(invoice_id, cash_received)
```

```python
    for c, d, paid, t, su in rows('offline_invoice'):
```

- Khi 1 hàm trả về nhiều giá trị ngăn cách bằng dấu phẩy (`return updated, low_items`), Python tự đóng gói thành **tuple**. Người gọi dùng `a, b = ...` để tách ra.
- `user_id.split(':', 1)` dùng tham số `maxsplit=1` để luôn cắt thành tối đa 2 phần (an toàn dù phần sau có dấu `:`).
- Trong `import_excel.py`, đó cũng là lý do `rows(name)` đặt `max_col=ncols` (dòng 35): đảm bảo số phần tử mỗi hàng Excel **khớp đúng** số biến nhận `c, d, paid, t, su` (tránh lỗi `ValueError: too many values to unpack`).

### 14.4. Docstring (`"""..."""`)

*Nguồn: `eapp/decorators.py` (dòng 23–24), `eapp/dao/base.py` (dòng 13)*

```python
    """Tự commit khi thành công; lỗi thì rollback rồi ném lại exception."""
```

- Chuỗi 3 dấu nháy ngay dòng đầu của hàm/class không phải comment thường: Python gắn nó vào thuộc tính `__doc__`, giúp IDE (PyCharm/VS Code) hiện gợi ý khi rê chuột vào tên hàm.

---

## 15. Hàm dựng sẵn (built-ins) và thư viện chuẩn

| Cú pháp / Hàm | Ví dụ thật trong dự án | File & dòng | Giải thích ngắn & lý do dùng |
|---|---|---|---|
| `isinstance(obj, T)` | `isinstance(role, Role)`, `isinstance(item, (list, tuple))` | `dao/user.py:25`, `dao/invoice.py:21` | Kiểm tra kiểu dữ liệu (hỗ trợ cả kế thừa và tuple nhiều kiểu). |
| `getattr(obj, name, default)` | `getattr(current_user, 'role', None)`, `getattr(avatar, 'filename', None)` | `decorators.py:19,36`, `dao/user.py:97` | Đọc thuộc tính an toàn: không văng `AttributeError` khi đối tượng là `Customer` hay `AnonymousUserMixin` (không có cột `role`). |
| `zip(a, b)` + `list(...)` | `items = list(zip(goods_ids, quantities))` | `admin.py:157` | Ghép từng cặp `(mã_nguyên_liệu, số_lượng)` từ 2 mảng form song song thành 1 danh sách tuple. |
| `max(a, b)` | `max(1, int(...))`, `max(0, invoice.total - subtotal)` | `routes/shop.py:13`, `blueprints/cashier.py:29` | Chặn dưới giá trị (trang không nhỏ hơn 1, phí phục vụ không âm). |
| `str.replace(old, new, 1)` | `key.replace('stock_', '', 1)` | `admin.py:82` | Chỉ thay thế **1 lần đầu tiên** để lấy ID sau tiền tố `'stock_'`. |
| `', '.join(list)` | `', '.join(low_items)` | `admin.py:88` | Nối tên các nguyên liệu sắp hết thành 1 chuỗi thông báo. |
| `dict.get(k, default)` | `merged.get(goods_id, 0) + qty` | `dao/base.py:82`, `dao/invoice.py:48` | Lấy giá trị an toàn; nếu mã nguyên liệu/món chưa có thì coi như `0` để cộng dồn (gộp dòng trùng!). |
| `hashlib.md5(...).hexdigest()` | `hashlib.md5(password.strip().encode('utf-8')).hexdigest()` | `dao/base.py:24` | Băm mật khẩu thành chuỗi hex 32 ký tự (`encode('utf-8')` vì hàm băm chỉ nhận `bytes`, không nhận `str`). Dự án giữ MD5 để tương thích tài khoản cũ trong DB. |
| `date.fromisoformat()` / `.isoformat()` | `date.fromisoformat(receipt_date_str.strip())`, `date.today().isoformat()` | `dao/base.py:56`, `admin.py:173` | Đổi qua lại giữa chuỗi `'YYYY-MM-DD'` (từ `<input type="date">`) và đối tượng `datetime.date`. |
| `math.ceil()` | `math.ceil(dao.count_dish(...) / app.config['PAGE_SIZE'])` | `routes/shop.py:18` | Làm tròn lên để tính tổng số trang (vd 9 món / 8 món mỗi trang = `1.125` → 2 trang). |
| `math.isfinite()` | `if not math.isfinite(cash) or cash < 0:` | `dao/invoice.py:191` | Chặn giá trị đặc biệt `float('inf')` hoặc `float('nan')` — vì `float('nan') < 0` là `False` nên kiểm tra thông thường không bắt được! |
| `cloudinary.uploader.upload()` | `res = cloudinary.uploader.upload(avatar)` | `dao/user.py:98, 134` | Tải ảnh từ `request.files` lên Cloudinary rồi lấy URL HTTPS ở `res['secure_url']`. |
| `openpyxl.load_workbook()` | `wb[name].iter_rows(min_row=2, max_col=ncols, values_only=True)` | `import_excel.py:27, 35` | Đọc sheet Excel bắt đầu từ dòng 2 (bỏ tiêu đề), lấy thẳng giá trị ô (`values_only=True`) thay vì đối tượng `Cell`. |

---

## 16. f-string, format số và toán tử logic rút gọn

*Nguồn: `eapp/dao/invoice.py` (dòng 51, 194), `eapp/models.py` (dòng 64, 67, 133), `eapp/dao/user.py` (dòng 120), `eapp/routes/cart.py` (dòng 21)*

```python
raise ValueError(f'Tổng số món mỗi hóa đơn tối đa {max_quantity} phần!')
```

```python
raise ValueError(f'Tiền khách đưa chưa đủ! Cần ít nhất {invoice.total:,.0f} VNĐ.')
```

```python
return (
    Staff.query.filter(Staff.username == username, Staff.password == pw_hash).first()
    or Customer.query.filter(Customer.username == username, Customer.password == pw_hash).first()
)
```

```python
data = request.get_json(silent=True) or {}
```

**Giải thích từng phần:**
- `f'...'` (f-string): cho phép chèn trực tiếp biến/biểu thức Python vào trong `{...}` (dễ đọc hơn nối chuỗi `+` hay `%`).
- `:,.0f` trong `{invoice.total:,.0f}`:
  - `,`: thêm dấu phẩy ngăn cách hàng nghìn (`25000` → `25,000`).
  - `.0`: 0 chữ số sau dấu thập phân.
  - `f`: định dạng số thực (fixed-point).
- Toán tử `or` **short-circuit**: ở `authenticate()`, Python chạy query `Staff` trước; nếu tìm thấy nhân viên (truthy), trả về ngay đối tượng đó mà **không** cần chạy query `Customer` nữa! Nếu trả `None` (falsy), mới chuyển sang vế phải. Tương tự `data or {}` biến `None` thành `{}`.
- Biểu thức `name = (name or '').strip()` (`dao/base.py:157`, `dao/user.py:86`) chặn trường hợp tham số là `None` trước khi gọi `.strip()`.

---

## 17. Ghi chú nhỏ phát hiện khi rà cú pháp

Khi đọc toàn bộ 21 file `.py`, có vài điểm đặc biệt rất nên nhớ nếu giảng viên hỏi xoáy:

1. **Vì sao `dao/invoice.py` dòng 38 và 184 lại kiểm tra `if isinstance(raw_qty, bool):`?**
   Trong Python, `bool` kế thừa từ `int` (`isinstance(True, int)` là `True`, `int(True) == 1`, `float(False) == 0.0`)! Nếu client gửi JSON `{"quantity": true}`, không chặn `bool` thì code sẽ hiểu nhầm là `1` phần!
2. **Nhất quán giữa `base.py`/`admin.py` và `goods.html` về ngưỡng cảnh báo tồn kho:**
   `eapp/dao/base.py` (dòng 114, 150) và `eapp/admin.py` (dòng 102) dùng **`< LOW_STOCK_THRESHOLD`** (nhỏ hơn 5, tức 0–4), trong khi `eapp/templates/admin/goods.html` (dòng 8, 23, 47, 55) hiển thị **`<=`** (`&le; 5`).
3. **Bảo mật mật khẩu & khóa cấu hình:**
   `eapp/__init__.py` hiện gán thẳng chuỗi `secret_key`, mật khẩu DB và khóa Cloudinary trong code thay vì đọc biến môi trường (`.env`). `hash_password()` dùng MD5 để khớp dữ liệu cũ (ứng dụng thực tế nên dùng bcrypt/Argon2/Werkzeug scrypt).
4. **Kiểm tra quyền lập hóa đơn offline:**
   `eapp/dao/invoice.py` dòng 127 kiểm tra `isinstance(..., Staff)` (và route `/service/api/invoices` khóa `@role_required(Role.SERVICE_STAFF)`). Ở `import_excel.py` dòng 114, `OfflineInvoice` lại kiểm tra `assert isinstance(staff[su], Cashier)` vì cột `staff_id` của dữ liệu mẫu Excel trỏ tới thu ngân.
5. **Khác biệt `Staff.__tablename__` vs `Customer` khi đăng nhập:**
   `Customer` không có cột `role` và không có cột `avatar`; vì vậy khắp `decorators.py`, `admin.py` và các template đều dùng `getattr(current_user, 'role', None)` (Python) và `is defined` (Jinja2) để tránh lỗi truy cập thuộc tính không tồn tại.
