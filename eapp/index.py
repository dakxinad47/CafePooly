from flask import session

from eapp import admin, app, dao, login, utils  # noqa: F401
from eapp.blueprints.cashier import cashier_bp
from eapp.blueprints.service import service_bp
from eapp.decorators import home_url
from eapp.models import get_user_by_id
from eapp.routes import auth, cart, orders, shop  # noqa: F401

app.register_blueprint(service_bp)
app.register_blueprint(cashier_bp)


@app.context_processor
def common_attributes():
    # biến dùng chung cho mọi template (header.html cần categories và carts)
    return {
        'categories': dao.load_category(),
        'carts': utils.count_cart(session.get('cart')),
        'home_url': home_url,
        'max_quantity': dao.get_max_quantity(),
    }


@login.user_loader
def load_user(user_id):
    return get_user_by_id(user_id)


if __name__ == '__main__':
    with app.app_context():
        app.run(debug=True)
