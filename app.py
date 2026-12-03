# app.py
# Author: Courtney James

import pandas as pd
import streamlit as st

from agent import SupportChatbot
from database import (
    all_products,
    all_purchase_orders,
    approve_request,
    create_tables,
    find_product,
    find_supplier,
    inventory_analysis,
    reject_request,
    status_report,
    waiting_requests,
)
from fallback_model import FallbackModel
from keyword_model import KeywordModel
from ollama_model import OllamaModel
from settings import DB_FILE, INSTRUCTIONS, MODEL_NAME
from tools import ShelfSmartTools

# --------------------------------------------------
# MODEL OPTIONS
# --------------------------------------------------

COURSE_MODEL = "Course model (Ollama with keyword fallback)"
KEYWORDS_ONLY = "Keyword rules only (no AI)"


def make_model(choice):
    """Return the model selected in the sidebar."""

    if choice == KEYWORDS_ONLY:
        return KeywordModel()

    return FallbackModel(OllamaModel(MODEL_NAME), KeywordModel())


def show(text):
    """Display chatbot text without interpreting dollar signs as math."""

    st.markdown(str(text).replace("$", "\\$"))


# --------------------------------------------------
# PAGE SETUP
# --------------------------------------------------

st.set_page_config(page_title="ShelfSmart", page_icon="📦", layout="wide")

# --------------------------------------------------
# SHELFSMART COLOR THEME
# --------------------------------------------------

st.markdown(
    """
<style>
.stApp {
    background-color: #F7FAF7;
}
h1, h2, h3 {
    color: #174D36;
}
div[data-testid="stMetric"] {
    background-color: #FFFFFF;
    border: 1px solid #D9E8DC;
    border-left: 5px solid #2E8B57;
    padding: 18px 20px;
    border-radius: 12px;
    box-shadow: 0 2px 7px rgba(23, 77, 54, 0.07);
}
div[data-testid="stMetricLabel"] {
    color: #426451;
}
div[data-testid="stMetricValue"] {
    color: #174D36;
}
.stButton > button {
    background-color: #24734B;
    color: white;
    border: 1px solid #24734B;
    border-radius: 8px;
    font-weight: 600;
}
.stButton > button:hover {
    background-color: #174D36;
    color: white;
    border-color: #174D36;
}
div[data-testid="stDataFrame"] {
    border: 1px solid #D9E8DC;
    border-radius: 10px;
}
</style>
""",
    unsafe_allow_html=True,
)


create_tables(DB_FILE)

st.title("📦 ShelfSmart")
st.subheader("Grocery Inventory & Reorder Analysis")

st.write(
    "Manage grocery inventory, calculate reorder points, and review purchase requests."
)


# --------------------------------------------------
# SIDEBAR MODEL SELECTOR
# --------------------------------------------------

choice = st.sidebar.radio("Select Chatbot Model", [COURSE_MODEL, KEYWORDS_ONLY])

st.sidebar.caption(
    "If Ollama is unavailable, the keyword rules will answer instead. "
    "Keyword rules can perform supported lookups and requests."
)


# --------------------------------------------------
# CREATE CHATBOT ONCE
# --------------------------------------------------

if "bot" not in st.session_state:
    tools = ShelfSmartTools(DB_FILE)

    st.session_state.bot = SupportChatbot(
        "ShelfSmart", INSTRUCTIONS, tools, KeywordModel()
    )

bot = st.session_state.bot

# Change the model based on the sidebar selection
bot.model = make_model(choice)


# --------------------------------------------------
# CREATE TABS
# --------------------------------------------------

tab1, tab2, tab3, tab4, tab5 = st.tabs(
    [
        "Dashboard",
        "Inventory",
        "Purchase Orders",
        "Manager Review",
        "ShelfSmart Assistant",
    ]
)


# --------------------------------------------------
# TAB 1: DASHBOARD
# --------------------------------------------------

