from datetime import date
from sqlalchemy import Column, ForeignKey, Integer, Float, String, Boolean, Enum, Date
from enum import Enum as PyEnum, IntEnum
from sqlalchemy.orm import relationship
from flask_login import UserMixin

from eapp import db, app


# ==================== BASE CLASSES ====================

class BaseModel(db.Model):
    """Lớp cha của mọi bảng: khóa chính int tự tăng."""
    __abstract__ = True
    id = Column(Integer, primary_key=True, autoincrement=True)


class User:
    """
    <<interface>> User — không map vào bảng DB, chỉ khai báo "hợp đồng"
    mà Staff / Customer phải hiện thực (thực hiện qua đa kế thừa).
    """

    def dang_nhap(self):
        pass

    def tim_mon(self, tu_khoa=None):
        if tu_khoa:
            return Dish.query.filter(Dish.name.contains(tu_khoa)).all()
        return Dish.query.all()


# ==================== ENUM ====================

class Role(PyEnum):
    MANAGER = 1          # Manager
    CASHIER = 2          # Cashier
    SERVICE_STAFF = 3    # ServiceStaff
    WAREHOUSE_STAFF = 4  # WarehouseStaff


class InvoiceType(IntEnum):
    """Giá trị cho cột Invoice.type (int) — IntEnum vẫn lưu xuống DB là số nguyên thường."""
    OFFLINE = 1
    ONLINE = 2


# ==================== STAFF & PHAN QUYEN ====================

class Staff(BaseModel, UserMixin, User):
    __tablename__ = 'staff'

    username = Column(String(50), nullable=False, unique=True)
    name = Column(String(100), nullable=False)
    password = Column(String(100), nullable=False)
    avatar = Column(String(500), default="https://res.cloudinary.com/zezjptui/image/upload/v1796902307/main-sample.png")
    role = Column(Enum(Role), nullable=False, default=Role.SERVICE_STAFF)

    offline_invoices = relationship("OfflineInvoice", backref="staff", lazy=True)
    goods_receipt_notes = relationship("GoodsReceiptNote", backref="staff", lazy=True)

    __mapper_args__ = {
        'polymorphic_on': role,
        'polymorphic_identity': None,  # Staff là lớp trừu tượng, chỉ các lớp con được tạo thực tế
    }

    def get_id(self):  # tránh trùng id với Customer khi đăng nhập
        return f"staff:{self.id}"

    def __str__(self):
        return f"{self.id} - {self.name}"


class Cashier(Staff):
    __mapper_args__ = {'polymorphic_identity': Role.CASHIER}

    def xu_ly_thanh_toan(self, invoice):
        invoice.paid = True


class ServiceStaff(Staff):
    __mapper_args__ = {'polymorphic_identity': Role.SERVICE_STAFF}

    def lap_hoa_don(self):
        pass


class WarehouseStaff(Staff):
    __mapper_args__ = {'polymorphic_identity': Role.WAREHOUSE_STAFF}

    def cap_nhat_ton_kho(self):
        pass

    def ghi_nhan_pnh(self):
        pass


class Manager(Staff):
    __mapper_args__ = {'polymorphic_identity': Role.MANAGER}

    def thong_ke_doanh_thu(self):
        pass

    def cap_nhat_qui_dinh(self):
        pass

    def quan_ly_thuc_don(self):
        pass


# ==================== CUSTOMER ====================

class Customer(BaseModel, UserMixin, User):
    __tablename__ = 'customer'

    username = Column(String(50), nullable=False, unique=True)
    name = Column(String(100), nullable=False)
    password = Column(String(100), nullable=False)
    address = Column(String(255))
    phone = Column(String(15), nullable=False, unique=True)

    online_invoices = relationship("OnlineInvoice", backref="customer", lazy=True)

    def get_id(self):
        return f"customer:{self.id}"

    def __str__(self):
        return self.name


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


# ==================== POLICY ====================

class Policy(BaseModel):
    __tablename__ = 'policy'

    service_fee = Column(Float, default=0)
    max_quantity = Column(Integer, default=10)

    def __str__(self):
        return f"Policy#{self.id}"


# ==================== DRINK CATEGORY & DISH (Food / Drink) ====================

class DrinkCategory(BaseModel):
    __tablename__ = 'drink_category'

    name = Column(String(100), nullable=False, unique=True)

    drinks = relationship("Drink", backref="drink_category", lazy=True)

    def __str__(self):
        return self.name


class Dish(BaseModel):
    __tablename__ = 'dish'

    name = Column(String(100), nullable=False)
    price = Column(Float, default=0)
    image = Column(String(500))
    available = Column(Boolean, default=True)

    # Cột phân biệt Food / Drink
    type = Column(String(20), nullable=False)

    invoice_details = relationship("InvoiceDetails", backref="dish", lazy=True)

    __mapper_args__ = {
        'polymorphic_on': type,
        'polymorphic_abstract': True,  # Dish là lớp trừu tượng, chỉ Food/Drink được tạo thực tế
    }

    def __str__(self):
        return self.name


class Food(Dish):
    __tablename__ = 'food'
    id = Column(Integer, ForeignKey('dish.id'), primary_key=True)  # bảng riêng, join qua id
    goods_id = Column(Integer, ForeignKey('goods.id'), unique=True, nullable=False)  # giờ bắt buộc NOT NULL được
    __mapper_args__ = {'polymorphic_identity': 'food'}


