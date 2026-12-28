const payBox = document.getElementById('pay-box');

if (payBox) {
    const invoiceId = payBox.dataset.id;
    const total = parseFloat(payBox.dataset.total);
    const cashInput = document.getElementById('cash-received');
    const changeEl = document.getElementById('change-amount');
    const fmt = n => n.toLocaleString('en');

    function updateChange() {
        const cash = parseFloat(cashInput.value);
        if (isNaN(cash)) {
            changeEl.textContent = '0';
            changeEl.className = '';
            return;
        }
        const diff = cash - total;
        if (diff < 0) {
            changeEl.textContent = `Còn thiếu ${fmt(Math.abs(diff))}`;
            changeEl.className = 'text-danger';
        } else {
            changeEl.textContent = fmt(diff);
            changeEl.className = 'text-success';
        }
    }

    cashInput.addEventListener('input', updateChange);

    document.querySelectorAll('.quick-cash').forEach(btn => {
        btn.addEventListener('click', () => {
            cashInput.value = btn.dataset.amount;
            updateChange();
        });
    });

    document.getElementById('confirm-pay').addEventListener('click', () => {
        const cash = parseFloat(cashInput.value);
        if (isNaN(cash))
            return alert('Vui lòng nhập số tiền khách đưa!');
        if (cash < total)
            return alert(`Tiền khách đưa chưa đủ! Cần ít nhất ${fmt(total)} VNĐ.`);
        if (!confirm(`Xác nhận thu ${fmt(total)} VNĐ cho hóa đơn #${invoiceId}?`))
            return;

        fetch(`/cashier/api/pay/${invoiceId}`, {
            method: 'post',
            body: JSON.stringify({cash_received: cash}),
            headers: {'Content-Type': 'application/json'}
        }).then(res => res.json()).then(data => {
            if (data.status === 200) {
                alert(`Thanh toán thành công hóa đơn #${data.invoice_id}!\nTiền thừa trả khách: ${fmt(data.change)} VNĐ.`);
                location.href = '/cashier/';
            } else {
                alert(data.err_msg);
            }
        });
    });
}

function markShipped(invoiceId) {
    if (!confirm(`Xác nhận đã giao đơn online #${invoiceId}?`))
        return;

    fetch(`/cashier/api/online/${invoiceId}/ship`, {method: 'post'})
        .then(res => res.json())
        .then(data => {
            if (data.status === 200)
                location.reload();
            else
                alert(data.err_msg);
        });
}
