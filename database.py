# database.py
# Author: Courtney James

import sqlite3


def query_all(db_file, sql, values=()):
    """Run a SELECT and return every row as a dictionary."""
    conn = sqlite3.connect(db_file)
    conn.row_factory = sqlite3.Row
    rows = conn.execute(sql, values).fetchall()
    conn.close()
    return [dict(row) for row in rows]


def query_one(db_file, sql, values=()):
    """Run a SELECT and return the first row as a dictionary, or None."""
    rows = query_all(db_file, sql, values)
    if rows == []:
        return None
    return rows[0]


def change(db_file, sql, values=()):
    """Run an INSERT or UPDATE, save it, and return the ID of the last row inserted."""
    conn = sqlite3.connect(db_file)
    cursor = conn.execute(sql, values)
    conn.commit()
    row_id = cursor.lastrowid
    conn.close()
    return row_id


def create_tables(db_file):
    """Create the tables and the sample rows, unless they are already there."""
    with open("schema.sql") as f:
        script = f.read()
    conn = sqlite3.connect(db_file)
    conn.executescript(script)
    conn.commit()
    conn.close()


def find_product(db_file, product_id):
    """Return one product, or None if there is no product with exactly this ID."""
    return query_one(
        db_file, "SELECT * FROM products WHERE product_id = ?", (product_id,)
    )


def find_supplier(db_file, supplier_id):
    """Return one supplier, or None if there is no supplier with exactly this ID."""
    return query_one(
        db_file, "SELECT * FROM suppliers WHERE supplier_id = ?", (supplier_id,)
    )


def find_purchase_order(db_file, purchase_order_id):
    """Return one purchase order, or None if there is no order with exactly this ID."""
    return query_one(
        db_file,
        "SELECT * FROM purchase_orders WHERE purchase_order_id = ?",
        (purchase_order_id,),
    )


def find_request(db_file, request_id):
    """Return one change request, or None if there is no request with exactly this ID."""
    return query_one(
        db_file, "SELECT * FROM change_requests WHERE request_id = ?", (request_id,)
    )


def product_names(db_file):
    """Return a list of all product names."""
    rows = query_all(db_file, "SELECT product_name FROM products")
    return [row["product_name"] for row in rows]


def add_change_request(db_file, product_id, quantity):
    """Add a new purchase request."""
    return change(
        db_file,
        "INSERT INTO change_requests (product_id, quantity, status) VALUES (?, ?, ?)",
        (product_id, quantity, "waiting"),
    )


def waiting_requests(db_file):
    """Return all requests waiting for approval."""
    return query_all(
        db_file, "SELECT * FROM change_requests WHERE status = ?", ("waiting",)
    )


def approve_request(db_file, number):
    """Approve a purchase request and create a purchase order."""

    request = find_request(db_file, number)

    if request is None or request["status"] != "waiting":
        return False

    product = find_product(db_file, request["product_id"])

    if product is None:
        return False

    conn = sqlite3.connect(db_file)

    try:
        conn.execute(
            """INSERT INTO purchase_orders
               (product_id, supplier_id, quantity, status)
               VALUES (?, ?, ?, ?)""",
            (
                request["product_id"],
                product["supplier_id"],
                request["quantity"],
                "ordered",
            ),
        )

        conn.execute(
            """UPDATE change_requests
               SET status = ?
               WHERE request_id = ?""",
            ("approved", number),
        )

        conn.commit()
        return True

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


def reject_request(db_file, request_id):
    """Reject a waiting purchase request."""
    request = find_request(db_file, request_id)

    if request is None or request["status"] != "waiting":
        return False

    change(
        db_file,
        "UPDATE change_requests SET status = ? WHERE request_id = ?",
        ("rejected", request_id),
    )

    return True


def all_products(db_file):
    """Return all products in the inventory."""
    return query_all(db_file, "SELECT * FROM products")


def all_suppliers(db_file):
    """Return all suppliers."""
    return query_all(db_file, "SELECT * FROM suppliers")


def all_purchase_orders(db_file):
    sql = (
        "SELECT "
        "purchase_orders.purchase_order_id, "
        "products.product_name, "
        "suppliers.supplier_name, "
        "purchase_orders.quantity, "
        "purchase_orders.status "
        "FROM purchase_orders "
        "JOIN products "
        "ON purchase_orders.product_id = products.product_id "
        "JOIN suppliers "
        "ON purchase_orders.supplier_id = suppliers.supplier_id "
        "ORDER BY purchase_orders.purchase_order_id"
    )
    return query_all(db_file, sql)


def status_report(db_file):
    """Return how many purchase orders have each status."""
    sql = (
        "SELECT status, COUNT(*) AS orders "
        "FROM purchase_orders "
        "GROUP BY status "
        "ORDER BY status"
    )
    return query_all(db_file, sql)


def inventory_analysis(db_file):
    """Return products with reorder points and inventory status."""
    sql = (
        "SELECT *, "
        "(average_daily_sales * lead_time + safety_stock) "
        "AS reorder_point, "
        "(current_stock - "
        "(average_daily_sales * lead_time + safety_stock)) "
        "AS stock_difference "
        "FROM products "
        "ORDER BY product_name"
    )
    return query_all(db_file, sql)


def reset_database(db_file):
    """Delete all ShelfSmart tables, then rebuild them from schema.sql."""
    conn = sqlite3.connect(db_file)

    conn.execute("DROP TABLE IF EXISTS change_requests")
    conn.execute("DROP TABLE IF EXISTS purchase_orders")
    conn.execute("DROP TABLE IF EXISTS products")
    conn.execute("DROP TABLE IF EXISTS suppliers")

    conn.commit()
    conn.close()

    create_tables(db_file)
