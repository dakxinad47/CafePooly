# Từ điển ngữ pháp Jinja2 — Dự án CafePooly

Tài liệu này gom **mọi cú pháp Jinja2** (`{{ ... }}`, `{% ... %}`, `{# ... #}`) xuất hiện trong toàn bộ 20 file HTML của `eapp/templates/` (bỏ qua hoàn toàn phần CSS), sắp xếp **theo khái niệm cú pháp** (không đi lần lượt từng file) để người mới học dễ tra cứu và hiểu rõ cơ chế trộn dữ liệu từ Flask sang HTML.

---

## Mục lục cú pháp tra cứu nhanh

| # | Nhóm cú pháp | Ví dụ ngắn | Template xuất hiện tiêu biểu |
|---|---|---|---|
| 1 | [Ba loại dấu phân cách Jinja2](#1-ba-loại-dấu-phân-cách-jinja2) | `{{ ... }}`, `{% ... %}`, `{# ... #}` | Toàn bộ `eapp/templates/` |
| 2 | [Kế thừa template (`extends` / `block`)](#2-kế-thừa-template--extends-và--block-) | `{% extends 'layout/base.html' %}`, `{% extends admin_base_template %}` | `index.html`, `service/*.html`, `cashier/*.html`, `admin/*.html` |
| 3 | [Chèn template con (`include`)](#3-chèn-template-con--include-) | `{% include 'layout/header.html' %}` | `layout/base.html` |
| 4 | [Biến, dấu chấm, `[]` và `loop.index`](#4-biến-truy-cập-thuộc-tínhdict-và-loopindex) | `{{ c.name }}`, `{{ session['cart'].values() }}`, `{{ loop.index }}` | `header.html`, `cart.html`, `admin/grn.html` |
| 5 | [Filter (`\|`), format số và nối chuỗi (`~`)](#5-filter--định-dạng-số-và-toán-tử-nối-chuỗi-) | `{{ name \| tojson }}`, `{{ "{:,.0f}".format(...) }}`, `'#' ~ ct.dish_id` | `admin/index.html`, `admin/stats.html`, `service/*.html`, `my_orders.html` |
| 6 | [Điều kiện (`if`/`elif`/`else`), `is defined` & ternary 1 dòng](#6-điều-kiện--if--elif--else--is-defined-và-biểu-thức-1-dòng) | `{% if current_user.role is defined %}`, `a if cond else b` | `header.html`, `admin/goods.html`, `admin/stats.html`, `cashier/*.html` |
| 7 | [Vòng lặp (`for`, unpacking & `for ... else`)](#7-vòng-lặp--for--giải-nén-tuple-và-nhánh--else-) | `{% for id, name, qty, total in ... %}`, `{% else %}` | `home.html`, `admin/stats.html`, `admin/grn.html`, `index.html` |
| 8 | [Khai báo biến cục bộ (`{% set %}`)](#8-khai-báo-biến-cục-bộ--set-) | `{% set role_names = {...} %}` | `staff_base.html`, `admin/master.html`, `admin/add_staff.html`, `home.html` |
| 9 | [Context Processor & biến dùng chung mọi template](#9-context-processor--vì-sao-categories-carts-current_user-dùng-được-mọi-nơi) | `categories`, `carts`, `max_quantity`, `home_url`, `current_user` | `eapp/index.py` → mọi template |
| 10 | [Gọi hàm & phương thức Python trong template](#10-gọi-hàm-và-phương-thức-python-ngay-trong-template) | `{{ home_url(current_user) }}`, `{{ url_for('.index', ...) }}`, `range(...)` | `header.html`, `index.html`, `admin/*.html` |
| 11 | [Flash messages (`{% with %}` + `get_flashed_messages`)](#11-flash-messages--with--và-get_flashed_messages) | `{% with messages = get_flashed_messages(with_categories=true) %}` | `login.html`, `register.html` |
| 12 | [Cầu nối Jinja2 → HTML / JavaScript](#12-cầu-nối-jinja2--html--javascript) | `onclick="..."`, `data-max="{{ max_quantity }}"`, `<script>` + `\|tojson` | `index.html`, `cart.html`, `service/new_invoice.html`, `cashier/pay.html`, `admin/stats.html` |
| 13 | [Ghi chú nhỏ phát hiện khi rà template](#13-ghi-chú-nhỏ-phát-hiện-khi-rà-template) | `<=` vs `<`, `staff_base.html`, `service/invoices.html` | `admin/goods.html`, `layout/staff_base.html`, `service/invoices.html` |

---

## 1. Ba loại dấu phân cách Jinja2

Jinja2 chạy **trên server Flask** trước khi HTML được gửi về trình duyệt. Trình duyệt chỉ nhận HTML thuần, không bao giờ thấy `{{ }}` hay `{% %}`.

| Cú pháp | Tên gọi | Ví dụ thật trong dự án | File |
|---|---|---|---|
| `{{ biểu_thức }}` | **Output / Biểu thức** — tính ra giá trị và in thẳng vào HTML (tự escape ký tự `<`, `>` để chống XSS). | `{{ d.name }}` | `eapp/templates/index.html:12` |
| `{% câu_lệnh %}` | **Statement / Điều khiển** — `if`, `for`, `block`, `extends`, `include`, `set`, `with`; không tự in gì ra màn hình. | `{% if dishes %}` | `eapp/templates/index.html:6` |
| `{# chú_thích #}` | **Comment Jinja2** — bị xóa sạch ở server, **không** xuất hiện khi bấm "View Page Source" trên trình duyệt (khác với `<!-- ... -->`). | `{# Giao diện riêng cho nhân viên: không có giỏ hàng, không có menu loại đồ uống #}` | `eapp/templates/layout/staff_base.html:17` |

**Lưu ý phân biệt:** trong `eapp/templates/cart.html` dòng 21 dùng `<!-- this đại diện cho thành phần đang bắt sự kiện onblur -->` — đây là comment HTML thường nên trình duyệt vẫn nhìn thấy nó, còn `{# ... #}` ở `staff_base.html` thì chỉ lập trình viên thấy trong source file.

---

## 2. Kế thừa template (`{% extends %}` và `{% block %}`)

Dự án có **3 cây kế thừa** tách biệt cho 3 nhóm người dùng (riêng `home.html` đứng độc lập vì là trang giới thiệu công khai không dùng chung thanh menu Bootstrap):

1. **Khách hàng:** `layout/base.html` → `index.html`, `cart.html`, `login.html`, `register.html`, `my_orders.html`.
2. **Nhân viên (phục vụ / thu ngân):** `layout/staff_base.html` → `service/new_invoice.html`, `service/invoices.html`, `cashier/pending.html`, `cashier/pay.html`.
3. **Quản trị (Flask-Admin):** `admin_base_template` (có sẵn của Flask-Admin) → `admin/master.html` → `admin/index.html`, `admin/stats.html`, `admin/add_staff.html`, `admin/goods.html`, `admin/grn.html`.

*Nguồn: `eapp/templates/layout/staff_base.html` (dòng 6, 25, 46–50), `eapp/templates/service/new_invoice.html` (dòng 1–8, 70–72)*

```html
<!-- layout/staff_base.html -->
<title>{% block title %}{% endblock %} - CAFE POOLY</title>
...
        <ul class="navbar-nav me-auto">
            {% block nav %}{% endblock %}
        </ul>
...
<section class="container-fluid mt-3">
    {% block content %}{% endblock %}
</section>

{% block scripts %}{% endblock %}
```

```html
<!-- service/new_invoice.html -->
{% extends 'layout/staff_base.html' %}

{% block title %}Lập hóa đơn{% endblock %}

{% block nav %}
<li class="nav-item"><a class="nav-link active" href="/service/">Lập hóa đơn</a></li>
<li class="nav-item"><a class="nav-link" href="/service/invoices">Hóa đơn đã lập</a></li>
{% endblock %}
...
{% block scripts %}
<script src="{{ url_for('static', filename='js/service.js') }}"></script>
{% endblock %}
```

*Nguồn: `eapp/templates/admin/master.html` (dòng 1–3, 27), `eapp/templates/admin/index.html` (dòng 1–3)*

```html
{% extends admin_base_template %}

{% block access_control %}
...
{% endblock %}
```

```html
{% extends 'admin/master.html' %}

{% block body %}
```

**Cơ chế & lý do dùng:**
- `{% extends ... %}` **phải đặt ở dòng đầu tiên** của template con. Nó bảo Jinja2: "lấy nguyên bộ khung HTML của file cha, rồi **thay thế** những vùng `{% block tên %}` tương ứng bằng nội dung con viết".
- **Vì sao `{% extends admin_base_template %}` KHÔNG có dấu nháy đơn?** Vì `admin_base_template` là **biến** do Flask-Admin truyền vào (chứa đường dẫn tới template gốc của Bootstrap 4 trong thư viện Flask-Admin), không phải chuỗi tên file cố định!
- Trong `admin/master.html`, ghi đè đúng `{% block access_control %}` cho phép thêm avatar + tên + vai trò ở góc phải thanh menu Flask-Admin mà không phải chép lại toàn bộ giao diện quản trị.
- Nhờ `{% block scripts %}` ở `staff_base.html`, trang phục vụ chỉ nạp `service.js`, trang thu ngân chỉ nạp `cashier.js`. Ngược lại, `layout/base.html` nạp sẵn `main.js` ở cuối `<body>` cho mọi trang khách hàng.
- Nếu muốn bỏ hẳn block header/footer ở một trang con kế thừa `base.html`, chỉ cần viết `{% block header %}{% endblock %}` (ghi đè bằng rỗng).

---

## 3. Chèn template con (`{% include %}`)

*Nguồn: `eapp/templates/layout/base.html` (dòng 21–31)*

```html
{% block header %}
{% include 'layout/header.html' %}
{% endblock %}

<section class="container">
    {% block content %}{% endblock %}
</section>

{% block footer %}
{% include 'layout/footer.html' %}
{% endblock %}
```

**Phân biệt `{% include %}` vs `{% extends %}`:**
- `{% extends %}`: quan hệ **cha – con** ("trang này *là* một phiên bản của bộ khung `base.html`"). Mỗi file chỉ được `extends` đúng 1 cha.
- `{% include %}`: **cắt – dán mảnh HTML tái sử dụng** (như thanh menu `header.html` hay chân trang `footer.html`) vào đúng vị trí gọi. File được `include` dùng chung luôn các biến hiện có của template gọi nó.
- Việc bọc `{% include 'layout/header.html' %}` bên trong `{% block header %}` rất linh hoạt: mặc định mọi trang đều có header, nhưng nếu trang nào cần đổi/ẩn header thì vẫn ghi đè `block header` được!

---

## 4. Biến, truy cập thuộc tính/dict và `loop.index`

*Nguồn: `eapp/templates/layout/header.html` (dòng 16, 58), `eapp/templates/cart.html` (dòng 17–20), `eapp/templates/admin/grn.html` (dòng 94–99)*

```html
<a class="nav-link" href="/menu?drink_category_id={{ c.id }}">{{ c.name }}</a>
```

```html
<span class="badge cart-counter">{{ carts.total_quantity }}</span>
```

```html
    {% for c in session['cart'].values() %}
    <tr id="cart{{ c.id }}">
        <td>{{ c.name }}</td>
```

```html
                            {% for d in p.grn_details %}
                            <tr>
                                <td>{{ loop.index }}</td>
                                <td>{{ d.goods.name if d.goods else '-' }}</td>
                                <td>{{ d.goods.unit if d.goods else '-' }}</td>
                                <td class="text-right">{{ d.imported_quantity }}</td>
                            </tr>
                            {% endfor %}
```

**Cơ chế đặc biệt của dấu chấm `.` trong Jinja2:**
- Trong Python, `carts` là **dictionary** (`{'total_amount': ..., 'total_quantity': ...}`), muốn đọc phải viết `carts['total_quantity']`. Nhưng trong Jinja2, dấu chấm `.` **tự thử cả thuộc tính object lẫn key của dict**! Do đó `carts.total_quantity` và `c.name` chạy gọn cả cho dict (từ `session['cart']`) lẫn object SQLAlchemy (như `DrinkCategory`, `Dish`, `OnlineInvoice`).
- `p.grn_details` và `d.goods.name`: lợi dụng `relationship` lazy-loading của SQLAlchemy ngay trong template — khi Jinja2 đọc `d.goods`, SQLAlchemy tự chạy câu `SELECT` lấy bản ghi `Goods` tương ứng!
- `session['cart'].values()`: dùng ngoặc vuông `[]` cũng hợp lệ khi muốn truy cập rõ ràng key của dict.
- `{{ loop.index }}`: biến đặc biệt `loop` do Jinja2 tự tạo bên trong mỗi vòng `{% for %}`:
  - `loop.index`: số thứ tự bắt đầu từ **1** (rất hợp cho cột **STT**).
  - (Mở rộng: `loop.index0` bắt đầu từ `0`, `loop.first`/`loop.last` là `True/False`.)

---

## 5. Filter (`|`), định dạng số và toán tử nối chuỗi (`~`)

Dấu gạch đứng `|` truyền giá trị bên trái qua một hàm biến đổi (**filter**) ở bên phải — giống ống dẫn (pipe).

### 5.1. `|tojson` — truyền dữ liệu Python sang JavaScript an toàn

*Nguồn: `eapp/templates/admin/index.html` (dòng 31–34), `eapp/templates/admin/stats.html` (dòng 210, 217–225)*

```html
    {% for name, count in stats %}
        labels.push({{ name | tojson }});
        data.push({{ count | float }});
    {% endfor %}
```

```html
    const currentTab = {{ tab | tojson }};
...
    {% if tab == 'dish' %}
        {% for id, name, qty, total in revenue_by_dishes %}
            labels.push({{ name | tojson }});
            quantities.push({{ qty | float }});
            revenues.push({{ total | float }});
        {% endfor %}
    {% else %}
        {% for t, total in revenue_by_time %}
            labels.push({{ (t | string) | tojson }});
            revenues.push({{ total | float }});
        {% endfor %}
    {% endif %}
```

**Vì sao dùng `{{ name | tojson }}` thay vì `'{{ name }}'`?**
- `|tojson` tự thêm cặp dấu ngoặc kép `"..."`, xử lý đúng tiếng Việt Unicode và **escape ký tự đặc biệt** (`"`, `\`, xuống dòng, `</script>`) thành chuỗi JSON hợp lệ cho JS!
- Nếu viết tay `'{{ name }}'` và tên món có dấu nháy đơn (vd `Bánh mì bơ tỏi 'đặc biệt'`), trình duyệt sẽ báo lỗi cú pháp `SyntaxError` và **biểu đồ không vẽ được gì**!
- Ở dòng 223, `{{ (t | string) | tojson }}` **nối chuỗi 2 filter**: vì `t` có thể là số nguyên (tháng `12`, năm `2026`) hoặc `date` (`2026-12-01`) không JSON-serialize đẹp đồng nhất làm nhãn biểu đồ, nên ép sang `string` trước rồi mới `tojson`.

### 5.2. `|float`, `|int`, `|string`

*Nguồn: `eapp/templates/admin/stats.html` (dòng 41), `eapp/templates/cashier/pay.html` (dòng 56)*

```html
<option value="{{ m }}" {% if month == (m | string) %}selected{% endif %}>T{{ m }}</option>
```

```html
<button type="button" class="btn btn-outline-secondary btn-sm quick-cash" data-amount="{{ invoice.total|int }}">
    Đúng tiền
</button>
```

**Giải thích:**
- `month` lấy từ `request.args.get('month', '')` nên là **chuỗi** (vd `'12'`), còn `m` từ `range(1, 13)` là **số nguyên** (`12`). Trong Python/Jinja2, `'12' == 12` là **`False`**! Vì vậy bắt buộc dùng `m | string` thì `<option>` tháng đã chọn mới giữ được thuộc tính `selected` sau khi reload.
- `{{ count | float }}` / `{{ total | float }}`: trong SQLAlchemy/MySQL, `func.sum(...)` có thể trả kiểu `Decimal` — ép qua `|float` bảo đảm in ra số JS sạch (vd `150000.0`).
- `{{ invoice.total|int }}`: `data-amount` cần số nguyên gọn (`55000` thay vì `55000.0`).

### 5.3. `|length`

*Nguồn: `eapp/templates/service/invoices.html` (dòng 29), `eapp/templates/cashier/pending.html` (dòng 29), `eapp/templates/admin/add_staff.html` (dòng 98), `eapp/templates/admin/grn.html` (dòng 74)*

```html
<td>{{ i.invoice_details | length }}</td>
```

```html
<span class="badge badge-secondary">{{ staffs | length }} người</span>
```

```html
<span class="badge badge-secondary">{{ grns | length }} phiếu</span>
```

Tương đương `len(...)` trong Python — đếm số phần tử của list hoặc relationship đã nạp (lưu ý `i.invoice_details | length` đếm số **dòng món khác nhau**, không phải tổng số ly).

### 5.4. Format số bằng `str.format(...)` và nối chuỗi bằng `~`

*Nguồn: `eapp/templates/index.html` (dòng 13), `eapp/templates/service/new_invoice.html` (dòng 59), `eapp/templates/admin/stats.html` (dòng 96), `eapp/templates/my_orders.html` (dòng 28)*

```html
<p class="card-text">{{ "{:,.0f}".format(d.price) }} VNĐ</p>
```

```html
<div>Phí phục vụ ({{ "{:g}".format(service_fee) }}%): <span id="fee">0</span> VNĐ</div>
```

```html
{{ "{:.1f}%".format((qty / total_qty_all * 100) if total_qty_all else 0) }}
```

```html
{{ ct.dish.name if ct.dish else '#' ~ ct.dish_id }}
```

**Giải thích từng định dạng:**
- `"{:,.0f}".format(d.price)`: `,` thêm dấu phẩy hàng nghìn, `.0f` bỏ phần thập phân (`25000.0` → `25,000`). Ở `admin/goods.html:51` truyền `g.price or 0` để tránh lỗi nếu giá là `None`.
- `"{:g}".format(service_fee)`: định dạng "general" tự **bỏ số `.0` thừa** (`5.0` → `5%`, nhưng `2.5` vẫn giữ `2.5%`).
- `"{:.1f}%".format(...)`: làm tròn đúng 1 chữ số thập phân kèm dấu `%` (vd `37.5%`). Biểu thức `if total_qty_all else 0` chống lỗi chia cho 0 (`ZeroDivisionError`).
- Toán tử `~` trong Jinja2 (`'#' ~ ct.dish_id`): chuyển cả 2 vế sang chuỗi rồi nối lại (`'#' ~ 12` → `'#12'`). Nên dùng `~` thay vì `+` vì trong Python `'#' + 12` sẽ lỗi `TypeError`, còn `'#' ~ 12` luôn chạy mượt!

---

## 6. Điều kiện (`{% if %}`, `{% elif %}`, `{% else %}`), `is defined` và biểu thức 1 dòng

### 6.1. `{% if %} ... {% elif %} ... {% else %} ... {% endif %}`

*Nguồn: `eapp/templates/layout/header.html` (dòng 25–54), `eapp/templates/admin/goods.html` (dòng 53–59), `eapp/templates/cashier/pending.html` (dòng 102–105)*

```html
                {% if current_user.is_authenticated %}
                <li class="nav-item">
                    <a class="nav-link text-warning" href="{{ home_url(current_user) }}">
                        {% if current_user.avatar is defined and current_user.avatar %}
                        <img src="{{ current_user.avatar }}" width="30" height="30" class="rounded-circle"
                             style="object-fit: cover;"/>
                        {% endif %}
                        Chào {{ current_user.name }}
                    </a>
                </li>
                {% if current_user.role is defined %}
                <li class="nav-item">
                    <a class="nav-link" href="{{ home_url(current_user) }}">Trang làm việc</a>
                </li>
                {% else %}
                <li class="nav-item">
                    <a class="nav-link" href="/my-orders">Đơn của tôi</a>
                </li>
                {% endif %}
                ...
                {% else %}
                <li class="nav-item">
                    <a class="nav-link" href="/login">&#129429;Đăng Nhập</a>
                </li>
                ...
                {% endif %}
```

```html
                        {% if g.stock_quantity <= 0 %}
                        <span class="badge badge-danger">Hết hàng</span>
                        {% elif g.stock_quantity <= threshold %}
                        <span class="badge badge-warning">Sắp hết</span>
                        {% else %}
                        <span class="badge badge-success">Đủ hàng</span>
                        {% endif %}
```

```html
                    {% if o.paid and not o.shipped %}
                    <button type="button" class="btn btn-sm btn-primary" onclick="markShipped({{ o.id }})">Đã giao
                    </button>
                    {% endif %}
```

**Vì sao phải kiểm tra `is defined`?**
- Khi **nhân viên** (`Staff`) đăng nhập, `current_user` có thuộc tính `avatar` và `role`.
- Khi **khách hàng** (`Customer`) đăng nhập, bảng `customer` **không có** cột `avatar` và `role`!
- Test `current_user.avatar is defined` kiểm tra thuộc tính có tồn tại hay không trước, sau đó `and current_user.avatar` kiểm tra giá trị khác rỗng/khác `None` (ngắn mạch — short-circuit) để tránh lỗi hoặc in thẻ `<img src="">`.
- Tương tự `{% if current_user.role is defined %}` dùng để phân biệt nhân viên (hiện "Trang làm việc") với khách hàng (hiện "Đơn của tôi").
- Lưu ý: ẩn nút trên giao diện chỉ để gọn UX; việc chặn truy cập thật vẫn nằm ở `@role_required` / `@customer_required` trên server!

### 6.2. Biểu thức điều kiện 1 dòng (inline ternary `a if cond else b`)

*Nguồn: `eapp/templates/layout/header.html` (dòng 64–65), `eapp/templates/admin/goods.html` (dòng 47), `eapp/templates/admin/add_staff.html` (dòng 30, 82, 134), `eapp/templates/admin/stats.html` (dòng 72–73), `eapp/templates/service/new_invoice.html` (dòng 26)*

```html
{% if current_user.is_authenticated and request.endpoint != 'cart_view' %}
<form class="d-flex" method="get" action="{{ '/food' if request.endpoint == 'food' else '/menu' }}">
```

```html
<tr class="{{ 'table-danger' if g.stock_quantity <= 0 else ('table-warning' if g.stock_quantity <= threshold else '') }}">
```

```html
action="{{ url_for('.edit', staff_id=editing_staff.id) if editing_staff else url_for('.index') }}"
```

```html
<tr {% if editing_staff and editing_staff.id == s.id %}class="table-info"{% endif %}>
```

```html
data-unit="{{ d.goods.unit if d.type == 'food' and d.goods else 'ly' }}"
```

**Giải thích:**
- Rất gọn khi đặt **bên trong thuộc tính HTML** (`class="..."`, `action="..."`, `data-unit="..."`) để đổi class Bootstrap, đổi URL form (Thêm mới vs Sửa), hoặc tự đảo chiều mũi tên sắp xếp `▲`/`▼` ở `stats.html`.
- Dùng `{{ value or '' }}` (vd `value="{{ kw or '' }}"` ở `service/new_invoice.html:15`) để không in chữ `"None"` vào ô input tìm kiếm khi `kw` là `None`.

---

## 7. Vòng lặp (`{% for %}`, giải nén tuple và nhánh `{% else %}`)

*Nguồn: `eapp/templates/home.html` (dòng 63–84), `eapp/templates/index.html` (dòng 29–33), `eapp/templates/admin/stats.html` (dòng 49–51, 88–99), `eapp/templates/admin/add_staff.html` (dòng 67–72)*

```html
            {% for name, dishes in groups %}
            ...
                <div class="dishes">
                    {% for d in dishes %}
                    ...
                    {% endfor %}
                </div>
            </div>
            {% else %}
            <p>Thực đơn đang được cập nhật.</p>
            {% endfor %}
```

```html
    {% for i in range(1, pages+1) %}
    <li class="page-item">
        <a class="page-link" href="{{ url_for(endpoint, page=i, kw=kw, drink_category_id=drink_category_id) }}">{{ i }}</a>
    </li>
    {% endfor %}
```

```html
{% for v, label in [('quantity', 'SL bán'), ('revenue', 'Doanh thu'), ('id', 'Mã')] %}
<option value="{{ v }}" {% if sort_by == v %}selected{% endif %}>{{ label }}</option>
{% endfor %}
```

```html
{% for id, name, qty, total in revenue_by_dishes %}
...
{% else %}
<tr><td colspan="5" class="text-center text-muted py-3">Không có dữ liệu</td></tr>
{% endfor %}
```

```html
{% for r in roles %}
<option value="{{ r.name }}" {% if editing_staff and editing_staff.role == r %}selected{% endif %}>
    {{ role_labels.get(r.name, r.name) }} ({{ r.name }})
</option>
{% endfor %}
```

**Những điểm hay của `{% for %}` trong Jinja2:**
- **Giải nén tuple trực tiếp**: `groups` trả về từ `dao.load_featured_dishes()` là danh sách `(tên_nhóm, list_món)`; `revenue_by_dishes` là `(id, name, qty, total)`. Giải nén ngay trên dòng `for` giúp code dễ đọc hơn hẳn `row[0]`, `row[1]`.
- **Nhánh `{% else %}` trong `for`**: khác với Python (`else` của `for` chạy khi không gặp `break`), trong Jinja2 `{% else %}` chỉ chạy khi **danh sách cần lặp RỖNG**. Quá tiện — không cần viết thêm `{% if list %} ... {% else %} ... {% endif %}` bao ngoài!
- **Lặp trực tiếp `Enum`**: `roles=Role` được truyền từ `admin.py`, Jinja2 duyệt được từng phần tử `Role.MANAGER`, `Role.CASHIER`..., dùng `r.name` làm `value` và so sánh `editing_staff.role == r` để giữ sẵn mục đang sửa.

---

## 8. Khai báo biến cục bộ (`{% set %}`)

*Nguồn: `eapp/templates/home.html` (dòng 56–62), `eapp/templates/admin/master.html` (dòng 5–10), `eapp/templates/admin/add_staff.html` (dòng 4–15)*

```html
{% set notes = {
'Cà Phê': 'Đậm vị, hợp để bắt đầu buổi sáng.',
'Trà': 'Thanh nhẹ, dễ uống cả ngày.',
'Sinh Tố': 'Trái cây xay mịn, mát lạnh.',
'Nước Ép': 'Tươi từ trái cây.',
'Món ăn': 'Ăn nhẹ kèm ly nước yêu thích.'
} %}
```

```html
{% set role_labels = {
    'MANAGER': 'Quản lý',
    'CASHIER': 'Thu ngân',
    'SERVICE_STAFF': 'Phục vụ',
    'WAREHOUSE_STAFF': 'Nhân viên kho'
} %}
{% set role_badges = {
    'MANAGER': 'badge-danger',
    'CASHIER': 'badge-primary',
    'SERVICE_STAFF': 'badge-success',
    'WAREHOUSE_STAFF': 'badge-warning'
} %}
```

**Vì sao dùng `{% set %}` cho nhãn tiếng Việt và màu badge?**
- Các nhãn hiển thị (`'Quản lý'`, `'badge-danger'`) thuần túy là việc của **giao diện**, không liên quan tới DB hay nghiệp vụ backend. Đặt bảng tra cứu ngay trong template bằng `{% set %}` rồi gọi `role_labels.get(r.name, r.name)` giúp code sạch, tránh viết 4 nhánh `if/elif/elif/else` dài dòng.
- Lưu ý: nếu sau này muốn khỏi lặp lại `role_names`/`role_labels` ở 3 file (`staff_base.html`, `admin/master.html`, `admin/add_staff.html`), có thể đưa vào `common_attributes()` trong `index.py`.

---

## 9. Context Processor — vì sao `categories`, `carts`, `current_user` dùng được mọi nơi?

Nếu bạn mở `eapp/routes/shop.py`, bạn thấy `render_template('index.html', title=..., dishes=..., ...)` **không hề truyền** `categories`, `carts`, `home_url`, `max_quantity`, hay `current_user`. Nhưng `header.html` và `cart.html` vẫn in được bình thường!

*Nguồn: `eapp/index.py` (dòng 14–22)*

```python
@app.context_processor
def common_attributes():
    # biến dùng chung cho mọi template (header.html cần categories và carts)
    return {
        'categories': dao.load_category(),
        'carts': utils.count_cart(session.get('cart')),
        'home_url': home_url,
        'max_quantity': dao.get_max_quantity(),
    }
```

**Cơ chế chạy từng bước:**
1. Mỗi khi bất kỳ route nào (trong `routes/`, `blueprints/` hay `admin.py`) gọi `render_template(...)` hoặc `self.render(...)`, Flask tự động gọi **tất cả** hàm đã gắn `@app.context_processor`.
2. Dictionary trả về từ `common_attributes()` được **trộn chung** vào bộ biến truyền cho template: nhờ đó `categories`, `carts`, `home_url`, `max_quantity` có mặt ở **mọi** file `.html`.
3. Tương tự, thư viện **Flask-Login** tự đăng ký một context processor riêng để bơm `current_user` vào mọi template.
4. Còn `request`, `session`, `url_for`, `get_flashed_messages` là biến/hàm toàn cục mặc định của chính Flask trong môi trường Jinja2 (`app.jinja_env.globals`).

**Đánh đổi cần biết:** vì `common_attributes()` chạy trên **mọi** lần render trang (kể cả trang `/login` không hiện menu loại món hay `/admin` không cần `carts`), mỗi request đều thực hiện 2 câu query nhẹ (`load_category()` và `get_max_quantity()`).

---

## 10. Gọi hàm và phương thức Python ngay trong template

| Lời gọi trong template | File & dòng | Nguồn gốc hàm | Giải thích |
|---|---|---|---|
| `{{ home_url(current_user) }}` | `header.html:27,37`, `home.html:21`, `staff_base.html:22` | `eapp/decorators.py` → bơm qua `common_attributes()` | Truyền hẳn **đối tượng hàm** `home_url` (không ngoặc `()`) trong dict trả về của context processor → Jinja2 gọi được như hàm bình thường để lấy đường dẫn đúng vai trò (`/admin`, `/service/`, `/cashier/`, `/menu`). |
| `{{ url_for('static', filename='js/main.js') }}` | `layout/base.html:34` | Built-in của Flask | Tự tạo đường dẫn `/static/js/main.js`. |
| `{{ url_for(endpoint, page=i, kw=kw, drink_category_id=drink_category_id) }}` | `index.html:31` | Built-in của Flask | Giữ nguyên trang hiện tại (`/menu` hoặc `/food`), từ khóa `kw`, loại đồ uống khi bấm chuyển trang. |
| `{{ url_for('.index', tab='dish') }}` | `admin/stats.html:8`, `admin/goods.html:20`, `admin/add_staff.html:29` | Built-in của Flask | Tiền tố `.` nghĩa là gọi endpoint trong **cùng Blueprint / View class hiện tại** của Flask-Admin. |
| `{{ url_for('.edit', staff_id=editing_staff.id) }}` | `admin/add_staff.html:29` | Built-in của Flask | Sinh URL `/admin/add-staff/edit/3` khớp với `@expose('/edit/<int:staff_id>')`. |
| `{{ url_for('login_view') }}` / `register_view` / `logout_view` | `home.html:22,24,25` | Built-in của Flask | Sinh URL theo tên hàm route trong `routes/auth.py`. |
| `range(1, pages+1)` / `range(1, 13)` | `index.html:29`, `admin/stats.html:40` | Built-in mặc định của Jinja2 | Tạo dãy số trang hoặc 12 tháng (cận trên không bao gồm nên phải `+1` và `13`). |
| `request.args.get('kw', '')` | `header.html:67` | Phương thức dict của Python | Đọc query string trên URL mà không cần route truyền `kw` riêng. |
| `notes.get(name, '...')` | `home.html:67` | Phương thức dict của Python | Nếu nhóm món mới chưa có câu giới thiệu riêng, trả câu mặc định. |

**Giới hạn quan trọng:** Jinja2 **chỉ** gọi được những hàm đã có sẵn trong môi trường toàn cục của Flask/Jinja2 hoặc được route/context processor chủ động truyền vào — bạn **không thể** viết `import math` hay truy vấn DB trực tiếp lung tung trong HTML.

---

## 11. Flash messages (`{% with %}` và `get_flashed_messages`)

*Nguồn: `eapp/templates/login.html` (dòng 8–12), `eapp/templates/register.html` (dòng 8–14)*

```html
{% with messages = get_flashed_messages(with_categories=true) %}
{% for category, msg in messages %}
<div class="alert alert-{{ category }}">{{ msg }}</div>
{% endfor %}
{% endwith %}
```

```html
{% with messages = get_flashed_messages(with_categories=true) %}
  {% if messages %}
    {% for category, message in messages %}
      <div class="alert alert-{{ category }}">{{ message }}</div>
    {% endfor %}
  {% endif %}
{% endwith %}
```

**Cơ chế từng bước:**
1. Ở Python (vd `routes/auth.py:21` hoặc `admin.py:86`): gọi `flash('Tên đăng nhập hoặc mật khẩu không hợp lệ!', 'danger')` → Flask cất cặp `('danger', 'Tên đăng nhập...')` vào cookie `session`.
2. Ở template: `get_flashed_messages(with_categories=true)` **lấy ra rồi xóa sạch** khỏi session (nên bấm F5 thông báo tự biến mất — chỉ hiện đúng 1 lần!).
   - Chú ý chữ `true` viết **thường** (cú pháp Jinja2 nhận cả `true`/`false` lẫn `True`/`False`).
3. `{% with messages = ... %} ... {% endwith %}`: tạo biến cục bộ `messages` chỉ sống trong cặp thẻ `with` đó để gọi `get_flashed_messages` đúng **1 lần duy nhất** rồi dùng lại.
4. `alert alert-{{ category }}` ghép thành class Bootstrap `alert-danger`, `alert-success`, `alert-warning`.
5. (Ở các trang `admin/*.html`, Flask-Admin đã tự động hiển thị flashed messages bên trong `admin_base_template` nên các file con không cần lặp lại khối `{% with %}` này.)

---

## 12. Cầu nối Jinja2 → HTML / JavaScript

Có **3 cách** dự án truyền dữ liệu từ Flask (server) sang JavaScript (trình duyệt):

### Cách 1: Truyền thẳng vào sự kiện inline (`onclick`, `onblur`)

*Nguồn: `eapp/templates/index.html` (dòng 16), `eapp/templates/cart.html` (dòng 22–26), `eapp/templates/my_orders.html` (dòng 40), `eapp/templates/cashier/pending.html` (dòng 103)*

```html
<button class="btn btn-warning" onclick="addToCart({{ d.id }})">Đặt Hàng</button>
```

```html
<input type="number" min="1" max="{{ max_quantity }}" value="{{ c.quantity }}" class="form-control"
       onblur="updateCart({{ c.id }}, this)">
```

Hợp khi chỉ truyền số nguyên đơn giản (`d.id`, `o.id`). **Không nên** nhét chuỗi tên món có dấu nháy vào `onclick="fn('{{ d.name }}')"` vì rất dễ vỡ cú pháp JS.

### Cách 2: Gắn lên thuộc tính `data-*` để JS đọc qua `.dataset` (an toàn & sạch hơn)

*Nguồn: `eapp/templates/service/new_invoice.html` (dòng 22–26, 38), `eapp/templates/cashier/pay.html` (dòng 48, 56), `eapp/templates/admin/grn.html` (dòng 24)*

```html
<button type="button" class="btn btn-outline-secondary w-100 text-start add-dish"
        data-id="{{ d.id }}"
        data-name="{{ d.name }}"
        data-price="{{ d.price }}"
        data-unit="{{ d.goods.unit if d.type == 'food' and d.goods else 'ly' }}">
```

```html
<div class="col-lg-6" id="order-box" data-max="{{ max_quantity }}" data-fee="{{ service_fee }}">
```

```html
<div class="card p-3" id="pay-box" data-id="{{ invoice.id }}" data-total="{{ invoice.total }}">
```

```html
<option value="{{ g.id }}" data-name="{{ g.name }}" data-unit="{{ g.unit }}">
```

Jinja2 tự động HTML-escape dấu ngoặc kép/ký tự đặc biệt bên trong `data-name="..."`. JavaScript đọc lại gọn gàng bằng `btn.dataset.name`, `box.dataset.max`, `payBox.dataset.total`!

### Cách 3: Đổ mảng dữ liệu trong thẻ `<script>` bằng `|tojson`

*Nguồn: `eapp/templates/admin/index.html` (dòng 27–39), `eapp/templates/admin/stats.html` (dòng 209–226)*

Phù hợp khi cần giao nguyên danh sách nhãn/số liệu thống kê (`labels`, `quantities`, `revenues`) cho Chart.js ngay khi tải trang (xem mục 5.1).

---

## 13. Ghi chú nhỏ phát hiện khi rà template

1. **Lệch nhỏ dấu so sánh tồn kho (`<=` vs `<`):**
   Trong `eapp/templates/admin/goods.html` (dòng 8, 23, 47, 55) hiển thị `&le; {{ threshold }}` và kiểm tra `g.stock_quantity <= threshold`, còn `eapp/dao/base.py` (dòng 114, 150) và `eapp/admin.py` (dòng 102) dùng `< LOW_STOCK_THRESHOLD`. Nguyên liệu tồn đúng bằng `5` sẽ bị tô vàng trên bảng nhưng không được tính vào badge `low_count` hay bộ lọc "Sắp hết".
2. **Xuống dòng trong chuỗi ở `layout/staff_base.html` (dòng 18–19):**
   `'WAREHOUSE_STAFF': 'Nhân\nviên kho'` bị ngắt dòng ngay giữa chuỗi literal; HTML tự gộp xuống dòng thành khoảng trắng nhưng nên gộp 1 dòng cho sạch.
3. **`service/invoices.html` (dòng 44–46) vẫn nạp `service.js`:**
   Trang danh sách hóa đơn không có `#order-box`, nhưng không bị lỗi JS nhờ `service.js` bọc toàn bộ code trong `if (box) { ... }`.
4. **`cart.html` (dòng 38–42) kiểm tra `current_user.is_authenticated`:**
   Mặc dù route `/cart` đã khóa `@customer_required` (người chưa đăng nhập không vào tới đây được), template vẫn giữ nhánh `{% else %}` dự phòng — không gây lỗi nhưng nhánh này sẽ không chạy.
