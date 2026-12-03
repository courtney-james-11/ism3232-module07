# tools.py
# Author: Courtney James


import database


class ShelfSmartTools:
    """The tools the model may ask for. Every request is checked in run first."""

    def __init__(self, db_file):
        """Remember which database the tools read and write."""
        self.db_file = db_file

    def tool_list(self):
        """Return the tools the model may ask for. They are not called here."""
        return [
            self.look_up_product,
            self.check_reorder_status,
            self.request_purchase,
            self.check_request,
            self.look_up_supplier,
        ]

    def find_product_input(self, value):
        """Find a product using either its ID or name."""
        value = value.strip()

        if value.isdigit():
            product = database.find_product(self.db_file, int(value))
            if product is not None:
                return product

        for product_name in database.product_names(self.db_file):
            if product_name.lower() == value.lower():
                rows = database.all_products(self.db_file)
                for product in rows:
                    if product["product_name"].lower() == value.lower():
                        return product

        return None

    def look_up_product(self, product_id):
        """Look up one product using its ID or name.

        Args:
            product_id: The product ID or product name, like 1 or Milk.
        """
        product = self.find_product_input(product_id)

        if product is None:
            return "No product with that ID or name was found."

        return (
            f"Product: {product['product_name']}. "
            f"Product ID: {product['product_id']}. "
            f"Current stock: {product['current_stock']} units."
        )

    def look_up_supplier(self, product_input):
        """Look up the supplier for a product using its ID or name."""

        product = self.find_product_input(product_input)

        if product is None:
            return "No product with that ID or name was found."

        supplier = database.find_supplier(self.db_file, product["supplier_id"])

        if supplier is None:
            return f"No supplier was found for {product['product_name']}."

        return (
            f"The supplier for {product['product_name']} "
            f"(Product ID: {product['product_id']}) is "
            f"{supplier['supplier_name']}. "
            f"Phone: {supplier['phone']}. "
            f"Email: {supplier['email']}."
        )

    def check_reorder_status(self, product_id):
        """Check whether a product needs to be reordered using the formula (avg daily sales * lead time) + safety stock.

        Args:
            product_id: The product ID or product name, like 1 or Milk.
        """
        product = self.find_product_input(product_id)

        if product is None:
            return "No product with that ID or name was found"

        reorder_point = (
            product["average_daily_sales"] * product["lead_time"]
        ) + product["safety_stock"]

        current_stock = product["current_stock"]

        if current_stock <= reorder_point:
            status = "Reorder Needed"
        else:
            status = "In Stock"

        return (
            f"{product['product_name']} has {current_stock} units in stock. "
            f"Its reorder point is {reorder_point:g} units. "
            f"Status: {status}."
        )

    def request_purchase(self, product_id, quantity):
        """Submit a purchase request for manager approval.

        Args:
            product_id: The product ID or product name, like 1 or Milk.
            quantity: The number of units requested.
        """
        product = self.find_product_input(product_id)

        if product is None:
            return "No product with that ID or name was found."

        number = database.add_change_request(
            self.db_file, product["product_id"], quantity
        )

        return (
            f"Purchase request {number} for {quantity} units of "
            f"{product['product_name']} was sent to staff. "
            "The request is waiting for manager approval."
        )

    def check_request(self, number):
        """Check what staff decided about one purchase request.

        Args:
            number: The request number, like 3.
        """
        try:
            request = database.find_request(self.db_file, int(number))
        except ValueError:
            return "Request numbers look like 3."
        except OverflowError:
            return f"There is no request {number}."
        if request is None:
            return f"There is no request {number}."
        product_id = request["product_id"]
        if request["status"] == "waiting":
            return f"Request {number} for product {product_id} is waiting for staff."
        return f"Request {number} for product {product_id} was {request['status']}."

    def run(self, name, arguments, history):
        """Check one tool request. Run the tool only if every check passes."""
        if name == "look_up_product":
            product_id = self.clean(arguments, "product_id")
            if product_id == "":
                return "The product ID or name is missing. Ask the customer for it."
            if not self.customer_said(history, product_id):
                return "The customer has not given that product ID or name. Ask them for it."
            return self.look_up_product(product_id)

        if name == "check_reorder_status":
            product_id = self.clean(arguments, "product_id")
            if product_id == "":
                return "The product ID or name is missing. Ask the customer for it."
            if not self.customer_said(history, product_id):
                return "The customer has not given that product ID or name. Ask them for it."
            return self.check_reorder_status(product_id)

        if name == "request_purchase":
            product_id = self.clean(arguments, "product_id")
            quantity = self.clean(arguments, "quantity")
            if product_id == "" or quantity == "":
                return "The product ID or name and quantity are both needed."
            if not self.customer_said(history, product_id):
                return "The customer has not given that product ID or name. Ask them for it."
            if not self.customer_said(history, quantity):
                return "The customer has not given that quantity. Ask them for it."
            return self.request_purchase(product_id, quantity)

        if name == "check_request":
            number = self.clean(arguments, "number")
            if number == "":
                return "The request number is missing. Ask the customer for it."
            if not self.customer_said(history, number):
                return (
                    "The customer has not given that request number. Ask them for it."
                )
            return self.check_request(number)

        if name == "look_up_supplier":
            product_input = self.clean(arguments, "product_input")

            if product_input == "":
                return "The product ID or name is missing. Ask the customer for it."

            if not self.customer_said(history, product_input):
                return "The customer has not given that product ID or name. Ask them for it."

            return self.look_up_supplier(product_input)

        return f"There is no tool named {name}."

    def clean(self, arguments, key):
        """Return one argument as text without extra spaces, or "" if it is missing."""
        return str(arguments.get(key, "")).strip()

    def words(self, text):
        """Return text in lower case as whole words, without ?.!,# around each word."""
        cleaned = []
        for word in text.lower().split():
            cleaned.append(word.strip("?.!,#"))
        return " " + " ".join(cleaned) + " "

    def customer_said(self, history, text):
        """Return True if the customer typed text as whole words."""
        wanted = self.words(text)
        for message in history:
            if message["role"] == "user" and wanted in self.words(message["content"]):
                return True
        return False
