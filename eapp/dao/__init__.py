from eapp.dao.base import (
    SYSTEM_ERROR_MSG,
    get_max_quantity,
    get_policy,
    get_service_fee,
    hash_password,
    transaction,
)
from eapp.dao.dish import (
    count_dish,
    filter_dish,
    get_dish_by_id,
    load_available_dishes,
    load_category,
    load_dish,
    load_featured_dishes,
)
from eapp.dao.invoice import (
    add_offline_invoice,
    add_online_invoice,
    get_offline_invoice_by_id,
    load_my_offline_invoices,
    load_online_invoices,
    load_paid_offline_invoices,
    load_pending_offline_invoices,
    mark_online_invoice_shipped,
    pay_offline_invoice,
    pay_online_invoice,
)
from eapp.dao.stats import (
    count_dish_by_category,
    stats_revenue_by_dishes,
    stats_revenue_by_time,
)
from eapp.dao.user import (
    add_customer,
    add_staff,
    authenticate,
    check_existing_phone,
    check_existing_username,
    get_staff_by_id,
    load_staff,
    update_staff,
)
