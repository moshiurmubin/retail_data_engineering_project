import streamlit as st
import mysql.connector
import requests

# ---------------- DATABASE CONNECTION ----------------
def get_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="1234",   # change this
        database="retail_warehouse_db"
    )

# ---------------- COUNTRY + CITY API ----------------
@st.cache_data
def load_country_city_data():

    url = "https://countriesnow.space/api/v0.1/countries"

    response = requests.get(url, timeout=10)

    data = response.json()["data"]

    countries = sorted([item["country"] for item in data])

    return data, countries


country_data, countries = load_country_city_data()

# ---------------- PAGE TITLE ----------------
st.title("Smart Retail Order Form")

st.write("Fill the order details below")

# ---------------- DYNAMIC LOCATION ----------------
st.subheader("Location Information")

country = st.selectbox(
    "Country",
    countries,
    key="country_select"
)

selected_country = next(
    item for item in country_data
    if item["country"] == country
)

cities = sorted(selected_country["cities"])

city = st.selectbox(
    "City",
    cities,
    key="city_select"
)

# ---------------- FORM ----------------
with st.form("customer_order_form"):

    st.subheader("Customer Information")

    customer_name = st.text_input("Customer Name")

    age_group = st.selectbox(
        "Age Group",
        ["18-24", "25-34", "35-44", "45-54", "55+"]
    )

    gender = st.selectbox(
        "Gender",
        ["Male", "Female", "Other", "Prefer not to say"]
    )

    customer_type = st.selectbox(
        "Customer Type",
        ["New", "Returning"]
    )

    st.subheader("Order Information")

    product_id = st.selectbox(
        "Select Product",
        options=[1, 2, 3, 4, 5, 6, 7, 8],
        format_func=lambda x: {
            1: "Classic T-Shirt - S",
            2: "Classic T-Shirt - M",
            3: "Classic T-Shirt - L",
            4: "Running Shoes - 8",
            5: "Running Shoes - 9",
            6: "Backpack - Standard",
            7: "Water Bottle - 500ml",
            8: "Hoodie - M"
        }[x]
    )

    quantity = st.number_input(
        "Quantity",
        min_value=1,
        value=1
    )

    discount_amount = st.number_input(
        "Discount Amount",
        min_value=0.0,
        value=0.0
    )

    payment_method = st.selectbox(
        "Payment Method",
        ["Card", "Cash", "PayPal", "Bank Transfer"]
    )

    delivery_option = st.selectbox(
        "Delivery Option",
        ["Standard", "Express", "Click & Collect"]
    )

    order_status = st.selectbox(
        "Order Status",
        ["Pending", "Processing", "Dispatched", "Delivered", "Cancelled"]
    )

    sales_channel = st.selectbox(
        "Sales Channel",
        ["Website", "Mobile App", "Social Media"]
    )

    campaign_name = st.selectbox(
        "Campaign",
        ["Summer Sale", "Eid Offer", "Black Friday", "No Campaign"]
    )

    order_source = st.selectbox(
        "Order Source",
        ["Organic", "Paid Ads", "Referral", "Email"]
    )

    st.subheader("Feedback")

    rating = st.slider(
        "Rating",
        1,
        5,
        4
    )

    feedback_text = st.text_area("Feedback")

    submit_button = st.form_submit_button("Submit Order")

# ---------------- INSERT DATA ----------------
if submit_button:

    try:

        conn = get_connection()

        cursor = conn.cursor()

        # -------- INSERT CUSTOMER --------
        customer_query = """
        INSERT INTO customers
        (
            customer_name,
            age_group,
            gender,
            country,
            city,
            customer_type
        )
        VALUES (%s, %s, %s, %s, %s, %s)
        """

        customer_values = (
            customer_name,
            age_group,
            gender,
            country,
            city,
            customer_type
        )

        cursor.execute(customer_query, customer_values)

        customer_id = cursor.lastrowid

        # -------- INSERT ORDER --------
        order_query = """
        INSERT INTO orders
        (
            customer_id,
            product_id,
            quantity,
            discount_amount,
            payment_method,
            delivery_option,
            order_status,
            sales_channel,
            campaign_name,
            order_source
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """

        order_values = (
            customer_id,
            product_id,
            quantity,
            discount_amount,
            payment_method,
            delivery_option,
            order_status,
            sales_channel,
            campaign_name,
            order_source
        )

        cursor.execute(order_query, order_values)

        order_id = cursor.lastrowid

        # -------- INSERT FEEDBACK --------
        feedback_query = """
        INSERT INTO feedback
        (
            order_id,
            rating,
            feedback_text
        )
        VALUES (%s, %s, %s)
        """

        feedback_values = (
            order_id,
            rating,
            feedback_text
        )

        cursor.execute(feedback_query, feedback_values)

        conn.commit()

        st.success("Order submitted successfully!")

    except Exception as e:

        st.error(f"Error: {e}")

    finally:

        if "conn" in locals() and conn.is_connected():

            cursor.close()

            conn.close()