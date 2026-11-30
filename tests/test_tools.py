import database
from tools import ShelfSmartTools


def make_tools(tmp_path):
    """Build tools over a fresh database with the sample rows."""
    db_file = tmp_path / "test.db"
    database.create_tables(db_file)
    return ShelfSmartTools(db_file)


def customer(text):
    """Build a history that holds one customer message."""
    return [{"role": "user", "content": text}]


def test_lookup_id_inside_sentence(tmp_path):
    """Find a product when its ID appears inside a sentence."""
    tools = make_tools(tmp_path)

    reply = tools.run(
        "look_up_product",
        {"product_id": "1"},
        customer("Can you look up product number 1 for me?"),
    )

    assert "Product ID: 1" in reply


def test_purchase_request_waits_for_approval(tmp_path):
    """Check that a purchase request waits for staff approval."""
    tools = make_tools(tmp_path)

    reply = tools.run(
        "request_purchase",
        {"product_id": "1", "quantity": "25"},
        customer("I need product 1 and 25 units."),
    )

    assert "Purchase request" in reply
    assert "waiting for manager approval" in reply


def test_unknown_tool_refused(tmp_path):
    """Refuse a tool that does not exist."""
    tools = make_tools(tmp_path)

    reply = tools.run("delete_product", {}, customer("Delete product 1."))

    assert "There is no tool named" in reply


def test_missing_value_refused(tmp_path):
    """Refuse a lookup when the product ID is missing."""
    tools = make_tools(tmp_path)

    reply = tools.run("look_up_product", {}, customer("Can you look up a product?"))

    assert "is missing" in reply


def test_value_customer_never_typed_refused(tmp_path):
    """Refuse to use a product ID the customer never provided."""
    tools = make_tools(tmp_path)

    reply = tools.run(
        "look_up_product", {"product_id": "1"}, customer("Can you look up product 11?")
    )

    assert "has not given" in reply
