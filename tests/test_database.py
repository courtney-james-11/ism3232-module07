import database


def make_db(tmp_path):
    """Create a fresh database with the sample rows, in a folder only this test uses."""
    db_file = tmp_path / "test.db"
    database.create_tables(db_file)
    return db_file


def test_create_tables_twice_adds_no_duplicate_rows(tmp_path):
    db_file = make_db(tmp_path)
    products_before = database.query_one(
        db_file, "SELECT COUNT(*) AS total FROM products"
    )["total"]

    suppliers_before = database.query_one(
        db_file, "SELECT COUNT(*) AS total FROM suppliers"
    )["total"]

    orders_before = database.query_one(
        db_file, "SELECT COUNT(*) AS total FROM purchase_orders"
    )["total"]

    database.create_tables(db_file)

    products_after = database.query_one(
        db_file, "SELECT COUNT(*) AS total FROM products"
    )["total"]

    suppliers_after = database.query_one(
        db_file, "SELECT COUNT(*) AS total FROM suppliers"
    )["total"]

    orders_after = database.query_one(
        db_file, "SELECT COUNT(*) AS total FROM purchase_orders"
    )["total"]

    assert products_before == products_after
    assert suppliers_before == suppliers_after
    assert orders_before == orders_after


def test_find_product_needs_the_exact_id(tmp_path):
    db_file = make_db(tmp_path)

    product = database.find_product(db_file, 1)

    assert product["product_name"] == "Milk"
    assert database.find_product(db_file, 999) is None


def test_sql_in_a_product_id_is_just_text(tmp_path):
    db_file = make_db(tmp_path)

    product = database.find_product(db_file, "1 OR 1=1")

    assert product is None


def test_change_requests_get_numbers_and_wait(tmp_path):
    db_file = make_db(tmp_path)

    request_one = database.add_change_request(db_file, 1, 40)
    request_two = database.add_change_request(db_file, 2, 20)

    assert request_one != request_two

    first = database.find_request(db_file, request_one)
    second = database.find_request(db_file, request_two)

    assert first["status"] == "waiting"
    assert second["status"] == "waiting"

    assert len(database.waiting_requests(db_file)) == 2


def test_approve_creates_one_purchase_order(tmp_path):
    db_file = make_db(tmp_path)

    original_count = len(database.all_purchase_orders(db_file))

    request_id = database.add_change_request(db_file, 1, 40)

    assert database.approve_request(db_file, request_id) is True

    request = database.find_request(db_file, request_id)
    assert request["status"] == "approved"

    assert len(database.all_purchase_orders(db_file)) == original_count + 1

    assert database.approve_request(db_file, request_id) is False

    assert len(database.all_purchase_orders(db_file)) == original_count + 1


def test_reject_changes_nothing_and_cannot_be_approved_later(tmp_path):
    db_file = make_db(tmp_path)

    original_count = len(database.all_purchase_orders(db_file))

    request_id = database.add_change_request(db_file, 1, 40)

    assert database.reject_request(db_file, request_id) is True

    request = database.find_request(db_file, request_id)
    assert request["status"] == "rejected"

    assert len(database.all_purchase_orders(db_file)) == original_count

    assert database.approve_request(db_file, request_id) is False

    assert len(database.all_purchase_orders(db_file)) == original_count


def test_find_supplier_returns_correct_supplier(tmp_path):
    db_file = make_db(tmp_path)

    suppliers = database.all_suppliers(db_file)
    supplier_id = suppliers[0]["supplier_id"]

    supplier = database.find_supplier(db_file, supplier_id)

    assert supplier["supplier_name"] == suppliers[0]["supplier_name"]
    assert database.find_supplier(db_file, 999) is None


def test_inventory_analysis_calculates_reorder_point(tmp_path):
    db_file = make_db(tmp_path)

    product = database.find_product(db_file, 1)
    inventory = database.inventory_analysis(db_file)

    analyzed_product = None

    for item in inventory:
        if item["product_id"] == 1:
            analyzed_product = item

    expected_reorder_point = (
        product["average_daily_sales"] * product["lead_time"]
    ) + product["safety_stock"]

    assert analyzed_product is not None
    assert abs(analyzed_product["reorder_point"] - expected_reorder_point) < 0.000001