class Drink(Dish):
    __tablename__ = 'drink'
    id = Column(Integer, ForeignKey('dish.id'), primary_key=True)
    drink_category_id = Column(Integer, ForeignKey('drink_category.id'), nullable=False)
    recipes = relationship("DrinkRecipe", backref="drink", lazy=True)
    __mapper_args__ = {'polymorphic_identity': 'drink'}


# ==================== GOODS & WAREHOUSE ====================

class Goods(BaseModel):
    __tablename__ = 'goods'

    name = Column(String(100), nullable=False)
    unit = Column(String(30), nullable=False)
    price = Column(Float, default=0)
    stock_quantity = Column(Integer, default=0)

    food = relationship("Food", backref="goods", uselist=False, lazy=True)
    grn_details = relationship("GRNDetails", backref="goods", lazy=True)
    drink_recipes = relationship("DrinkRecipe", backref="goods", lazy=True)

    def __str__(self):
        return self.name


class DrinkRecipe(BaseModel):
    __tablename__ = 'drink_recipe'

    recipe_quantity = Column(Float, nullable=False)

    goods_id = Column(Integer, ForeignKey('goods.id'), nullable=False)
    drink_id = Column(Integer, ForeignKey('drink.id'), nullable=False)


class GoodsReceiptNote(BaseModel):
    __tablename__ = 'goods_receipt_note'

    date = Column(Date, default=date.today)

    staff_id = Column(Integer, ForeignKey('staff.id'), nullable=False)
    grn_details = relationship("GRNDetails", backref="goods_receipt_note", lazy=True)

    def __str__(self):
        return f"GRN#{self.id}"


class GRNDetails(BaseModel):
    __tablename__ = 'grn_details'

    imported_quantity = Column(Integer, nullable=False)

    goods_receipt_note_id = Column(Integer, ForeignKey('goods_receipt_note.id'), nullable=False)
    goods_id = Column(Integer, ForeignKey('goods.id'), nullable=False)


# ==================== INVOICE & INVOICE DETAILS ====================

class Invoice(BaseModel):
    """
    Bảng cha (Joined Table Inheritance): chỉ chứa cột DÙNG CHUNG cho cả hóa
    đơn offline lẫn online. staff_id/customer_id KHÔNG còn nằm ở đây nữa —
    mỗi loại có bảng riêng (OfflineInvoice/OnlineInvoice bên dưới), tránh
    tình trạng 1 bảng có 2 cột luôn phải NULL chéo nhau.
    """
    __tablename__ = 'invoice'

    paid = Column(Boolean, default=False)
    date = Column(Date, default=date.today)
    total = Column(Float, default=0)

    # Cột định danh kiểu con (bắt buộc cho polymorphic mapping) — khớp với
    # ô "type : int" trên class diagram. Giá trị lấy từ InvoiceType ở trên.
    type = Column(Integer, nullable=False)

    invoice_details = relationship("InvoiceDetails", backref="invoice", lazy=True)

    __mapper_args__ = {
        'polymorphic_on': type,
        'polymorphic_identity': None,  # Invoice là lớp trừu tượng, chỉ Offline/Online được tạo thực tế
    }

    def tinh_tong_tien(self, service_fee=0):
        self.total = sum(ct.total for ct in self.invoice_details) + (service_fee or 0)
        return self.total

    def __str__(self):
        return str(self.id)


class OfflineInvoice(Invoice):
    """Bảng riêng của OfflineInvoice — chỉ chứa cột đặc thù: staff_id (bắt buộc NOT NULL)."""
    __tablename__ = 'offline_invoice'
    __mapper_args__ = {'polymorphic_identity': InvoiceType.OFFLINE}

    id = Column(Integer, ForeignKey('invoice.id'), primary_key=True)
    staff_id = Column(Integer, ForeignKey('staff.id'), nullable=False)

    def tinh_tien_thua(self, tien_nhap):
        return tien_nhap - self.total


class OnlineInvoice(Invoice):
    """Bảng riêng của OnlineInvoice — chỉ chứa cột đặc thù: customer_id (bắt buộc NOT NULL), shipped."""
    __tablename__ = 'online_invoice'
    __mapper_args__ = {'polymorphic_identity': InvoiceType.ONLINE}

    id = Column(Integer, ForeignKey('invoice.id'), primary_key=True)
    customer_id = Column(Integer, ForeignKey('customer.id'), nullable=False)
    shipped = Column(Boolean, default=False)


class InvoiceDetails(BaseModel):
    __tablename__ = 'invoice_details'

    quantity = Column(Integer, nullable=False, default=1)
    total = Column(Float, default=0)

    invoice_id = Column(Integer, ForeignKey('invoice.id'), nullable=False)
    dish_id = Column(Integer, ForeignKey('dish.id'), nullable=False)


if __name__ == '__main__':
    with app.app_context():
        db.create_all()

        # c1 =DrinkCategory(name='Cà Phê')
        # c2 =DrinkCategory(name='Trà')
        # c3 =DrinkCategory(name='Sinh Tố')
        # c4 =DrinkCategory(name='Nước Ép')
        # c5 =DrinkCategory(name='Coke')
        # db.session.add_all([c1,c2,c3,c4,c5])
        # db.session.commit()

        # d = Drink(name="Sữa Đá", price=25000,
        #          image="gdgd", available=1,drink_category_id=1)
        # db.session.add(d)
        # db.session.commit()