// Hóa đơn đang lập: { mã món: {name, price, quantity} }
const order = {};
const box = document.getElementById('order-box');
const MAX_QUANTITY = parseInt(box.dataset.max);
const SERVICE_FEE = parseFloat(box.dataset.fee);

const fmt = n => n.toLocaleString('en');

function renderOrder() {
    const body = document.getElementById('order-body');
    body.innerHTML = '';
    let subtotal = 0;

    for (const id in order) {
        const line = order[id];
        subtotal += line.price * line.quantity;

        const tr = document.createElement('tr');

        const name = document.createElement('td');
        name.textContent = line.name;            // textContent: tên món không bị hiểu thành HTML

        const qtyCell = document.createElement('td');
        const qty = document.createElement('input');
        qty.type = 'number';
        qty.min = 1;
        qty.max = MAX_QUANTITY;
        qty.value = line.quantity;
        qty.className = 'form-control';
        qty.onchange = () => {
            const q = parseInt(qty.value);
            if (q >= 1 && q <= MAX_QUANTITY) order[id].quantity = q;
            else alert(`Số lượng phải từ 1 đến ${MAX_QUANTITY}!`);
            renderOrder();
        };
        qtyCell.appendChild(qty);

        const amount = document.createElement('td');
        amount.textContent = fmt(line.price * line.quantity);

        const delCell = document.createElement('td');
        const del = document.createElement('button');
        del.className = 'btn btn-danger btn-sm';
        del.innerHTML = '&times;';
        del.onclick = () => { delete order[id]; renderOrder(); };
        delCell.appendChild(del);

        tr.append(name, qtyCell, amount, delCell);
        body.appendChild(tr);
    }

    const hasItems = Object.keys(order).length > 0;
    document.getElementById('subtotal').innerText = fmt(subtotal);
    document.getElementById('total').innerText = fmt(hasItems ? subtotal + SERVICE_FEE : 0);
}

function addDish(d) {
    if (order[d.id]) {
        if (order[d.id].quantity >= MAX_QUANTITY)
            return alert(`Mỗi món tối đa ${MAX_QUANTITY} phần!`);
        order[d.id].quantity += 1;
    } else
        order[d.id] = {name: d.name, price: parseFloat(d.price), quantity: 1};

    renderOrder();
}

// một sự kiện cho toàn bộ nút món (không cần gắn từng nút)
document.addEventListener('click', e => {
    const btn = e.target.closest('.add-dish');
    if (btn) addDish(btn.dataset);
});

document.getElementById('clear-order').onclick = () => {
    for (const id in order) delete order[id];
    renderOrder();
};

document.getElementById('submit-order').onclick = () => {
    if (Object.keys(order).length === 0)
        return alert('Chưa chọn món nào!');

    // chỉ gửi mã món và số lượng, giá do server tự lấy từ DB
    const items = Object.keys(order).map(id => ({id: id, quantity: order[id].quantity}));

    fetch('/service/api/invoices', {
        method: 'post',
        body: JSON.stringify({items: items}),
        headers: {'Content-Type': 'application/json'}
    }).then(res => res.json()).then(data => {
        if (data.status === 200) {
            alert(`Đã lập hóa đơn #${data.invoice_id}. Tổng: ${fmt(data.total)} VNĐ. Chuyển cho thu ngân.`);
            for (const id in order) delete order[id];
            renderOrder();
        } else
            alert(data.err_msg);
    });
};

renderOrder();