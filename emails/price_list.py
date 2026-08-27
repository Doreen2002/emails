import frappe
from frappe import _

@frappe.whitelist()
def get_customer_sales_orders(customer_name):
    try:
        # Retrieve sales orders for the specified customer
        sales_orders = frappe.db.get_all(
            "Sales Order",  # Doctype to query
            filters={"customer": customer_name},
            fields=["name", "transaction_date", "grand_total"],  # Specify relevant fields
            order_by="transaction_date desc",  # Order by latest orders
            limit=5  # Limit to recent 5 orders
        )
        return sales_orders

    except frappe.PermissionError:
        frappe.throw(_("You do not have permission to access this data"), frappe.PermissionError)

    except Exception as e:
        frappe.log_error(frappe.get_traceback(), _("Error in get_customer_sales_orders"))
        frappe.throw(_("An error occurred while fetching customer sales orders"))

