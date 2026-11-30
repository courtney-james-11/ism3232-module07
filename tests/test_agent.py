import database
from agent import SupportChatbot
from fake_model import FakeModel
from tools import ShelfSmartTools


class SilentModel:
    """A model that never has an answer. It stands in for Ollama being switched off."""

    def decide(self, instructions, history, tools):
        return None


def make_bot(tmp_path, model):
    """Build a chatbot over a fresh database with the sample rows."""
    db_file = tmp_path / "test.db"
    database.create_tables(db_file)
    return SupportChatbot("Sunny", "Be friendly.", ShelfSmartTools(db_file), model)


def ask_for_tool(name, arguments):
    """Build the decision a model returns when it wants a tool."""
    return {"tool": name, "arguments": arguments}


def test_model_chosen_lookup_answers_from_database(tmp_path):
    model = FakeModel(
        [
            ask_for_tool("look_up_product", {"product_id": "1"}),
            {"text": "Here is the product information."},
        ]
    )

    bot = make_bot(tmp_path, model)

    bot.respond("Can you look up product 1?")

    assert "Product ID: 1" in bot.history[1]["content"]


def test_made_up_quantity_never_reaches_database(tmp_path):
    model = FakeModel(
        [
            ask_for_tool(
                "request_purchase",
                {"product_id": "1", "quantity": "25"},
            ),
            {"text": "Please provide the quantity you want to order."},
        ]
    )

    bot = make_bot(tmp_path, model)

    bot.respond("Please request more stock for product 1.")
    assert database.waiting_requests(bot.tools.db_file) == []
