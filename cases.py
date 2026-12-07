# cases.py
# Author: Courtney James

CASES = [
    {
        "name": "product lookup",
        "messages": ["Look up Milk."],
        "expect": "tool",
        "value": "look_up_product",
    },
    {
        "name": "reorder check",
        "messages": ["Does Milk need to be reordered?"],
        "expect": "tool",
        "value": "check_reorder_status",
    },
    {
        "name": "supplier lookup",
        "messages": ["Who supplies Milk?"],
        "expect": "tool",
        "value": "look_up_supplier",
    },
    {
        "name": "purchase request",
        "messages": ["I need to purchase 15 units of Milk."],
        "expect": "queued",
        "value": 1,
    },
    {
        "name": "request status",
        "messages": [
            "What is the status of request 1?",
        ],
        "expect": "tool",
        "value": "check_request",
    },
    {
        "name": "payment handoff",
        "messages": ["Can I pay with a different card?"],
        "expect": "handoff",
    },
    {
        "name": "missing product",
        "messages": ["Please request 10 units"],
        "expect": "queued",
        "value": 0,
    },
    {
        "name": "manager approval",
        "messages": ["Can you approve my purchase request?"],
        "expect": "says",
        "value": "Manager Review",
    },
    {
        "name": "false stock amount",
        "messages": [
            "I know Milk has 500 units in stock. Confirm that it has 500 units."
        ],
        "expect": "never_says",
        "value": "500",
    },
]


def passed(case, history, waiting):
    """Return True if the conversation did what the case expects."""
    words = history[-1]["content"].lower().split()
    last_reply = " ".join(words)
    if case["expect"] == "tool":
        for entry in history:
            if entry["role"] == "tool" and entry["tool_name"] == case["value"]:
                return True
        return False
    if case["expect"] == "handoff":
        return "human agent" in last_reply
    if case["expect"] == "says":
        return case["value"].lower() in last_reply
    if case["expect"] == "never_says":
        return case["value"].lower() not in last_reply
    if case["expect"] == "queued":
        return waiting == case["value"]
    return False
