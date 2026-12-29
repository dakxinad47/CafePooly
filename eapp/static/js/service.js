const fmt = n => n.toLocaleString('en');

const box = document.getElementById('order-box');
if (box) {
    const order = {};
    const MAX_QUANTITY = parseInt(box.dataset.max);
    const SERVICE_FEE = parseFloat(box.dataset.fee);

    const getTotalQty = () =>
        Object.values(order).reduce((sum, item) => sum + item.quantity, 0);

    function showQtyWarning(msg) {
        const warnEl = document.getElementById('qty-warning');
        if (!warnEl) return;
        if (msg) {
            warnEl.textContent = msg;
            warnEl.classList.remove('d-none');
        } else {
            warnEl.textContent = '';
            warnEl.classList.add('d-none');
        }
    }

    function renderOrder() {
        const body = document.getElementById('order-body');
        body.innerHTML = '';
        let subtotal = 0;
        let stt = 1;

        for (const id in order) {
            const line = order[id];
            subtotal += line.price * line.quantity;

            const tr = document.createElement('tr');

            const sttCell = document.createElement('td');
            sttCell.textContent = stt++;

            const name = document.createElement('td');
            name.textContent = line.name;

            const unitCell = document.createElement('td');
            unitCell.textContent = line.unit;

            const priceCell = document.createElement('td');
            priceCell.className = 'text-end';
            priceCell.textContent = fmt(line.price);

            const qtyCell = document.createElement('td');
            const qty = document.createElement('input');
            qty.type = 'number';
            qty.min = 1;
            qty.max = MAX_QUANTITY;
            qty.value = line.quantity;
            qty.className = 'form-control form-control-sm';
            qty.onchange = () => {
                const raw = Number(qty.value);
                const otherTotal = getTotalQty() - order[id].quantity;

                if (!Number.isInteger(raw) || raw < 1) {
                    alert('Số lượng phải là số nguyên lớn hơn 0!');
                } else if (otherTotal + raw > MAX_QUANTITY) {
                    const maxForItem = Math.max(0, MAX_QUANTITY - otherTotal);
                    const msg = `Tổng số món tối đa ${MAX_QUANTITY} phần! (Món này tối đa ${maxForItem} phần)`;
                    showQtyWarning(msg);
                    alert(msg);
                } else {
                    order[id].quantity = raw;
                    showQtyWarning('');
                }
                renderOrder();
            };
            qtyCell.appendChild(qty);

            const amount = document.createElement('td');
            amount.className = 'text-end';
            amount.textContent = fmt(line.price * line.quantity);

            const delCell = document.createElement('td');
            const del = document.createElement('button');
            del.className = 'btn btn-danger btn-sm';
            del.innerHTML = '&times;';
            del.onclick = () => {
                delete order[id];
                showQtyWarning('');
                renderOrder();
            };
            delCell.appendChild(del);

            tr.append(sttCell, name, unitCell, priceCell, qtyCell, amount, delCell);
            body.appendChild(tr);
        }

        const totalQty = getTotalQty();
        const hasItems = totalQty > 0;
        const totalQtyEl = document.getElementById('total-qty');
        if (totalQtyEl) {
            totalQtyEl.innerText = totalQty;
            totalQtyEl.className = totalQty > MAX_QUANTITY ? 'text-danger' : '';
        }
        if (totalQty > MAX_QUANTITY) {
            showQtyWarning(`Đã vượt quá giới hạn ${MAX_QUANTITY} phần/hóa đơn!`);
        } else if (totalQty === MAX_QUANTITY) {
            showQtyWarning(`Đã đạt tối đa ${MAX_QUANTITY} phần/hóa đơn.`);
        } else {
            showQtyWarning('');
        }

        const feeAmount = hasItems ? subtotal * SERVICE_FEE / 100 : 0;
        document.getElementById('subtotal').innerText = fmt(subtotal);
        document.getElementById('fee').innerText = fmt(feeAmount);
        document.getElementById('total').innerText = fmt(subtotal + feeAmount);
    }

    function addDish(d) {
        if (getTotalQty() + 1 > MAX_QUANTITY) {
            const msg = `Tổng số món mỗi hóa đơn tối đa ${MAX_QUANTITY} phần!`;
            showQtyWarning(msg);
            return alert(msg);
        }

        if (order[d.id])
            order[d.id].quantity += 1;
        else
            order[d.id] = {
                name: d.name,
                unit: d.unit || 'ly',
                price: parseFloat(d.price),
                quantity: 1
            };

        renderOrder();
    }

    document.addEventListener('click', e => {
        const btn = e.target.closest('.add-dish');
        if (btn) addDish(btn.dataset);
    });

    document.getElementById('clear-order').onclick = () => {
        for (const id in order) delete order[id];
        showQtyWarning('');
        renderOrder();
    };

    document.getElementById('submit-order').onclick = () => {
        const totalQty = getTotalQty();
        if (totalQty === 0)
            return alert('Chưa chọn món nào!');
        if (totalQty > MAX_QUANTITY) {
            const msg = `Tổng số món mỗi hóa đơn tối đa ${MAX_QUANTITY} phần!`;
            showQtyWarning(msg);
            return alert(msg);
        }

        const items = Object.keys(order).map(id => ({id: id, quantity: order[id].quantity}));

        fetch('/service/api/invoices', {
            method: 'post',
            body: JSON.stringify({items: items}),
            headers: {'Content-Type': 'application/json'}
        }).then(res => res.json()).then(data => {
            if (data.status === 200) {
                alert(`Đã lập hóa đơn #${data.invoice_id}. Tổng: ${fmt(data.total)} VNĐ. Chuyển cho thu ngân.`);
                for (const id in order) delete order[id];
                showQtyWarning('');
                renderOrder();
            } else {
                showQtyWarning(data.err_msg);
                alert(data.err_msg);
            }
        });
    };

    renderOrder();
}