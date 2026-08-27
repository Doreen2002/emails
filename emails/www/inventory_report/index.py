import frappe

def get_context(context):
    warehouse = frappe.form_dict.get("warehouse", "All Warehouses")

    query = """
    SELECT
        item.item_code AS `Item Code`,
        item_supplier.supplier AS `Supplier`,
        (COALESCE(bin.actual_qty, 0) + COALESCE(pending_purchase.qty, 0) - COALESCE(pending_sales.qty, 0)) AS `True Inventory`,
        it.ideal_inventory AS `Ideal Inventory`,
        (it.sales_per_day * item_supplier.delay_from_supplier) AS `Minimum Quantity Needed`,
        ((COALESCE(bin.actual_qty, 0) + COALESCE(pending_purchase.qty, 0) - COALESCE(pending_sales.qty, 0)) - (it.sales_per_day * item_supplier.delay_from_supplier)) AS `Shortage/Excess`,
        CASE
            WHEN ((COALESCE(bin.actual_qty, 0) + COALESCE(pending_purchase.qty, 0) - COALESCE(pending_sales.qty, 0)) - (it.sales_per_day * item_supplier.delay_from_supplier)) <= 0
            THEN (it.ideal_inventory - (COALESCE(bin.actual_qty, 0) + COALESCE(pending_purchase.qty, 0) - COALESCE(pending_sales.qty, 0)))
            ELSE 0
        END AS `Items to Buy`
    FROM
        (
            SELECT DISTINCT poi.item_code
            FROM `tabPurchase Order Item` AS poi
            JOIN `tabPurchase Order` AS po ON poi.parent = po.name
            WHERE po.status != 'Closed'
              AND poi.qty > poi.received_qty
            UNION
            SELECT DISTINCT soi.item_code
            FROM `tabSales Order Item` AS soi
            JOIN `tabSales Order` AS so ON soi.parent = so.name
            WHERE so.status != 'Closed'
              AND soi.qty > soi.delivered_qty
        ) AS item
    LEFT JOIN
        (
            SELECT
                poi.item_code,
                SUM(poi.qty - poi.received_qty) AS qty
            FROM
                `tabPurchase Order Item` AS poi
            JOIN
                `tabPurchase Order` AS po ON poi.parent = po.name
            WHERE
                po.status != 'Closed'
                AND poi.qty > poi.received_qty
                AND po.company = 'Eco2Bureau'
            GROUP BY
                poi.item_code
        ) AS pending_purchase ON item.item_code = pending_purchase.item_code
    LEFT JOIN
        (
            SELECT
                soi.item_code,
                SUM(soi.qty - soi.delivered_qty) AS qty
            FROM
                `tabSales Order Item` AS soi
            JOIN
                `tabSales Order` AS so ON soi.parent = so.name
            WHERE
                so.status != 'Closed'
                AND soi.qty > soi.delivered_qty
                AND so.company = 'Eco2Bureau'
            GROUP BY
                soi.item_code
        ) AS pending_sales ON item.item_code = pending_sales.item_code
    LEFT JOIN `tabBin` AS bin ON item.item_code = bin.item_code AND bin.warehouse = %(warehouse)s
    LEFT JOIN `tabItem` AS it ON item.item_code = it.item_code AND it.disabled = 0
    LEFT JOIN `tabItem Supplier` AS item_supplier ON item.item_code = item_supplier.parent
    ORDER BY item.item_code
    """

    context.inventory_data = frappe.db.sql(query, {"warehouse": warehouse}, as_dict=True)
    context.warehouse = warehouse
    return context

