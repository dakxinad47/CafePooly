// Cập nhật số lượng ở biểu tượng giỏ hàng (header) và tổng tiền / tổng số lượng ở trang giỏ hàng
function updateUI(data) {
    let elements = document.querySelectorAll('.cart-counter, .cart-quantity')
    for (let e of elements)
        e.innerText = data.total_quantity;

    elements = document.getElementsByClassName('cart-amount')
    for (let e of elements)
        e.innerText = data.total_amount.toLocaleString('en');
}

function addToCart(id) {
    fetch('/api/carts', {
        method: 'post',
        // Đóng gói biến JavaScript thành chuỗi JSON để truyền qua mạng.
        // Chỉ gửi id: tên và giá do server tự lấy từ DB
        body: JSON.stringify({
            'id': id
        }),
        // Báo cho Flask biết nội dung body là JSON để nó giải mã vào request.json
        headers: {
            'Content-Type': 'application/json'
        }
    }).then(res => res.json()).then(data => {
        if (data.status === 200)
            updateUI(data);
        else
            alert(data.err_msg);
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
        if (data.status === 200)
            updateUI(data);
        else {
            alert(data.err_msg);
            location.reload();      // trả ô số lượng về giá trị cũ
        }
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
                alert('Đặt hàng thành công! Mã hóa đơn: ' + data.invoice_id);
                location.href = '/my-orders';
            } else
                alert(data.err_msg)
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
            } else
                alert(data.err_msg);
        });
    }
}