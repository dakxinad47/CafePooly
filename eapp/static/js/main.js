// Cập nhật số lượng ở biểu tượng giỏ hàng (header) và tổng tiền / tổng số lượng ở trang giỏ hàng
function updateUI(data) {
    let elements = document.querySelectorAll('.cart-counter, .cart-quantity');
    for (let e of elements)
        e.innerText = data.total_quantity;

    elements = document.getElementsByClassName('cart-amount');
    for (let e of elements)
        e.innerText = data.total_amount.toLocaleString('en');
}

function addToCart(id) {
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
}

function updateCart(id, obj) {
    fetch(`/api/cart/${id}`, {
        method: 'put',
        body: JSON.stringify({
            'quantity': obj.value
        }),
        headers: {
            'Content-Type': 'application/json'
        }
    }).then(res => res.json()).then(data => {
        if (data.err_msg) {
            alert(data.err_msg);
            location.reload();      // trả ô số lượng về giá trị cũ
        } else
            updateUI(data);
    });
}

function deleteCart(id) {
    if (confirm('Bạn chắc chắn muốn xóa món này không?') === true) {
        fetch(`/api/cart/${id}`, {
            method: 'delete'
        }).then(res => res.json()).then(data => {
            updateUI(data);

            let e = document.getElementById(`cart${id}`);
            e.style.display = 'none';

            if (data.total_quantity === 0)
                location.reload();  // hết món thì hiện thông báo giỏ trống
        });
    }
}

function pay() {
    if (confirm('Bạn chắc chắn muốn đặt hàng không?') === true) {
        fetch('/api/pay', {
            method: 'post'
        }).then(res => res.json()).then(data => {
            if (data.status === 200) {
                alert('Đã tạo đơn chờ thanh toán! Vui lòng thanh toán trong 5 phút để hoàn tất.');
                location.href = '/my-orders';
            } else
                alert(data.err_msg);
        });
    }
}

function payOnlineOrder(invoiceId) {
    if (confirm(`Xác nhận thanh toán online cho đơn #${invoiceId}?`) === true) {
        fetch(`/api/orders/${invoiceId}/pay`, {
            method: 'post',
            headers: {'Content-Type': 'application/json'}
        }).then(res => res.json()).then(data => {
            if (data.status === 200) {
                alert(`Thanh toán online thành công cho đơn #${data.invoice_id}!`);
                location.reload();
            } else {
                alert(data.err_msg);
                location.reload();
            }
        });
    }
}

function payPendingOrder() {
    if (confirm('Xác nhận thanh toán online cho đơn hàng này?') === true) {
        fetch('/api/pending-order/pay', {
            method: 'post',
            headers: {'Content-Type': 'application/json'}
        }).then(res => res.json()).then(data => {
            if (data.status === 200) {
                alert(`Thanh toán thành công! Mã hóa đơn: #${data.invoice_id}`);
                location.reload();
            } else {
                alert(data.err_msg);
                location.reload();
            }
        });
    }
}

function cancelPendingOrder(confirmUser = true) {
    if (confirmUser && confirm('Bạn chắc chắn muốn hủy đơn chờ thanh toán này?') !== true)
        return;

    fetch('/api/pending-order/cancel', {
        method: 'post',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({force: confirmUser})
    }).then(res => res.json()).then(data => {
        if (data.cancelled) {
            alert('Đã hủy đơn chờ thanh toán (chưa lưu vào hệ thống).');
            location.reload();
        }
    });
}

function formatCountdown(totalSeconds) {
    const mins = Math.floor(totalSeconds / 60);
    const secs = totalSeconds % 60;
    return `${String(mins).padStart(2, '0')}:${String(secs).padStart(2, '0')}`;
}

function initPendingCountdown() {
    const timerEl = document.getElementById('pending-countdown');
    if (!timerEl) return;

    const initialSeconds = parseInt(timerEl.dataset.remaining, 10) || 0;
    let deadline = Date.now() + initialSeconds * 1000;
    let requesting = false;

    const intervalId = setInterval(() => {
        const remaining = Math.max(0, Math.ceil((deadline - Date.now()) / 1000));
        timerEl.textContent = formatCountdown(remaining);

        if (remaining <= 0 && !requesting) {
            requesting = true;
            const payBtn = document.getElementById('pay-pending-btn');
            const cancelBtn = document.getElementById('cancel-pending-btn');
            if (payBtn) payBtn.disabled = true;
            if (cancelBtn) cancelBtn.disabled = true;

            fetch('/api/pending-order/cancel', {
                method: 'post',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({force: false})
            }).then(res => res.json()).then(data => {
                if (data.cancelled) {
                    clearInterval(intervalId);
                    alert('Đơn chờ thanh toán đã bị hủy do quá hạn 5 phút (không lưu vào hệ thống).');
                    location.reload();
                } else if (data.remaining_seconds > 0) {
                    deadline = Date.now() + data.remaining_seconds * 1000;
                    if (payBtn) payBtn.disabled = false;
                    if (cancelBtn) cancelBtn.disabled = false;
                    requesting = false;
                } else {
                    clearInterval(intervalId);
                    location.reload();
                }
            }).catch(() => {
                setTimeout(() => {
                    requesting = false;
                }, 3000);
            });
        }
    }, 1000);

    timerEl.textContent = formatCountdown(initialSeconds);
}

document.addEventListener('DOMContentLoaded', initPendingCountdown);