with tab1:
    st.header("Dashboard")

    # Get current inventory and request information.
    products = all_products(DB_FILE)
    inventory = inventory_analysis(DB_FILE)
    pending_requests = waiting_requests(DB_FILE)

    total_products = len(products)

    reorder_needed = sum(
        1
        for product in inventory
        if product["current_stock"] <= product["reorder_point"]
    )

    sufficient_stock = total_products - reorder_needed
    pending_count = len(pending_requests)

    # Welcome banner.
    st.markdown(
        """
    <div style="
        background: linear-gradient(110deg, #174D36, #2E8B57);
        padding: 24px 28px;
        border-radius: 14px;
        margin-bottom: 22px;
    ">
        <div style="font-size: 25px; font-weight: 700; color: white;">
            Welcome to ShelfSmart 🌿
        </div>
        <div style="font-size: 15px; color: #F0FFF4; margin-top: 6px;">
            Your grocery inventory overview. Monitor stock and keep
            purchase requests moving.
        </div>
    </div>
    """,
        unsafe_allow_html=True,
    )

    # Dashboard summary cards
    col1, col2, col3, col4 = st.columns(4)

    card_style = """
        background: {background};
        border: 1px solid {border};
        border-left: 6px solid {accent};
        padding: 20px;
        border-radius: 14px;
        height: 145px;
        box-sizing: border-box;
    """

    def metric_card(title, value, emoji, background, border, accent, text_color):
        st.markdown(
            f"""
        <div style="{
                card_style.format(background=background, border=border, accent=accent)
            }">
            <div style="
                color: {text_color};
                font-size: 15px;
                font-weight: 600;
                white-space: nowrap;
            ">
                {emoji} {title}
            </div>
            <div style="
                color: {text_color};
                font-size: 34px;
                font-weight: 700;
                margin-top: 12px;
            ">
                {value}
            </div>
        </div>
        """,
            unsafe_allow_html=True,
        )

    with col1:
        metric_card(
            "Total Products",
            total_products,
            "📦",
            "#F0FDF4",
            "#BBE5C8",
            "#2E8B57",
            "#174D36",
        )

    with col2:
        metric_card(
            "Reorder Needed",
            reorder_needed,
            "⚠️",
            "#FEF2F2",
            "#FECACA",
            "#DC2626",
            "#DC2626",
        )

    with col3:
        metric_card(
            "Sufficient Stock",
            sufficient_stock,
            "✅",
            "#F0FDF4",
            "#BBE5C8",
            "#2E8B57",
            "#24734B",
        )

    with col4:
        metric_card(
            "Pending Requests",
            pending_count,
            "🕒",
            "#FFFBEB",
            "#FDE68A",
            "#EAB308",
            "#A16207",
        )

    # Inventory status donut chart.
    left_col, right_col = st.columns([1, 1])

    with left_col:
        st.subheader("Inventory Status")

        if total_products > 0:
            reorder_percent = reorder_needed / total_products * 100
            sufficient_percent = sufficient_stock / total_products * 100

            donut_col, legend_col = st.columns([1, 1])

            with donut_col:
                st.markdown(
                    f"""
                <div style="
                    width: 200px;
                    height: 200px;
                    border-radius: 50%;
                    background: conic-gradient(
                        #DC2626 0% {reorder_percent}%,
                        #2E8B57 {reorder_percent}% 100%
                    );
                    display: flex;
                    align-items: center;
                    justify-content: center;
                    margin: 20px auto;
                ">
                    <div style="
                        width: 120px;
                        height: 120px;
                        border-radius: 50%;
                        background: white;
                        display: flex;
                        flex-direction: column;
                        align-items: center;
                        justify-content: center;
                    ">
                        <div style="
                            color: #174D36;
                            font-size: 32px;
                            font-weight: bold;
                        ">{total_products}</div>
                        <div style="color: #64748B;">
                            Products
                        </div>
                    </div>
                </div>
                """,
                    unsafe_allow_html=True,
                )

            with legend_col:
                st.markdown("")
                st.markdown("🔴 **:red[Reorder Needed]**")
                st.markdown(f":red[**{reorder_needed} ({reorder_percent:.0f}%)**]")

                st.markdown("")
                st.markdown("🟢 **:green[Sufficient Stock]**")
                st.markdown(
                    f":green[**{sufficient_stock} ({sufficient_percent:.0f}%)**]"
                )

        else:
            st.info("There are no products to display yet.")

    with right_col:
        st.subheader("Quick Summary")

        if reorder_needed > 0:
            st.warning(
                f"{reorder_needed} product(s) are at or below their reorder point."
            )
        else:
            st.success("All products currently have sufficient stock.")

        if pending_count > 0:
            st.info(
                f"{pending_count} purchase request(s) are waiting for manager review."
            )
        else:
            st.success("There are no purchase requests waiting for approval.")

    st.divider()

    # Products that need reordering.
    st.markdown(
        "<h3 style='color: #DC2626;'>⚠️ Products Needing Reorder</h3>",
        unsafe_allow_html=True,
    )

    products_to_reorder = [
        product
        for product in inventory
        if product["current_stock"] <= product["reorder_point"]
    ]

    if products_to_reorder:
        reorder_df = pd.DataFrame(products_to_reorder)

        st.dataframe(
            reorder_df[
                [
                    "product_id",
                    "product_name",
                    "current_stock",
                    "reorder_point",
                ]
            ],
            use_container_width=True,
            hide_index=True,
        )
    else:
        st.success("All products have sufficient stock.")


# TAB 2: INVENTORY
# --------------------------------------------------

