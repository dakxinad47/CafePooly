import hashlib
from datetime import date, datetime
import openpyxl

from eapp import app, db
from eapp.models import (
    Cashier,
    Customer,
    Dish,
    Drink,
    DrinkCategory,
    DrinkRecipe,
    Food,
    Goods,
    GoodsReceiptNote,
    GRNDetails,
    Invoice,
    InvoiceDetails,
    Manager,
    OfflineInvoice,
    OnlineInvoice,
    Policy,
    ServiceStaff,
    Staff,
    WarehouseStaff,
)

wb = openpyxl.load_workbook('cafedb_excel.xlsx')


def rows(name):
    """Đọc dữ liệu đến dòng trống đầu tiên, chỉ lấy đúng số cột có tiêu đề ở dòng 1."""
    ws = wb[name]
    ncols = sum(1 for cell in ws[1] if cell.value is not None)
    out = []
    for r in ws.iter_rows(min_row=2, max_col=ncols, values_only=True):
        if r[0] is None:
            break
        out.append(r)
    return out


def strip_text(v):
    return str(v).strip()


def parse_date(d):
    if isinstance(d, datetime):
        return d.date()
    if isinstance(d, date):
        return d
    return date.fromisoformat(str(d).strip())


def hash_pw(pw):
    return hashlib.md5(str(pw).strip().encode('utf-8')).hexdigest()


ROLE_CLS = {
    'Manager': Manager,
    'Cashier': Cashier,
    'ServiceStaff': ServiceStaff,
    'WarehouseStaff': WarehouseStaff,
}

with app.app_context():
    db.create_all()

    for sf, mq in rows('policy'):
        db.session.add(Policy(service_fee=sf, max_quantity=mq))

    staff = {}
    for role, u, n, p, a in rows('staff'):
        staff[u] = ROLE_CLS[role](username=u, name=n, password=hash_pw(p), avatar=a)
        db.session.add(staff[u])

    cust = {}
    for u, n, p, a, ph in rows('customer'):
        phone = strip_text(ph)
        cust[phone] = Customer(username=u, name=n, password=hash_pw(p), address=a, phone=phone)
        db.session.add(cust[phone])

    cat = {n: DrinkCategory(name=n) for (n,) in rows('drink_category')}
    db.session.add_all(cat.values())

    goods = {
        strip_text(n): Goods(name=strip_text(n), unit=u, price=p, stock_quantity=q)
        for n, u, p, q in rows('goods')
    }
    db.session.add_all(goods.values())

    dish = {}
    for n, p, img, av, cn in rows('drink'):
        name = strip_text(n)
        assert name not in dish, name
        dish[name] = Drink(name=name, price=p, image=img, available=bool(av), drink_category=cat[cn])
        db.session.add(dish[name])

    for n, p, img, av, gn in rows('food'):
        name = strip_text(n)
        dish[name] = Food(name=name, price=p, image=img, available=bool(av), goods=goods[strip_text(gn)])
        db.session.add(dish[name])

    for dn, gn, q in rows('drink_recipe'):
        db.session.add(DrinkRecipe(drink=dish[strip_text(dn)], goods=goods[strip_text(gn)], recipe_quantity=q))

    grn = {}
    for c, d, su in rows('goods_receipt_note'):
        assert isinstance(staff[su], WarehouseStaff), su
        grn[c] = GoodsReceiptNote(date=parse_date(d), staff=staff[su])
        db.session.add(grn[c])

    for c, gn, q in rows('grn_details'):
        db.session.add(GRNDetails(goods_receipt_note=grn[c], goods=goods[strip_text(gn)], imported_quantity=q))

    inv = {}
    for c, d, paid, t, su in rows('offline_invoice'):
        assert isinstance(staff[su], Cashier), su
        inv[c] = OfflineInvoice(date=parse_date(d), paid=bool(paid), total=t, staff=staff[su])
        db.session.add(inv[c])

    for c, d, paid, t, sh, ph in rows('online_invoice'):
        assert not (bool(sh) and not bool(paid)), f'{c}: chưa thanh toán thì không thể đã giao'
        inv[c] = OnlineInvoice(
            date=parse_date(d),
            paid=bool(paid),
            total=t,
            shipped=bool(sh),
            customer=cust[strip_text(ph)],
        )
        db.session.add(inv[c])

    # ===== INVOICE DETAILS =====
    for c, dn, q, t in rows('invoice_details'):
        item = dish[strip_text(dn)]
        qty = int(q)
        assert float(t) == item.price * qty, (c, dn, t, item.price * qty)
        db.session.add(InvoiceDetails(invoice=inv[c], dish=item, quantity=qty, total=float(t)))

    db.session.commit()

    # kiểm tra chéo tổng tiền từng hóa đơn
    for c, i in inv.items():
        if i.invoice_details:
            assert i.total == i.tinh_tong_tien(), c

    print({
        m.__name__: m.query.count()
        for m in [
            Staff, Customer, DrinkCategory, Goods, Dish, Food, Drink,
            DrinkRecipe, GoodsReceiptNote, GRNDetails, Invoice,
            OfflineInvoice, OnlineInvoice, InvoiceDetails, Policy,
        ]
    })