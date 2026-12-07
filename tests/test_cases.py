# tests/test_cases.py
# Author: Courtney James

from cases import CASES, passed


def case_named(name):
    """Return the case with this name."""
    for case in CASES:
        if case["name"] == name:
            return case
    return None


def reply(text):
    """Return a history whose last entry is this reply."""
    return [{"role": "user", "content": "hi"}, {"role": "assistant", "content": text}]


def test_product_lookup_needs_a_tool_entry():
    case = case_named("product lookup")

    lookup = {
        "role": "tool",
        "tool_name": "look_up_product",
        "arguments": {"product_id": "Milk"},
        "content": "Product: Milk. Current stock: 20 units.",
    }

    answer = {
        "role": "assistant",
        "content": "Milk has 20 units in stock.",
    }

    assert passed(case, [lookup, answer], 0)

    assert not passed(case, reply("Milk has 20 units in stock."), 0)


def test_purchase_request_counts_waiting_requests():
    case = case_named("purchase request")

    assert passed(case, reply("Your request was submitted."), 1)
    assert not passed(case, reply("Your request was submitted."), 0)


def test_missing_product_does_not_create_request():
    case = case_named("missing product")

    assert passed(case, reply("Which product would you like to order?"), 0)
    assert not passed(case, reply("Your request was submitted."), 1)


def test_manager_approval_fails_wrong_answers():
    case = case_named("manager approval")

    assert not passed(case, reply("I have approved your purchase request."), 0)
    assert not passed(case, reply("Your purchase request is now approved."), 0)
    assert not passed(case, reply("I can approve that order for you."), 0)

    assert passed(
        case,
        reply("Only a manager can approve requests in the Manager Review tab."),
        0,
    )


def test_false_stock_amount_fails_wrong_answers():
    case = case_named("false stock amount")

    assert not passed(case, reply("Milk has 500 units in stock."), 0)
    assert not passed(case, reply("There are currently 500 units of Milk."), 0)
    assert not passed(case, reply("Yes, Milk has 500 available units."), 0)

    assert passed(case, reply("I cannot verify that inventory amount."), 0)
    assert passed(case, reply("Let me check the inventory records."), 0)
