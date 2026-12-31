# Từ điển ngữ pháp JavaScript (thuần) — Dự án CafePooly

Tài liệu này gom **mọi cú pháp JavaScript thuần (Vanilla JS)** xuất hiện trong 4 file `eapp/static/js/*.js` (`main.js`, `service.js`, `cashier.js`, `draw.js`) và các khối `<script>` nội tuyến trong `admin/index.html`, `admin/stats.html`, `admin/grn.html` — sắp xếp **theo khái niệm cú pháp** (không theo thứ tự file) để người mới học dễ tra cứu và hiểu bản chất.

---

## Mục lục cú pháp tra cứu nhanh

| # | Nhóm cú pháp | Ví dụ ngắn | File xuất hiện tiêu biểu |
|---|---|---|---|
| 1 | [Khai báo biến (`const`, `let`, `null`)](#1-khai-báo-biến-const-let-null-và-truthyfalsy) | `const order = {};`, `let currentChart = null;` | Tất cả `static/js/*.js`, `admin/stats.html` |
| 2 | [Hàm thường, Arrow Function, tham số mặc định](#2-hàm-thường-arrow-function-tham-số-mặc-định-và-return-sớm) | `const fmt = n => n.toLocaleString('en');`, `type = 'pie'` | `main.js`, `service.js`, `cashier.js`, `draw.js` |
| 3 | [Template literal (`` `...${}...` ``)](#3-template-literal-biến) | ``fetch(`/api/cart/${id}`, ...)`` | `main.js`, `service.js`, `cashier.js`, `draw.js`, `admin/grn.html` |
| 4 | [`fetch()` — gửi HTTP request & so sánh với `<form>`](#4-fetch--gửi-http-request-và-so-sánh-với-form-html) | `fetch('/api/carts', {method: 'post', ...})` | `main.js`, `service.js`, `cashier.js` |
| 5 | [`JSON.stringify()` ↔ Flask ↔ `res.json()`](#5-vòng-tròn-dữ-liệu-jsonstringify--flask--resjson) | `JSON.stringify({items: items})`, `.then(res => res.json())` | `main.js`, `service.js`, `cashier.js` |
| 6 | [Hành vi bất đồng bộ của Promise / `.then()`](#6-hành-vi-bất-đồng-bộ-asynchronous-của-promise--then) | Tại sao không đọc được `data` ở dòng ngay sau `fetch()` | `main.js`, `service.js`, `cashier.js` |
| 7 | [Thao tác DOM (chọn, tạo, gắn, sửa nội dung, class)](#7-thao-tác-dom-chọn-tạo-gắn-sửa-nội-dung-và-class) | `getElementById`, `createElement`, `append`, `textContent` | Tất cả file JS |
| 8 | [Sự kiện, Event Delegation, `e.preventDefault()`, `dataset`](#8-sự-kiện-events-event-delegation-epreventdefault-và-dataset) | `e.target.closest('.add-dish')`, `box.dataset.max` | `service.js`, `cashier.js`, `main.js`, `admin/grn.html`, `admin/stats.html` |
| 9 | [Object, Array & các kiểu vòng lặp](#9-làm-việc-với-object-array-và-vòng-lặp) | `for...in`, `for...of`, `Object.values().reduce()`, `.map()`, `.forEach()` | `main.js`, `service.js`, `cashier.js`, `draw.js`, `admin/grn.html` |
| 10 | [Toán tử, ép kiểu, kiểm tra số & định dạng](#10-toán-tử-ép-kiểu-kiểm-tra-số-và-định-dạng) | `===`, `??`, `\|\|`, `parseInt`, `Number.isInteger`, `isNaN`, `toLocaleString('en')` | `service.js`, `cashier.js`, `draw.js`, `admin/grn.html` |
| 11 | [Hộp thoại & điều hướng trình duyệt](#11-hộp-thoại-và-điều-hướng-trình-duyệt) | `alert()`, `confirm()`, `location.href`, `location.reload()` | `main.js`, `service.js`, `cashier.js` |
| 12 | [Tương tác với Chart.js (`new Chart`, `.destroy()`)](#12-tương-tác-với-thư-viện-chartjs) | `if (currentChart) currentChart.destroy();`, `new Chart(...)` | `draw.js`, `admin/index.html`, `admin/stats.html` |
| 13 | [Mẫu kiểm tra phần tử tồn tại (guard pattern)](#13-mẫu-kiểm-tra-tồn-tại-phần-tử-guard-pattern) | `if (box)`, `if (payBox)`, `if (!ctx \|\| ...)` | `service.js`, `cashier.js`, `draw.js`, `admin/stats.html` |

---

## 1. Khai báo biến (`const`, `let`, `null`) và truthy/falsy

*Nguồn: `eapp/static/js/service.js` (dòng 3–7, 27–28), `eapp/static/js/main.js` (dòng 3), `eapp/templates/admin/stats.html` (dòng 228)*

```javascript
const box = document.getElementById('order-box');
if (box) {
    const order = {};
    const MAX_QUANTITY = parseInt(box.dataset.max);
    const SERVICE_FEE = parseFloat(box.dataset.fee);
```

```javascript
let subtotal = 0;
let stt = 1;
```

```javascript
let currentChart = null;
```

**Giải thích từng phần:**
- `const`: dùng cho biến **không gán lại tham chiếu** (mặc định nên dùng `const` trước!).
  - **Hiểu lầm phổ biến của người mới:** `const order = {};` **không** có nghĩa là object `order` bất biến! Bạn không thể viết `order = { khác }`, nhưng **vẫn** thêm/sửa/xóa key bên trong (`order[d.id] = ...`, `delete order[id]`) hoàn toàn bình thường.
- `let`: dùng khi biến **cần gán lại giá trị mới** (`subtotal += ...`, `stt++`, `elements = ...`, `currentChart = drawChart(...)`).
- Quy ước đặt tên: `MAX_QUANTITY`, `SERVICE_FEE`, `CHART_COLORS` viết `IN_HOA_GACH_DUOI` để người đọc hiểu đó là hằng cấu hình.
- `null`: giá trị biểu thị "cố ý chưa có đối tượng nào" (`currentChart` lúc mới tải trang chưa vẽ biểu đồ nên là `null`).
- **Truthy / Falsy:** `if (box)` chạy khi `box` khác `null`/`undefined`/`0`/`''`/`false`/`NaN`. Trong `main.js:22`, `if (data.err_msg)` chỉ bật `alert` khi JSON có chuỗi lỗi khác rỗng.

---

## 2. Hàm thường, Arrow Function, tham số mặc định và `return` sớm

### 2.1. Hàm thường (`function ...`) vs Arrow Function (`=>`)

*Nguồn: `eapp/static/js/main.js` (dòng 2), `eapp/static/js/service.js` (dòng 1, 9–10, 156), `eapp/static/js/draw.js` (dòng 14, 18, 29, 44)*

```javascript
function updateUI(data) {
```

```javascript
const fmt = n => n.toLocaleString('en');
```

```javascript
const getTotalQty = () =>
    Object.values(order).reduce((sum, item) => sum + item.quantity, 0);
```

```javascript
const items = Object.keys(order).map(id => ({id: id, quantity: order[id].quantity}));
```

```javascript
function drawChart(data, labels, title, type = 'pie', canvasId = 'myChart', unit = '') {
```

**Giải thích từng dạng Arrow Function:**
- `() => ...`: 0 tham số (bắt buộc có `()`).
- `n => ...`: đúng 1 tham số (có thể lược `()`).
- `(sum, item) => sum + item.quantity`: 2 tham số trở lên (bắt buộc có `()`); không có `{}` nghĩa là **tự `return`** biểu thức bên phải.
- `id => ({id: id, quantity: order[id].quantity})`: **rất hay mắc lỗi!** Nếu muốn arrow function tự trả về **object literal `{...}`**, bắt buộc phải bọc thêm cặp ngoặc tròn **`({...})`**. Nếu quên `()`, JS tưởng `{` là mở thân hàm và báo lỗi/trả `undefined`!
- Trong `drawChart(..., type = 'pie', canvasId = 'myChart', unit = '')`: **tham số mặc định** (giống Python). Chỗ nào không truyền sẽ tự lấy giá trị mặc định.

### 2.2. Pattern `return` sớm (early return)

*Nguồn: `eapp/static/js/service.js` (dòng 14, 118, 149), `eapp/static/js/cashier.js` (dòng 38–42), `eapp/templates/admin/grn.html` (dòng 150)*

```javascript
if (!warnEl) return;
```

```javascript
if (totalQty === 0)
    return alert('Chưa chọn món nào!');
```

**Cơ chế & lý do dùng:**
- Trong JS, `return alert('...');` làm 2 việc cùng lúc: hiện hộp thoại báo lỗi **và thoát ngay khỏi hàm** (đỡ phải bọc cả phần code phía dưới vào `else { ... }` sâu nhiều tầng). (Giá trị trả về của `alert` là `undefined`, ở đây không ai dùng giá trị đó nên hoàn toàn ổn.)

---

## 3. Template literal (`` `...${biến}...` ``)

*Nguồn: `eapp/static/js/main.js` (dòng 30, 54, 78), `eapp/static/js/service.js` (dòng 64, 164), `eapp/static/js/draw.js` (dòng 32), `eapp/templates/admin/grn.html` (dòng 164–177)*

```javascript
fetch(`/api/cart/${id}`, {
```

```javascript
let e = document.getElementById(`cart${id}`);
```

```javascript
alert(`Đã lập hóa đơn #${data.invoice_id}. Tổng: ${fmt(data.total)} VNĐ. Chuyển cho thu ngân.`);
```

```javascript
tr.innerHTML = `
    <td class="grn-stt"></td>
    <td>
        ${opt.dataset.name}
        <input type="hidden" name="goods_id[]" value="${goodsSelect.value}">
    </td>
    ...
`;
```

**Giải thích:**
- Dùng dấu **backtick** `` ` `` (phím dưới `Esc`, **không** phải nháy đơn `'`), bên trong chèn biểu thức JS bất kỳ qua `${...}` — tương đương **f-string** của Python!
- Hỗ trợ chuỗi **nhiều dòng** tự nhiên (như đoạn HTML trong `admin/grn.html`), dễ đọc hơn rất nhiều so với nối chuỗi `'...' + bien + '...'`.

---

## 4. `fetch()` — gửi HTTP request và so sánh với `<form>` HTML

*Nguồn: `eapp/static/js/main.js` (dòng 13–21, 30–37, 49–51, 65–67, 79–82), `eapp/static/js/service.js` (dòng 158–162), `eapp/static/js/cashier.js` (dòng 45–49, 64)*

```javascript
fetch('/api/carts', {
    method: 'post',
    body: JSON.stringify({
        'id': id
    }),
    headers: {
        'Content-Type': 'application/json'
    }
}).then(res => res.json()).then(data => {
    if (data.err_msg)
        alert(data.err_msg);
    else
        updateUI(data);
});
```

```javascript
fetch(`/api/cart/${id}`, {
    method: 'put',
    body: JSON.stringify({
        'quantity': obj.value
    }),
    headers: {
        'Content-Type': 'application/json'
    }
})
```

```javascript
fetch(`/cashier/api/online/${invoiceId}/ship`, {method: 'post'})
```

**Giải thích từng tùy chọn của `fetch(url, options)`:**
- `url`: đường dẫn API Flask trên cùng server (vd `/api/carts`, `/service/api/invoices`).
- `method`: phương thức HTTP (`'post'`, `'put'`, `'delete'`; nếu bỏ qua sẽ mặc định `'get'`). Phải khớp `methods=[...]` ở route Flask tương ứng!
- `headers: {'Content-Type': 'application/json'}`: báo cho Flask biết `body` đang gửi là chuỗi JSON (nếu quên dòng này, `request.get_json()` ở Flask không nhận đúng dữ liệu JSON!).
- `body`: dữ liệu gửi đi (chỉ dùng cho `post`/`put`), ở đây là chuỗi JSON. Những API không cần dữ liệu phụ (như `/api/pay` hay `/ship`) có thể bỏ `body` và `headers`.

**So sánh `fetch()` vs `<form method="post">` truyền thống:**

| Tiêu chí | HTML `<form method="post">` (`login.html`, `register.html`, `add_staff.html`, `goods.html`, `grn.html`) | `fetch()` (`main.js`, `service.js`, `cashier.js`) |
|---|---|---|
| Tải lại trang? | **Có** — trình duyệt tải lại nguyên trang HTML mới. | **Không** — chạy ngầm nền (AJAX), chỉ cập nhật đúng chỗ cần đổi (như số lượng trên badge giỏ hàng). |
| HTTP method hỗ trợ | Chỉ `GET` và `POST`. | Đầy đủ `GET`, `POST`, `PUT`, `DELETE`. |
| Định dạng dữ liệu gửi | `application/x-www-form-urlencoded` (hoặc `multipart/form-data` khi upload file). | `application/json` (rất gọn khi gửi danh sách món `items: [...]`). |
| Phản hồi từ Flask | HTML (`render_template`) hoặc `redirect` + `flash()`. | JSON (`{'status': ..., 'err_msg': ...}`). |

**Vì sao CafePooly dùng cả hai?** Trang đăng nhập/đăng ký, upload ảnh nhân viên (`multipart/form-data`), kiểm kê kho, phiếu nhập hàng hợp với `<form>` chuẩn + `flash()`. Còn thao tác thêm/sửa/xóa giỏ hàng, lập hóa đơn, thanh toán cần mượt, không tải lại trang → dùng `fetch()`.

---

## 5. Vòng tròn dữ liệu `JSON.stringify()` ↔ Flask ↔ `res.json()`

*Nguồn: `eapp/static/js/service.js` (dòng 156–163), đối chiếu `eapp/blueprints/service.py` (dòng 37–39)*

```javascript
const items = Object.keys(order).map(id => ({id: id, quantity: order[id].quantity}));

fetch('/service/api/invoices', {
    method: 'post',
    body: JSON.stringify({items: items}),
    headers: {'Content-Type': 'application/json'}
}).then(res => res.json()).then(data => {
    if (data.status === 200) { ... }
    else { ... }
});
```

**Đường đi khép kín của dữ liệu:**
1. JS có object `{items: [{id: "1", quantity: 2}]}`. HTTP body chỉ truyền được **văn bản/byte**, không truyền được object sống của JS → gọi **`JSON.stringify(...)`** để biến nó thành chuỗi `'{"items":[{"id":"1","quantity":2}]}'`.
2. Flask nhận chuỗi đó, nhờ header `'Content-Type': 'application/json'`, gọi `request.get_json(silent=True)` (`service.py:37`) để giải mã ngược thành **dict Python**.
3. Flask xử lý DB rồi `return {'status': 200, 'invoice_id': invoice.id, 'total': invoice.total}` → tự đóng gói thành chuỗi JSON trả về (hoặc `{'status': 400, 'err_msg': '...'}` nếu decorator `@handle_api_errors` bắt được `ValueError`).
4. JS nhận đối tượng HTTP `res` (`Response`), gọi **`res.json()`** để đọc body văn bản và giải mã ngược thành **object JS** `data`!
5. Nhánh `if (data.status === 200)` / `if (data.err_msg)` đọc đúng các key Flask trả về.

> **Lưu ý tinh tế trong `main.js`:** các route giỏ hàng ở `routes/cart.py` trả `utils.count_cart(cart)` (`{'total_amount': ..., 'total_quantity': ...}`, **không có key `status`**) khi thành công, còn khi lỗi `@handle_api_errors` mới thêm `err_msg`. Vì vậy `addToCart()` và `updateCart()` kiểm tra `if (data.err_msg)` chứ không kiểm tra `data.status === 200`!

---

## 6. Hành vi bất đồng bộ (Asynchronous) của Promise / `.then()`

*Nguồn: `eapp/static/js/main.js` (dòng 12–27)*

```javascript
function addToCart(id) {
    fetch('/api/carts', {
        ...
    }).then(res => res.json()).then(data => {
        if (data.err_msg)
            alert(data.err_msg);
        else
            updateUI(data);
    });
}
```

**Vì sao KHÔNG dùng được giá trị trả về ngay ở dòng tiếp theo?**
- Request mạng tốn thời gian (vài chục đến vài trăm mili-giây). JS chạy đơn luồng trên trình duyệt nên nếu "đứng chờ" mạng, cả trang web sẽ bị đơ (không cuộn, không bấm nút được).
- Vì thế `fetch(...)` **trả về ngay lập tức một `Promise`** ("lời hứa sẽ có kết quả sau") rồi chạy tiếp các dòng bên dưới mà chưa có `data`.
- **Vì sao có tới HAI `.then()`?**
  - `.then()` thứ nhất chạy khi header phản hồi HTTP về tới (`res`); lúc này body có thể chưa tải xong, nên `res.json()` cũng trả về **một `Promise` khác**!
  - `.then()` thứ hai mới thực sự nhận object JS hoàn chỉnh `data`.
- Mọi thao tác phụ thuộc `data` (`updateUI(data)`, `alert(...)`, `location.href = ...`, `location.reload()`) **bắt buộc đặt bên trong `.then(...)` thứ hai**. Nếu viết `updateUI(data)` ở ngoài ngay dưới `fetch()`, JS sẽ báo `ReferenceError: data is not defined` hoặc chạy khi chưa có kết quả.
- Dự án dùng chuỗi `.then()` (Promise chaining) truyền thống thay vì `async`/`await` (cả hai chạy cùng cơ chế Promise bên dưới).

---

## 7. Thao tác DOM (chọn, tạo, gắn, sửa nội dung và class)

### 7.1. Chọn phần tử

| Cú pháp | Ví dụ thật | File | Trả về |
|---|---|---|---|
| `document.getElementById(id)` | `document.getElementById('order-box')` | `service.js:3` | 1 phần tử duy nhất (hoặc `null` nếu không có). |
| `document.querySelectorAll(css)` | `document.querySelectorAll('.cart-counter, .cart-quantity')` | `main.js:3`, `cashier.js:29` | `NodeList` (dùng được `.forEach()` và `for...of`, **tĩnh**). |
| `document.getElementsByClassName(cls)` | `document.getElementsByClassName('cart-amount')` | `main.js:7` | `HTMLCollection` (**sống** — tự cập nhật khi DOM đổi; dùng `for...of`). |
| `el.querySelector(css)` / `el.querySelectorAll(css)` | `tr.querySelector('button')`, `bodyEl.querySelectorAll('tr:not(#grn-empty)')` | `admin/grn.html:134, 179` | Tìm **bên trong** phần tử `el` thay vì cả trang. |

### 7.2. Tạo, thêm và xóa nút HTML

*Nguồn: `eapp/static/js/service.js` (dòng 34–90), `eapp/templates/admin/grn.html` (dòng 160–181)*

```javascript
const tr = document.createElement('tr');
...
qtyCell.appendChild(qty);
...
tr.append(sttCell, name, unitCell, priceCell, qtyCell, amount, delCell);
body.appendChild(tr);
```

```javascript
const emptyRow = document.getElementById('grn-empty');
if (emptyRow) emptyRow.remove();
```

- `document.createElement('tr')`: tạo thẻ mới trong bộ nhớ (chưa hiện lên màn hình cho tới khi gắn vào DOM).
- `appendChild(node)`: gắn **1** node con (cách cũ). `append(a, b, c, ...)`: gắn **nhiều** node một lúc (cách hiện đại, rất gọn khi ghép 7 ô `<td>` của bảng hóa đơn!).
- `.remove()`: gỡ thẳng phần tử khỏi DOM (thay cho cách ẩn `e.style.display = 'none'` ở `main.js:55`).

### 7.3. `textContent` vs `innerText` vs `innerHTML`

*Nguồn: `eapp/static/js/main.js` (dòng 5, 9), `eapp/static/js/service.js` (dòng 16, 26, 37, 81, 111), `eapp/templates/admin/grn.html` (dòng 164–177)*

- `textContent` (`service.js`, `cashier.js`, `grn.html`): chèn **văn bản thuần**, không phân tích HTML, nhanh và **chống XSS**.
- `innerText` (`main.js`, `service.js`): cũng chèn văn bản thuần nhưng tính đến CSS đang hiển thị (ẩn/xuống dòng).
- `innerHTML` (`del.innerHTML = '&times;'`, `body.innerHTML = ''`, `tr.innerHTML = ...` ở `grn.html`): phân tích chuỗi **thành thẻ HTML thật**! Dùng tiện để xóa sạch bảng (`body.innerHTML = ''`) hoặc chèn ký hiệu `&times;` (`×`).
  - *Lưu ý bảo mật nhỏ:* ở `admin/grn.html:167`, `${opt.dataset.name}` chèn trực tiếp vào `tr.innerHTML` — an toàn hơn nếu tạo `<td>` rồi gán `.textContent` giống `service.js`, phòng trường hợp tên nguyên liệu chứa ký tự `<script>` hoặc `<`.

### 7.4. Thay đổi class, ẩn/hiện & đọc `<select>`

*Nguồn: `eapp/static/js/service.js` (dòng 17, 20, 99), `eapp/static/js/main.js` (dòng 55), `eapp/templates/admin/grn.html` (dòng 142)*

```javascript
warnEl.classList.remove('d-none');
...
warnEl.classList.add('d-none');
```

```javascript
totalQtyEl.className = totalQty > MAX_QUANTITY ? 'text-danger' : '';
```

```javascript
e.style.display = 'none';
```

```javascript
const opt = goodsSelect.options[goodsSelect.selectedIndex];
unitInput.value = opt ? (opt.dataset.unit || '') : '';
```

- `classList.add()` / `.remove()`: chỉ thêm/gỡ **1 class cụ thể** (giữ nguyên các class khác như `text-danger small fw-bold` trên `#qty-warning`).
- `className = ...`: **ghi đè toàn bộ** thuộc tính `class` — hợp khi thẻ chỉ có 1 class màu.
- `goodsSelect.options[goodsSelect.selectedIndex]`: lấy đúng thẻ `<option>` đang được chọn để đọc các thuộc tính `data-name`, `data-unit` gắn kèm.

---

## 8. Sự kiện (Events), Event Delegation, `e.preventDefault()` và `dataset`

### 8.1. Ba cách gắn sự kiện trong dự án

| Cách | Ví dụ thật | File | Đặc điểm |
|---|---|---|---|
| **Inline trong HTML** | `onclick="addToCart({{ d.id }})"`, `onblur="updateCart({{ c.id }}, this)"` | `index.html:16`, `cart.html:23` | `this` trong inline handler trỏ tới **chính thẻ `<input>`** đang mất tiêu điểm (blur), nhờ đó JS đọc được `obj.value`. |
| **Gán thuộc tính DOM** | `qty.onchange = () => { ... }`, `del.onclick = () => { ... }` | `service.js:56, 82, 139, 145` | Gọn khi tạo nút động trong `renderOrder()`; lưu ý chỉ gắn được **1** hàm cho mỗi sự kiện. |
| **`addEventListener`** | `cashInput.addEventListener('input', updateChange);`, `window.addEventListener('load', ...)` | `cashier.js:27,30,36`, `admin/stats.html:247`, `admin/grn.html:141` | Cách chuẩn hiện đại: gắn được **nhiều** handler cho cùng 1 sự kiện. Sự kiện `'input'` chạy ngay từng phím gõ (nhanh hơn `'change'`/`'blur'`). |

### 8.2. Event Delegation (`e.target.closest('.add-dish')`)

*Nguồn: `eapp/static/js/service.js` (dòng 134–137)*

```javascript
document.addEventListener('click', e => {
    const btn = e.target.closest('.add-dish');
    if (btn) addDish(btn.dataset);
});
```

**Cơ chế & lý do dùng:**
- Trang lập hóa đơn có thể có hàng chục nút món (`.add-dish`). Thay vì lặp gắn `addEventListener` cho từng nút, ta gắn **duy nhất 1** listener lên `document` (lợi dụng cơ chế sự kiện **nổi bọt — event bubbling** từ thẻ con lên cha).
- Vì sao cần `.closest('.add-dish')`? Bên trong `<button class="add-dish">` còn có 2 thẻ `<div>` con (tên món và giá). Khi người dùng bấm vào dòng chữ giá tiền, `e.target` là thẻ `<div>` chứ không phải `<button>`! `.closest('.add-dish')` đi ngược lên tìm đúng tổ tiên `<button>` có class `.add-dish` (nếu bấm ra chỗ trống ngoài nút sẽ trả `null`).

### 8.3. `e.preventDefault()`

*Nguồn: `eapp/templates/admin/grn.html` (dòng 194–199)*

```javascript
formEl.addEventListener('submit', function (e) {
    if (bodyEl.querySelectorAll('input[name="goods_id[]"]').length === 0) {
        e.preventDefault();
        showErr('Phiếu nhập chưa có nguyên liệu nào!');
    }
});
```

Khi bấm `<button type="submit">`, hành vi mặc định của trình duyệt là gửi form lên server ngay. `e.preventDefault()` **hủy hành vi mặc định đó** để chặn gửi phiếu nhập trống và hiện thông báo đỏ ngay tại chỗ!

### 8.4. Đọc `data-*` bằng `.dataset`

*Nguồn: `eapp/static/js/service.js` (dòng 6–7, 136), `eapp/static/js/cashier.js` (dòng 4–5, 31)*

```javascript
const MAX_QUANTITY = parseInt(box.dataset.max);
const SERVICE_FEE = parseFloat(box.dataset.fee);
```

```javascript
cashInput.value = btn.dataset.amount;
```

Mọi thuộc tính HTML bắt đầu bằng `data-` đều tự động xuất hiện trong object `element.dataset` (vd `data-max="10"` → `box.dataset.max` là chuỗi **`"10"`**). Lưu ý: **giá trị trong `dataset` luôn là chuỗi (`string`)**, nên cần `parseInt(...)`/`parseFloat(...)` trước khi tính toán cộng/nhân!

---

## 9. Làm việc với Object, Array và vòng lặp

### 9.1. Dùng Object như dictionary & `delete`

*Nguồn: `eapp/static/js/service.js` (dòng 5, 122–130, 83, 140)*

```javascript
if (order[d.id])
    order[d.id].quantity += 1;
else
    order[d.id] = {
        name: d.name,
        unit: d.unit || 'ly',
        price: parseFloat(d.price),
        quantity: 1
    };
```

```javascript
delete order[id];
```

- `order` đóng vai trò bản đồ `mã_món → thông_tin_món` (truy cập nhanh `O(1)` không cần tìm tuyến tính trong mảng).
- `delete order[id]` gỡ hẳn cặp key-value đó khỏi object (vd khi bấm nút `×` xóa món hoặc bấm "Làm lại").

### 9.2. `for ... in` vs `for ... of`

*Nguồn: `eapp/static/js/service.js` (dòng 30, 140), `eapp/static/js/main.js` (dòng 4, 8)*

```javascript
for (const id in order) {
    const line = order[id];
```

```javascript
for (let e of elements)
    e.innerText = data.total_quantity;
```

- **`for ... in`**: lặp qua các **tên key (chuỗi)** của object (`order`).
- **`for ... of`**: lặp qua từng **phần tử giá trị** của `Array`, `NodeList`, `HTMLCollection` (`elements`). Không nhầm hai loại này: dùng `for...in` trên `NodeList` sẽ vô tình lặp cả các thuộc tính như `length`, `item`!

### 9.3. `Object.values()`, `Object.keys()`, `.reduce()`, `.map()`, `.forEach()`

*Nguồn: `eapp/static/js/service.js` (dòng 9–10, 156), `eapp/static/js/draw.js` (dòng 18), `eapp/static/js/cashier.js` (dòng 29), `eapp/templates/admin/grn.html` (dòng 135)*

```javascript
const getTotalQty = () =>
    Object.values(order).reduce((sum, item) => sum + item.quantity, 0);
```

```javascript
const items = Object.keys(order).map(id => ({id: id, quantity: order[id].quantity}));
```

```javascript
const colors = data.map((_, i) => CHART_COLORS[i % CHART_COLORS.length]);
```

```javascript
rows.forEach((row, index) => {
    const cell = row.querySelector('.grn-stt');
    if (cell) cell.textContent = index + 1;
});
```

**Giải thích từng phương thức:**
- `Object.values(order)` / `Object.keys(order)`: biến object thành mảng các giá trị / mảng các key để gọi được phương thức mảng.
- `.reduce((sum, item) => sum + item.quantity, 0)`: "gấp" cả mảng thành **1 con số duy nhất** (tổng số lượng), bắt đầu tích lũy từ `0`.
- `.map(...)`: biến đổi từng phần tử thành một phần tử mới (cùng độ dài mảng). Ở `draw.js:18`, tham số đầu `_` là quy ước "không dùng giá trị này, chỉ cần chỉ số `i`"; toán tử `%` (chia lấy dư) xoay vòng bảng 10 màu `CHART_COLORS` không bao giờ vượt chỉ số!
- `.forEach(...)`: duyệt qua từng phần tử để thực hiện tác vụ (không tạo mảng mới) — dùng để đánh lại số thứ tự STT sau khi xóa 1 dòng phiếu nhập.

---

## 10. Toán tử, ép kiểu, kiểm tra số và định dạng

| Cú pháp | Ví dụ thật | File | Giải thích & lưu ý |
|---|---|---|---|
| `===` / `!==` | `data.status === 200`, `totalQty === 0`, `confirm(...) === true` | `main.js:48,57,68`, `service.js:148` | So sánh **chặt** cả giá trị lẫn kiểu (`'200' === 200` là `false`). Nên dùng thay cho `==`. |
| `??` (nullish coalescing) | `const value = context.raw ?? 0;` | `draw.js:30` | Chỉ dùng giá trị bên phải (`0`) khi bên trái là **`null` hoặc `undefined`** (khác với `\|\|` vốn thay cả số `0` hoặc `''`). |
| `\|\|` (fallback) | `unit: d.unit \|\| 'ly'` | `service.js:127` | Nếu `d.unit` rỗng (`''`/`null`/`undefined`) thì lấy `'ly'`. |
| `? :` (ternary) | `unit ? \`${context.label}: ${formatted} ${unit}\` : \`${context.label}: ${formatted}\`` | `draw.js:32` | Điều kiện 1 dòng: `điều_kiện ? đúng : sai`. |
| `parseInt` / `parseFloat` | `parseInt(box.dataset.max)`, `parseFloat(cashInput.value)` | `service.js:6–7`, `cashier.js:5,11` | Chuyển chuỗi sang số nguyên / số thực (lưu ý `parseFloat('')` trả `NaN`). |
| `Number()` + `Number.isInteger()` | `const raw = Number(qty.value); if (!Number.isInteger(raw) \|\| raw < 1)` | `service.js:57,60`, `admin/grn.html:156–157` | Kiểm tra chặt số nguyên (chặn cả `'2.5'`, `'abc'`, `''` — vì `Number('2.5')` không phải số nguyên). |
| `isNaN()` | `if (isNaN(cash))` | `cashier.js:12,37` | Kiểm tra ô tiền khách đưa có trống hoặc không phải số (`NaN`). |
| `Math.max()` / `Math.abs()` | `Math.max(0, MAX_QUANTITY - otherTotal)`, `Math.abs(diff)` | `service.js:63`, `cashier.js:19` | Chặn số âm / lấy trị tuyệt đối tiền còn thiếu. |
| `n.toLocaleString('en')` | `data.total_amount.toLocaleString('en')` | `main.js:9`, `service.js:1`, `cashier.js:8`, `draw.js:31,44` | Định dạng `25000` → `'25,000'`. Chọn locale `'en'` để dùng dấu **phẩy** ngăn cách hàng nghìn đồng bộ với `"{:,.0f}"` phía Python/Jinja2! |
| `stt++` | `sttCell.textContent = stt++;` | `service.js:37` | Toán tử tăng **sau** (post-increment): gán giá trị `stt` hiện tại vào ô trước, sau đó mới tăng `stt` lên 1. |

---

## 11. Hộp thoại và điều hướng trình duyệt

*Nguồn: `eapp/static/js/main.js` (dòng 23, 40, 48, 58, 69–70, 84–85), `eapp/static/js/cashier.js` (dòng 51–52, 60, 67)*

- `alert(msg)`: hiện hộp thoại thông báo chỉ có nút **OK** (chặn tạm thời cho tới khi người dùng bấm OK).
- `confirm(msg)`: hiện hộp thoại **OK / Cancel**, trả về `true` (bấm OK) hoặc `false` (bấm Cancel) — dùng để hỏi xác nhận trước khi xóa giỏ, đặt hàng, thanh toán, đánh dấu đã giao.
- `location.href = '/my-orders'`: chuyển trình duyệt sang trang khác (tương đương người dùng bấm link).
- `location.reload()`: tải lại đúng trang hiện tại (dùng khi giỏ hàng về 0 để hiện dòng "Chưa có món nào", khi thanh toán online xong để đổi badge, hoặc khi `updateCart` bị lỗi để trả ô số lượng về số cũ trong session!).

---

## 12. Tương tác với thư viện Chart.js

*Nguồn: `eapp/static/js/draw.js` (dòng 21–64), `eapp/templates/admin/index.html` (dòng 36–38), `eapp/templates/admin/stats.html` (dòng 228–252)*

```javascript
    return new Chart(ctx, {
        type: type,
        data: {
            labels: labels,
            datasets: [{
                label: title,
                data: data,
                borderWidth: 1,
                borderColor: '#fff',
                backgroundColor: colors,
            }]
        },
        options: options,
    });
```

```javascript
        if (currentChart) currentChart.destroy();
        currentChart = drawChart(data, labels, title, chartType, 'statsChart', unit);
```

```javascript
    window.addEventListener('load', function () {
        renderStatsChart();
        const typeEl = document.getElementById('chart-type');
        const metricEl = document.getElementById('chart-metric');
        if (typeEl) typeEl.addEventListener('change', renderStatsChart);
        if (metricEl) metricEl.addEventListener('change', renderStatsChart);
    });
```

**Giải thích những điểm cốt lõi:**
- `new Chart(ctx, { ... })`: từ khóa `new` khởi tạo một biểu đồ mới gắn vào thẻ `<canvas id="myChart">` / `<canvas id="statsChart">` và trả về đối tượng biểu đồ.
- **Vì sao cần `if (currentChart) currentChart.destroy();`?** Trong Chart.js, không thể vẽ biểu đồ mới đè thẳng lên `<canvas>` đã có biểu đồ cũ (Chart.js sẽ báo lỗi `Canvas is already in use`!). Phải gọi `.destroy()` hủy bản cũ trước khi vẽ lại khi người dùng đổi dropdown "Số lượng / Doanh thu" hoặc "Biểu đồ tròn / cột / đường".
- `options.scales` chỉ gán cho biểu đồ cột/đường (`if (!isPieLike)`) vì biểu đồ tròn (`pie`/`doughnut`) không có trục X/Y.
- `tooltip.callbacks.label` và `ticks.callback`: truyền **hàm callback** để Chart.js tự gọi lại mỗi khi cần định dạng con số hiển thị trên trục Y hoặc khung chú thích khi rê chuột vào biểu đồ (`150,000 VNĐ`).
- `window.addEventListener('load', ...)`: đợi toàn bộ trang và file CDN `chart.umd.min.js` tải xong rồi mới chạy `drawChart()` để tránh lỗi `Chart is not defined`.

---

## 13. Mẫu kiểm tra tồn tại phần tử (guard pattern)

*Nguồn: `eapp/static/js/service.js` (dòng 3–4), `eapp/static/js/cashier.js` (dòng 1–3), `eapp/static/js/draw.js` (dòng 15–16), `eapp/templates/admin/stats.html` (dòng 233)*

```javascript
const box = document.getElementById('order-box');
if (box) {
    ...
}
```

```javascript
const payBox = document.getElementById('pay-box');

if (payBox) {
    ...
}
```

```javascript
    const ctx = document.getElementById(canvasId);
    if (!ctx || !data || data.length === 0) return;
```

**Vì sao mẫu này rất quan trọng?**
- `cashier.js` dùng chung cho cả `cashier/pending.html` (không có `#pay-box`) và `cashier/pay.html` (có `#pay-box`).
- `service.js` dùng chung cho cả `service/new_invoice.html` (có `#order-box`) và `service/invoices.html` (không có `#order-box`).
- Nếu không bọc `if (box)` / `if (payBox)`, khi mở trang danh sách, câu lệnh `box.dataset.max` sẽ văng `TypeError: Cannot read properties of null` và làm dừng luôn các hàm phía sau (như `markShipped` trong `cashier.js`!).
- Lưu ý: `function markShipped(invoiceId)` ở `cashier.js:60` nằm **ngoài** khối `if (payBox)` nên vẫn luôn gọi được từ `onclick="markShipped(...)"` trên trang `pending.html`!