with tab2:
    st.header("Inventory")

    st.write("View inventory levels, suppliers, and calculated reorder points.")

    inventory = inventory_analysis(DB_FILE)

    if inventory:
        inventory_df = pd.DataFrame(inventory)

        supplier_names = []

        for product in inventory:
            supplier = find_supplier(DB_FILE, product["supplier_id"])

            if supplier is not None:
                supplier_names.append(supplier["supplier_name"])
            else:
                supplier_names.append("Unknown supplier")

        inventory_df["supplier_name"] = supplier_names

        inventory_df["status"] = inventory_df.apply(
            lambda product: (
                "Reorder Needed"
                if product["current_stock"] <= product["reorder_point"]
                else "Sufficient Stock"
            ),
            axis=1,
        )

        st.dataframe(
            inventory_df[
                [
                    "product_id",
                    "product_name",
                    "category",
                    "supplier_name",
                    "current_stock",
                    "average_daily_sales",
                    "lead_time",
                    "safety_stock",
                    "reorder_point",
                    "status",
                ]
            ],
            use_container_width=True,
            hide_index=True,
        )

        st.divider()

        st.subheader("Reorder Point Formula")

        st.write(
            "Reorder Point = (Average Daily Sales × Supplier Lead Time) + Safety Stock"
        )

        st.write(
            "ShelfSmart uses this formula to determine "
            "when a product should be reordered."
        )

    else:
        st.info("There are no products in the inventory.")


# --------------------------------------------------
# TAB 3: PURCHASE ORDERS
# --------------------------------------------------

with tab3:
    st.header("Purchase Orders")

    orders = all_purchase_orders(DB_FILE)

    if orders:
        st.dataframe(pd.DataFrame(orders), use_container_width=True, hide_index=True)
    else:
        st.info("There are currently no purchase orders.")

    st.divider()

    st.subheader("Purchase Order Status")

    statuses = status_report(DB_FILE)

    if statuses:
        st.dataframe(pd.DataFrame(statuses), use_container_width=True, hide_index=True)
    else:
        st.info("There are no purchase orders to report.")


# --------------------------------------------------
# TAB 4: MANAGER REVIEW
# --------------------------------------------------

with tab4:
    st.header("Manager Review")

    st.write(
        "Managers can review purchase requests submitted "
        "by ShelfSmart and approve or reject them."
    )

    if "manager_message" in st.session_state:
        st.success(st.session_state["manager_message"])
        del st.session_state["manager_message"]

    requests = waiting_requests(DB_FILE)

    if requests:
        for request in requests:
            request_id = request["request_id"]
            product_id = request["product_id"]
            quantity = request["quantity"]

            product = find_product(DB_FILE, product_id)

            if product is not None:
                supplier = find_supplier(DB_FILE, product["supplier_id"])

                product_name = product["product_name"]

                supplier_name = (
                    supplier["supplier_name"]
                    if supplier is not None
                    else "Unknown supplier"
                )

                with st.container(border=True):
                    st.subheader(f"Request #{request_id}")

                    col1, col2, col3 = st.columns(3)

                    col1.write(f"**Product:** {product_name}")
                    col2.write(f"**Supplier:** {supplier_name}")
                    col3.write(f"**Quantity:** {quantity} units")

                    approve_col, reject_col = st.columns(2)

                    with approve_col:
                        if st.button("Approve Request", key=f"approve_{request_id}"):
                            result = approve_request(DB_FILE, request_id)

                            if result:
                                st.session_state["manager_message"] = (
                                    f"Request #{request_id} approved. "
                                    "A purchase order has been created."
                                )
                                st.rerun()

                            else:
                                st.error("Unable to approve this request.")

                    with reject_col:
                        if st.button("Reject Request", key=f"reject_{request_id}"):
                            result = reject_request(DB_FILE, request_id)

                            if result:
                                st.session_state["manager_message"] = (
                                    f"Request #{request_id} rejected."
                                )
                                st.rerun()

                            else:
                                st.error("Unable to reject this request.")

    else:
        st.info("There are no purchase requests waiting for approval.")


# --------------------------------------------------
# TAB 5: SHELFSMART ASSISTANT
# --------------------------------------------------

with tab5:
    st.header("ShelfSmart Assistant")

    st.write(
        "Ask ShelfSmart about inventory, reorder points, "
        "suppliers, and purchase requests."
    )

    # Create chat history if it does not exist
    if "chat_messages" not in st.session_state:
        st.session_state.chat_messages = []

    # Display previous messages
    for message in st.session_state.chat_messages:
        with st.chat_message(message["role"]):
            show(message["content"])

    # Chat input
    user_message = st.chat_input("Ask ShelfSmart a question...")

    if user_message:
        # Display user's message
        st.session_state.chat_messages.append({"role": "user", "content": user_message})

        with st.chat_message("user"):
            show(user_message)

        # Get chatbot response
        with st.spinner("ShelfSmart is thinking..."):
            response = bot.respond(user_message)

        with st.chat_message("assistant"):
            show(response)

        # Save chatbot response
        st.session_state.chat_messages.append(
            {"role": "assistant", "content": response}
        )
