# main.py
# Author: Courtney James

from agent import SupportChatbot
from database import (
    all_purchase_orders,
    approve_request,
    create_tables,
    reject_request,
    waiting_requests,
)
from ollama_model import OllamaModel
from settings import DB_FILE, INSTRUCTIONS, MODEL_NAME
from tools import ShelfSmartTools

create_tables(DB_FILE)
bot = SupportChatbot(
    "ShelfSmart", INSTRUCTIONS, ShelfSmartTools(DB_FILE), OllamaModel(MODEL_NAME)
)

print("Type a message, or type quit to stop.")
user_message = input("You: ")
while user_message != "quit":
    print(f"{bot.name}: {bot.respond(user_message)}")
    user_message = input("You: ")

print(f"Messages in this conversation: {len(bot.history)}")

print("Staff review")

for request in waiting_requests(DB_FILE):
    number = request["request_id"]
    product_id = request["product_id"]
    quantity = request["quantity"]

    print(f"Request {number}: Product {product_id}, Quantity: {quantity} units")

    answer = input("Approve? yes or no: ")

    if answer.lower() == "yes":
        print(approve_request(DB_FILE, number))

    elif answer.lower() == "no":
        print(reject_request(DB_FILE, number))

    else:
        print(f"Request {number} is still waiting.")

for order in all_purchase_orders(DB_FILE):
    print(
        order["purchase_order_id"],
        order["product_name"],
        order["supplier_name"],
        order["quantity"],
        order["status"],
    )
