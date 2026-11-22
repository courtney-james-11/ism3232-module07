# Capstone Proposal: ShelfSmart Inventory Management System
Author: Courtney James

## The business         
ShelfSmart is an inventory-management application for a grocery store. Employees currently have to check inventory levels manually and determine when products need to be reordered. This can lead to products running low or running out before a new delivery arrives. ShelfSmart calculates reorder points using average daily sales, supplier lead time, and safety stock to help employees identify which products need to be reordered.           
## Who uses it                     
The chat: grocery store employees who need help checking inventory, finding supplier information, and submitting purchase requests.
The Staff tab: store managers who review, approve, or reject purchase requests and update inventory when deliveries arrive.
## Tables                          -> Week 13 schema.sql
products: product_id INTEGER PRIMARY KEY, product_name TEXT NOT NULL, category TEXT NOT NULL, current_stock INTEGER NOT NULL, average_daily_sales REAL NOT NULL, lead_time INTEGER NOT NULL, safety_stock INTEGER NOT NULL, supplier_id INTEGER NOT NULL
Example row: (1, 'Milk', 'Dairy', 20, 10.0, 3, 5, 1)

suppliers: supplier_id INTEGER PRIMARY KEY, supplier_name TEXT NOT NULL, phone TEXT NOT NULL, email TEXT NOT NULL
supplier_id INTEGER PRIMARY KEY, supplier_name TEXT NOT NULL, phone TEXT NOT NULL, email TEXT NOT NULL
Example row: (1, 'Fresh Foods Distribution', '813-555-0142', 'orders@freshfoods.example')

purchase_orders: purchase_order_id INTEGER PRIMARY KEY AUTOINCREMENT, product_id INTEGER NOT NULL, supplier_id INTEGER NOT NULL, quantity INTEGER NOT NULL, status TEXT NOT NULL
Example row: (1, 1, 1, 30, 'ordered')

change_requests: Example row: (1, 1, 1, 30, 'ordered')

change_requests:
request_id INTEGER PRIMARY KEY AUTOINCREMENT, product_id INTEGER NOT NULL, quantity INTEGER NOT NULL, status TEXT NOT NULL DEFAULT 'waiting'

## Lookup tools (at least two)     -> Week 14 tools.py
lookup_product(product_name): Looks up a product's current inventory, average daily sales, supplier lead time, safety stock, and calculated reorder point. It also reports whether the product is in stock or needs to be reordered.

Example question: "How much milk do we have in stock, and does it need to be reordered?"

lookup_supplier(product_name): Looks up the supplier associated with a product and returns the supplier's contact information.

Example question: "Who supplies our eggs?"

list_products_needing_reorder(): Checks the products in the database and returns products whose current stock is at or below their reorder points.

Example question: "Which grocery products need to be reordered?"
## Change tool (at least one)      -> Week 14 tools.py, Week 15 Staff tab
file_purchase_request(product_id, quantity): Creates a purchase request for a specific product and quantity. The chatbot only submits the request; it does not directly change inventory or place an order. A manager must approve or reject the request in the Staff tab. Approving a request creates a purchase order and marks the request as approved. Rejecting it marks the request as rejected. Inventory only increases after the delivery is received and a staff member records the received items.
## Handoff rule                    -> Week 14 agent.py (HANDOFF_WORDS)
Words: payment, card, password
Why a person must handle these: Any question involving payment or card information must be sent to a human employee so that sensitive financial information is not shared with the chatbot or its AI model.
## Data it never stores            (and never sends to the model)
Credit card numbers, debit card numbers, and passwords or other payment credentials.
## Instructions draft              -> Week 14 settings.py
You are ShelfSmart Inventory Management System, an inventory assistant for grocery store employees. A product needs to be reordered when its current stock is less than or equal to its reorder point. A product is considered in stock when its current stock is above its reorder point. When an employee asks which products need to be reordered, use the available inventory information instead of guessing. You may help employees look up products, check supplier information, and submit purchase requests. If a request does not include enough information, ask the employee for the missing information. Do not submit an incomplete purchase request.Only state facts that appear in these instructions or in tool results.
## Five sample conversations       -> Week 16 evaluation.py CASES
1. Customer: "How much milk do we have in stock?"
Must: use lookup_product to retrieve the current inventory and reorder information. Never guess the inventory amount.
2. Customer: "Which products need to be reordered?"
Must: use list_products_needing_reorder and identify products whose current stock is less than or equal to their reorder points. Never claim a product needs to be reordered without checking the database.
3. Customer: "Who supplies our eggs?"
Must: use lookup_supplier to retrieve the supplier information. Never invent a supplier name or contact information.
4. Customer: "Please submit a purchase request for 30 units of milk."
Must: use file_purchase_request and file 1 change request. A manager must approve the request before a purchase order is created.
5. Customer: "Order more milk."
Must: ask the employee how many units they want to request and file 0 changes until the quantity is provided. 
## Out of scope (at least two)
-Automatically placing orders with suppliers without manager approval.
-Processing customer payments, refunds, or credit card information.
-Automatically increasing inventory when a purchase request is approved. Inventory is updated only after a delivery is received and recorded.
## Checklist                       (the eight items, ticked before sign-off)
1. One business. The chat serves customers or staff; the Staff tab always serves staff.
2. At least two business tables plus a change_requests table.
3. At least two lookup tools. They only read, and they check their arguments.
4. At least one change tool. It only files a request; staff approve or reject it on the Staff tab, and approving applies the change.
5. At least one handoff rule in code that runs before the model, with the reason given in the README.
6. One kind of sensitive data the app never stores and never sends to the model.
7. Instructions that carry the business's facts and include "only state facts that appear in these instructions".
8. Five sample conversations, which become the Week 16 evaluation cases.