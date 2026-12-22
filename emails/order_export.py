import frappe
import pandas as pd
from frappe.utils import nowdate
from datetime import datetime
import os
from html.parser import HTMLParser

class HTMLStripper(HTMLParser):
    def __init__(self):
        super().__init__()
        self.reset()
        self.fed = []

    def handle_data(self, d):
        self.fed.append(d)

    def get_data(self):
        return ''.join(self.fed)

def strip_html(html):
    s = HTMLStripper()
    s.feed(html or "")
    return s.get_data().strip()

@frappe.whitelist()
def export_order_to_excel(docname, doctype, packing_items=None):
    if doctype not in ["Sales Order", "Purchase Order"]:
        frappe.throw("Unsupported Doctype")

    if doctype == "Sales Order":
        parent_table = "Sales Order"
        child_table = "Sales Order Item"
        party_field = "customer"
        party_doctype = "Customer"
        party_label = "Client Name"
    else:
        parent_table = "Purchase Order"
        child_table = "Purchase Order Item"
        party_field = "supplier"
        party_doctype = "Supplier"
        party_label = "Supplier Name"

    # Get party name (e.g., EcoPackaging)
    party_name = frappe.db.get_value(parent_table, docname, party_field)
    if not party_name:
        frappe.throw(f"{party_field} not found for {doctype} {docname}")

    # Get internal supplier code (e.g., SUP-0001)
    supplier_code = ""
    if doctype == "Purchase Order":
        supplier_code = frappe.db.get_value("Supplier", party_name, "name") or "N/A"

    # Fetch Address
    address = frappe.db.sql("""
        SELECT addr.address_line1, addr.address_line2, addr.city, addr.country
        FROM `tabDynamic Link` dl
        JOIN `tabAddress` addr ON addr.name = dl.parent
        WHERE dl.link_doctype = %s AND dl.link_name = %s AND addr.disabled = 0
        ORDER BY addr.is_primary_address DESC, addr.creation DESC
        LIMIT 1
    """, (party_doctype, party_name), as_dict=True)

    address_str = "N/A"
    if address:
        addr = address[0]
        address_str = ", ".join(filter(None, [
            addr.get("address_line1"), addr.get("address_line2"),
            addr.get("city"), addr.get("country")
        ]))

    # Fetch Contact
    contact = frappe.db.sql("""
        SELECT c.first_name, c.last_name, c.phone
        FROM `tabDynamic Link` dl
        JOIN `tabContact` c ON c.name = dl.parent
        WHERE dl.link_doctype = %s AND dl.link_name = %s
        ORDER BY c.is_primary_contact DESC, c.creation DESC
        LIMIT 1
    """, (party_doctype, party_name), as_dict=True)

    contact_name = contact_phone = "N/A"
    if contact:
        c = contact[0]
        contact_name = " ".join(filter(None, [c.get("first_name"), c.get("last_name")]))
        contact_phone = c.get("phone") or "N/A"

    # Fetch items
    items = frappe.db.sql(f"""
        SELECT item.item_code, item.qty, item.description
        FROM `tab{child_table}` item
        JOIN `tab{parent_table}` doc ON doc.name = item.parent
        WHERE doc.name = %s
    """, (docname,), as_dict=True)

    if not items:
        frappe.throw("No items found for this order.")
    

    # Build metadata
    metadata = [
        [party_label, party_name],
        ["Address", address_str],
        ["Contact Person", contact_name],
        ["Phone", contact_phone],
        ["Order ID", docname],
        ["Date", nowdate()],
    ]

    # Add supplier code and manufacturing code for Purchase Order
    if doctype == "Purchase Order" and items:
        first_item_code = items[0]["item_code"]

        # Fetch manufacturing_code from Item Supplier table
        manufacturing_code = frappe.db.get_value(
            "Item Supplier",
            {"parent": first_item_code, "supplier": party_name},
            "manufacturing_code"
        ) or "N/A"

#        metadata.append(["Supplier Code", supplier_part_no])
#        metadata.append(["Manufacturing Code", manufacturing_code])

    # Prepare item rows
    item_rows = []
    for row in items:
        if packing_items:
            if row.get("item_code") not in packing_items:
                continue
        item_code = row.get("item_code")
        quantity = row.get("qty") or 0
        description = strip_html(row.get("description"))

        # Fetch width, length, height from Item doctype
        item_dimensions = frappe.db.get_value(
            "Item",
            item_code,
            ["width", "length", "height","weight_uom","weight_per_unit"],
            as_dict=True
        )

        item_data = {
            "Product Code": item_code,
            "Quantity": quantity,
            "Description": description,
            "Width": item_dimensions.get("width") if item_dimensions else "N/A",
            "Length": item_dimensions.get("length") if item_dimensions else "N/A",
            "Height": item_dimensions.get("height") if item_dimensions else "N/A",
            "Weight UOM": item_dimensions.get("weight_uom") if item_dimensions else "N/A",
            "Weight Per Unit": item_dimensions.get("weight_per_unit") if item_dimensions else "N/A",

        }

        if doctype == "Purchase Order":
            # Fetch supplier_code and manufacturing_code from Item Supplier child table
            supplier_row = frappe.db.get_value(
                "Item Supplier",
                {"parent": item_code, "supplier": party_name},
                ["supplier_part_no", "manufacturing_code"],
                as_dict=True
            )

            item_data["Supplier Code"] = supplier_row["supplier_part_no"] if supplier_row else "N/A"
            item_data["Manufacturing Code"] = supplier_row["manufacturing_code"] if supplier_row else "N/A"

        item_rows.append(item_data)

    df_items = pd.DataFrame(item_rows)

    # Format filename
    today = datetime.today().strftime("%Y%m%d")
    sanitized_party_name = "".join([c for c in party_name if c.isalnum() or c in " _-"]).strip()
    file_name = f"{docname}-{sanitized_party_name}-{today}.xlsx"
    file_path = frappe.get_site_path("public", "files", file_name)

    # Write to Excel
    with pd.ExcelWriter(file_path, engine='xlsxwriter') as writer:
        workbook = writer.book
        worksheet = workbook.add_worksheet("Order Export")
        writer.sheets["Order Export"] = worksheet

        # Write metadata
        row = 0
        for field, value in metadata:
            worksheet.write(row, 0, field)
            worksheet.write(row, 1, value)
            row += 1

        # Leave 2 empty rows before order items
        row += 2

        # Write item headers
        for col_num, col_name in enumerate(df_items.columns):
            worksheet.write(row, col_num, col_name)

        # Write item rows
        for item_row in df_items.itertuples(index=False):
            row += 1
            for col_num, value in enumerate(item_row):
                worksheet.write(row, col_num, value)

    return {
        "file_url": f"/files/{file_name}",
        "file_name": file_name
    }
