import hashlib
import openpyxl
from datetime import date
from eapp import app, db
from eapp.models import *

wb = openpyxl.load_workbook('cafedb_excel_sample.xlsx')
def rows(name):
    """Đọc các dòng dữ liệu, dừng ở dòng trống đầu tiên (bỏ qua phần Ghi chú)."""
    out = []
    for r in wb[name].iter_rows(min_row=2, values_only=True):
        if r[0] is None:
            break
        out.append(r)
    return out
S = lambda v: str(v).strip()


def hash_pw(pw):
    # phải giống cách băm trong dao.authenticate
    return hashlib.md5(str(pw).strip().encode('utf-8')).hexdigest()


ROLE_CLS = {'Manager': Manager, 'Cashier': Cashier, 'ServiceStaff': ServiceStaff, 'WarehouseStaff': WarehouseStaff}

with app.app_context():
    db.create_all()
    for sf, mq in rows('policy'): db.session.add(Policy(service_fee=sf, max_quantity=mq))
    staff = {}
    for role, u, n, p, a in rows('staff'):
        staff[u] = ROLE_CLS[role](username=u, name=n, password=hash_pw(p), avatar=a); db.session.add(staff[u])
    cust = {}
    for u, n, p, a, ph in rows('customer'):
        cust[S(ph)] = Customer(username=u, name=n, password=hash_pw(p), address=a, phone=S(ph)); db.session.add(cust[S(ph)])
    cat = {n: DrinkCategory(name=n) for (n,) in rows('drink_category')}; db.session.add_all(cat.values())
    goods = {S(n): Goods(name=S(n), unit=u, price=p, stock_quantity=q) for n, u, p, q in rows('goods')}; db.session.add_all(goods.values())
    dish = {}
    for n, p, img, av, gn in rows('food'):
        dish[S(n)] = Food(name=S(n), price=p, image=img, available=bool(av), goods=goods[S(gn)]); db.session.add(dish[S(n)])
    for n, p, img, av, cn in rows('drink'):
        assert S(n) not in dish, n
        dish[S(n)] = Drink(name=S(n), price=p, image=img, available=bool(av), drink_category=cat[cn]); db.session.add(dish[S(n)])
    for dn, gn, q in rows('drink_recipe'): db.session.add(DrinkRecipe(drink=dish[S(dn)], goods=goods[S(gn)], recipe_quantity=q))
    grn = {}
    for c, d, su in rows('goods_receipt_note'):
        assert isinstance(staff[su], WarehouseStaff), su
        grn[c] = GoodsReceiptNote(date=date.fromisoformat(d), staff=staff[su]); db.session.add(grn[c])
    for c, gn, q in rows('grn_details'): db.session.add(GRNDetails(goods_receipt_note=grn[c], goods=goods[S(gn)], imported_quantity=q))
    inv = {}
    for c, d, paid, t, su in rows('offline_invoice'):
        assert isinstance(staff[su], Cashier), su
        inv[c] = OfflineInvoice(date=date.fromisoformat(d), paid=bool(paid), total=t, staff=staff[su]); db.session.add(inv[c])
    for c, d, paid, t, sh, ph in rows('online_invoice'):
        inv[c] = OnlineInvoice(date=date.fromisoformat(d), paid=bool(paid), total=t, shipped=bool(sh), customer=cust[S(ph)]); db.session.add(inv[c])
    for c, dn, q, t in rows('invoice_details'):
        assert t == dish[S(dn)].price * q, (c, dn)
        db.session.add(InvoiceDetails(invoice=inv[c], dish=dish[S(dn)], quantity=q, total=t))
    db.session.commit()
    # kiểm tra chéo
    for c, i in inv.items():
        if i.invoice_details: assert i.total == i.tinh_tong_tien(), c
    print({m.__name__: m.query.count() for m in [Staff, Customer, DrinkCategory, Goods, Dish, Food, Drink, DrinkRecipe, GoodsReceiptNote, GRNDetails, Invoice, OfflineInvoice, OnlineInvoice, InvoiceDetails, Policy]})
    print(type(Staff.query.filter_by(username='cashier1').one()).__name__, Dish.query.filter(Dish.name=='Sinh tố xoài').one().drink_category)