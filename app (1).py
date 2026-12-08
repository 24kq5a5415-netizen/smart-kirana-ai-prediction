import streamlit as st
import os
import sqlite3
import pandas as pd
import bcrypt

from datetime import datetime
from database import create_database
from bill_generator import generate_bill
from product_catalog import get_product_catalog


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Smart Kirana Management System",
    page_icon="🛒",
    layout="wide"
)



# --------------------------------------------------
# RESPONSIVE MOBILE DESIGN
# Desktop layout remains unchanged.
# On small screens, columns and controls stack vertically.
# --------------------------------------------------
st.markdown(
    """
    <style>
    @media (max-width: 768px) {
        .main .block-container {
            padding: 1rem 0.8rem 2rem 0.8rem;
            max-width: 100%;
        }
        h1 { font-size: 1.55rem !important; line-height: 1.25 !important; }
        h2 { font-size: 1.3rem !important; }
        h3 { font-size: 1.1rem !important; }

        [data-testid="stHorizontalBlock"] {
            flex-wrap: wrap !important;
            gap: 0.65rem !important;
        }
        [data-testid="column"] {
            min-width: 100% !important;
            width: 100% !important;
            flex: 1 1 100% !important;
        }

        .stButton > button,
        .stDownloadButton > button,
        [data-testid="stFormSubmitButton"] > button {
            width: 100% !important;
            min-height: 2.8rem;
            white-space: normal !important;
        }

        .stTextInput input,
        .stNumberInput input,
        .stSelectbox div[data-baseweb="select"] {
            min-height: 2.7rem;
        }

        [data-testid="stDataFrame"],
        [data-testid="stTable"] {
            max-width: 100%;
            overflow-x: auto !important;
        }

        [data-testid="stMetric"] {
            padding: 0.75rem;
            border-radius: 0.6rem;
            background: rgba(128, 128, 128, 0.08);
        }

        [data-testid="stSidebar"] {
            min-width: min(85vw, 300px);
        }

        .stMarkdown, .stAlert, [data-testid="stCaptionContainer"] {
            overflow-wrap: anywhere;
        }
    }

    @media (min-width: 769px) and (max-width: 1024px) {
        .main .block-container {
            padding-left: 1.5rem;
            padding-right: 1.5rem;
        }
    }
    </style>
    """,
    unsafe_allow_html=True
)

create_database()

# --------------------------------------------------
# LANGUAGE SELECTION
# --------------------------------------------------

LANGUAGES = {
    "English": "en",
    "తెలుగు": "te",
    "हिन्दी": "hi",
    "தமிழ்": "ta",
    "ಕನ್ನಡ": "kn"
}

selected_language = st.selectbox(
    "🌐 Select Your Language / భాషను ఎంచుకోండి",
    list(LANGUAGES.keys())
)

st.session_state["language"] = LANGUAGES[selected_language]


# --------------------------------------------------
# DATABASE CONNECTION
# --------------------------------------------------

def get_connection():
    return sqlite3.connect("kirana.db")


# --------------------------------------------------
# LOGIN SESSION
# --------------------------------------------------

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "user_role" not in st.session_state:
    st.session_state.user_role = None

if "user_store_id" not in st.session_state:
    st.session_state.user_store_id = None

if "user_name" not in st.session_state:
    st.session_state.user_name = ""

if "user_mobile" not in st.session_state:
    st.session_state.user_mobile = ""

if "shopping_cart" not in st.session_state:
    st.session_state.shopping_cart = []

if "cart_store_id" not in st.session_state:
    st.session_state.cart_store_id = None


# --------------------------------------------------
# LOGIN AND REGISTRATION
# --------------------------------------------------



# --------------------------------------------------
# TRANSLATION SUPPORT
# --------------------------------------------------

TRANSLATIONS = {
    "te": {
        "Smart Kirana Management System": "స్మార్ట్ కిరాణా నిర్వహణ వ్యవస్థ",
        "Welcome! Please Login or Register": "స్వాగతం! లాగిన్ లేదా నమోదు చేసుకోండి",
        "Choose an option": "ఒక ఎంపికను ఎంచుకోండి",
        "Login": "లాగిన్",
        "Register": "నమోదు",
        "Create New Account": "కొత్త ఖాతాను సృష్టించండి",
        "Register As": "ఇలా నమోదు చేసుకోండి",
        "Shop Owner": "దుకాణ యజమాని",
        "Customer": "వినియోగదారు",
        "Full Name": "పూర్తి పేరు",
        "Create Username": "యూజర్ పేరు సృష్టించండి",
        "Mobile Number": "మొబైల్ నంబర్",
        "Create Password": "పాస్‌వర్డ్ సృష్టించండి",
        "Confirm Password": "పాస్‌వర్డ్ నిర్ధారించండి",
        "Store Name": "దుకాణం పేరు",
        "State": "రాష్ట్రం",
        "District": "జిల్లా",
        "Village / Town": "గ్రామం / పట్టణం",
        "Full Store Address": "దుకాణం పూర్తి చిరునామా",
        "Your Kirana Store Details": "మీ కిరాణా దుకాణం వివరాలు",
        "Create Account": "ఖాతా సృష్టించండి"
    },
    "hi": {
        "Smart Kirana Management System": "स्मार्ट किराना प्रबंधन प्रणाली",
        "Welcome! Please Login or Register": "स्वागत है! लॉगिन करें या पंजीकरण करें",
        "Choose an option": "एक विकल्प चुनें",
        "Login": "लॉगिन",
        "Register": "पंजीकरण",
        "Create New Account": "नया खाता बनाएं",
        "Register As": "इस रूप में पंजीकरण करें",
        "Shop Owner": "दुकान मालिक",
        "Customer": "ग्राहक",
        "Full Name": "पूरा नाम",
        "Create Username": "यूज़रनेम बनाएं",
        "Mobile Number": "मोबाइल नंबर",
        "Create Password": "पासवर्ड बनाएं",
        "Confirm Password": "पासवर्ड की पुष्टि करें",
        "Store Name": "दुकान का नाम",
        "State": "राज्य",
        "District": "ज़िला",
        "Village / Town": "गाँव / शहर",
        "Full Store Address": "दुकान का पूरा पता",
        "Your Kirana Store Details": "आपकी किराना दुकान का विवरण",
        "Create Account": "खाता बनाएं"
    },
    "ta": {
        "Smart Kirana Management System": "ஸ்மார்ட் மளிகை மேலாண்மை அமைப்பு",
        "Welcome! Please Login or Register": "வரவேற்கிறோம்! உள்நுழையவும் அல்லது பதிவு செய்யவும்",
        "Choose an option": "ஒரு விருப்பத்தைத் தேர்ந்தெடுக்கவும்",
        "Login": "உள்நுழைவு",
        "Register": "பதிவு",
        "Create New Account": "புதிய கணக்கை உருவாக்கவும்",
        "Register As": "இவ்வாறு பதிவு செய்யவும்",
        "Shop Owner": "கடை உரிமையாளர்",
        "Customer": "வாடிக்கையாளர்",
        "Full Name": "முழுப் பெயர்",
        "Create Username": "பயனர் பெயரை உருவாக்கவும்",
        "Mobile Number": "கைபேசி எண்",
        "Create Password": "கடவுச்சொல்லை உருவாக்கவும்",
        "Confirm Password": "கடவுச்சொல்லை உறுதிப்படுத்தவும்",
        "Store Name": "கடை பெயர்",
        "State": "மாநிலம்",
        "District": "மாவட்டம்",
        "Village / Town": "கிராமம் / நகரம்",
        "Full Store Address": "கடையின் முழு முகவரி",
        "Your Kirana Store Details": "உங்கள் மளிகைக் கடை விவரங்கள்",
        "Create Account": "கணக்கை உருவாக்கவும்"
    },
    "kn": {
        "Smart Kirana Management System": "ಸ್ಮಾರ್ಟ್ ಕಿರಾಣಿ ನಿರ್ವಹಣಾ ವ್ಯವಸ್ಥೆ",
        "Welcome! Please Login or Register": "ಸ್ವಾಗತ! ಲಾಗಿನ್ ಅಥವಾ ನೋಂದಣಿ ಮಾಡಿ",
        "Choose an option": "ಒಂದು ಆಯ್ಕೆಯನ್ನು ಆರಿಸಿ",
        "Login": "ಲಾಗಿನ್",
        "Register": "ನೋಂದಣಿ",
        "Create New Account": "ಹೊಸ ಖಾತೆಯನ್ನು ರಚಿಸಿ",
        "Register As": "ಹೀಗೆ ನೋಂದಾಯಿಸಿ",
        "Shop Owner": "ಅಂಗಡಿ ಮಾಲೀಕರು",
        "Customer": "ಗ್ರಾಹಕರು",
        "Full Name": "ಪೂರ್ಣ ಹೆಸರು",
        "Create Username": "ಬಳಕೆದಾರ ಹೆಸರನ್ನು ರಚಿಸಿ",
        "Mobile Number": "ಮೊಬೈಲ್ ಸಂಖ್ಯೆ",
        "Create Password": "ಪಾಸ್‌ವರ್ಡ್ ರಚಿಸಿ",
        "Confirm Password": "ಪಾಸ್‌ವರ್ಡ್ ದೃಢೀಕರಿಸಿ",
        "Store Name": "ಅಂಗಡಿಯ ಹೆಸರು",
        "State": "ರಾಜ್ಯ",
        "District": "ಜಿಲ್ಲೆ",
        "Village / Town": "ಗ್ರಾಮ / ಪಟ್ಟಣ",
        "Full Store Address": "ಅಂಗಡಿಯ ಪೂರ್ಣ ವಿಳಾಸ",
        "Your Kirana Store Details": "ನಿಮ್ಮ ಕಿರಾಣಿ ಅಂಗಡಿಯ ವಿವರಗಳು",
        "Create Account": "ಖಾತೆ ರಚಿಸಿ"
    }
}


def t(text):
    language = st.session_state.get("language", "en")
    return TRANSLATIONS.get(language, {}).get(text, text)


# --------------------------------------------------
# LOGIN AND REGISTRATION
# --------------------------------------------------

if not st.session_state.logged_in:

    st.title("🛒 " + t("Smart Kirana Management System"))
    st.subheader(t("Welcome! Please Login or Register"))

    page = st.radio(
        t("Choose an option"),
        ["Login", "Register"],
        horizontal=True,
        format_func=t
    )

    if page == "Register":

        st.subheader(t("Create New Account"))

        role = st.selectbox(
            t("Register As"),
            ["Shop Owner", "Customer"],
            format_func=t
        )

        full_name = st.text_input(t("Full Name"))
        username = st.text_input(t("Create Username"))
        mobile = st.text_input(t("Mobile Number"))

        password = st.text_input(
            t("Create Password"),
            type="password"
        )

        confirm_password = st.text_input(
            t("Confirm Password"),
            type="password"
        )

        if role == "Shop Owner":

            st.divider()
            st.subheader("🏪 " + t("Your Kirana Store Details"))

            store_name = st.text_input(t("Store Name"))
            state = st.text_input(t("State"))
            district = st.text_input(t("District"))
            area = st.text_input(t("Village / Town"))
            address = st.text_area(t("Full Store Address"))

        else:

            store_name = ""
            state = ""
            district = ""
            area = ""
            address = ""

        register_button = st.button(t("Create Account"))

        if register_button:

            if (
                not full_name.strip()
                or not username.strip()
                or not mobile.strip()
            ):

                st.error("Please fill all personal details.")

            elif len(mobile) != 10 or not mobile.isdigit():

                st.error("Enter a valid 10-digit mobile number.")

            elif len(password) < 8:

                st.error("Password must contain at least 8 characters.")

            elif password != confirm_password:

                st.error("Passwords do not match.")

            elif role == "Shop Owner" and (
                not store_name.strip()
                or not state.strip()
                or not district.strip()
                or not area.strip()
            ):

                st.error("Please fill all required store details.")

            else:

                password_hash = bcrypt.hashpw(
                    password.encode("utf-8"),
                    bcrypt.gensalt()
                ).decode("utf-8")

                user_role = (
                    "owner"
                    if role == "Shop Owner"
                    else "customer"
                )

                conn = get_connection()

                try:

                    cursor = conn.cursor()
                    new_store_id = None

                    if role == "Shop Owner":

                        cursor.execute(
                            """
                            INSERT INTO stores
                            (
                                store_name,
                                owner_name,
                                mobile,
                                state,
                                district,
                                area,
                                address
                            )
                            VALUES (?, ?, ?, ?, ?, ?, ?)
                            """,
                            (
                                store_name,
                                full_name,
                                mobile,
                                state,
                                district,
                                area,
                                address
                            )
                        )

                        new_store_id = cursor.lastrowid

                    cursor.execute(
                        """
                        INSERT INTO users
                        (
                            full_name,
                            username,
                            mobile,
                            password_hash,
                            password_salt,
                            role,
                            store_id
                        )
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                        """,
                        (
                            full_name,
                            username,
                            mobile,
                            password_hash,
                            "bcrypt",
                            user_role,
                            new_store_id
                        )
                    )

                    conn.commit()

                    st.success(
                        "Account created successfully! Please go to Login."
                    )

                except sqlite3.IntegrityError:

                    conn.rollback()

                    st.error(
                        "This username already exists. "
                        "Please choose another username."
                    )

                finally:

                    conn.close()

    else:

        st.subheader("Login to Your Account")

        login_role = st.selectbox(
            "Login As",
            ["Shop Owner", "Customer"]
        )

        login_username = st.text_input("Username")

        login_password = st.text_input(
            "Password",
            type="password"
        )

        if st.button("Login"):

            conn = get_connection()

            user = conn.execute(
                """
                SELECT id, full_name, username,
                       password_hash, role, store_id, mobile
                FROM users
                WHERE username = ?
                """,
                (login_username,)
            ).fetchone()

            conn.close()

            expected_role = (
                "owner"
                if login_role == "Shop Owner"
                else "customer"
            )

            if user is None:

                st.error("Username not found.")

            elif user[4] != expected_role:

                st.error("Please select the correct login type.")


            elif bcrypt.checkpw(
                login_password.encode("utf-8"),
                user[3].encode("utf-8")
            ):

                st.session_state.logged_in = True
                st.session_state.user_role = user[4]
                st.session_state.user_name = user[1]
                st.session_state.user_store_id = user[5]
                st.session_state.user_mobile = user[6] or ""

                st.success("Login successful!")
                st.rerun()

            else:

                st.error("Incorrect password.")

    st.stop()


# --------------------------------------------------
# LOGGED-IN USER
# --------------------------------------------------

st.sidebar.success(
    f"Welcome, {st.session_state.user_name}"
)

if st.sidebar.button("Logout"):

    st.session_state.logged_in = False
    st.session_state.user_role = None
    st.session_state.user_store_id = None
    st.session_state.user_name = ""
    st.session_state.user_mobile = ""
    st.session_state.shopping_cart = []
    st.session_state.cart_store_id = None

    st.rerun()


# --------------------------------------------------
# CUSTOMER PORTAL
# --------------------------------------------------

if st.session_state.user_role == "customer":

    st.title("🛒 Customer Shopping Portal")
    st.subheader(f"Welcome, {st.session_state.user_name}!")
    st.write("Select a Kirana store, add products to your cart, and place an online order.")

    conn = get_connection()
    stores = conn.execute(
        """SELECT id, store_name, district, area
        FROM stores ORDER BY store_name"""
    ).fetchall()
    conn.close()

    if not stores:
        st.info("No Kirana stores are registered yet.")
        st.stop()

    store_options = {
        f"{row[1]} - {row[3] or 'Area not specified'}, {row[2] or ''}": row[0]
        for row in stores
    }
    selected_store = st.selectbox("Choose a Kirana Store", list(store_options.keys()))
    customer_store_id = store_options[selected_store]

    # Keep each cart connected to the store selected by the customer.
    if st.session_state.cart_store_id != customer_store_id:
        st.session_state.shopping_cart = []
        st.session_state.cart_store_id = customer_store_id

    conn = get_connection()
    products = conn.execute(
        """SELECT id, name, category, price, quantity
        FROM products WHERE store_id = ? ORDER BY name""",
        (customer_store_id,)
    ).fetchall()
    conn.close()

    st.subheader("Available Products")
    if products:
        product_df = pd.DataFrame(
            [(row[1], row[2], row[3], row[4]) for row in products],
            columns=["Product Name", "Category", "Price (₹)", "Available Stock"]
        )
        st.dataframe(product_df, use_container_width=True)

        in_stock_products = [row for row in products if row[4] > 0]
        if in_stock_products:
            product_labels = {
                f"{row[1]} — ₹{row[3]:.2f} (Stock: {row[4]})": row
                for row in in_stock_products
            }
            st.subheader("Add Products to Cart")
            chosen_label = st.selectbox("Choose Product", list(product_labels.keys()))
            chosen_product = product_labels[chosen_label]
            quantity = st.number_input(
                "Enter Quantity", min_value=1,
                max_value=int(chosen_product[4]), step=1, key="customer_cart_quantity"
            )
            if st.button("🛒 Add to Cart"):
                existing = next(
                    (item for item in st.session_state.shopping_cart
                     if item["product_id"] == chosen_product[0]), None
                )
                already_added = existing["quantity"] if existing else 0
                if already_added + int(quantity) > int(chosen_product[4]):
                    st.error("Cart quantity cannot be greater than available stock.")
                elif existing:
                    existing["quantity"] += int(quantity)
                    st.success("Cart quantity updated!")
                    st.rerun()
                else:
                    st.session_state.shopping_cart.append({
                        "product_id": chosen_product[0],
                        "product_name": chosen_product[1],
                        "price": float(chosen_product[3]),
                        "quantity": int(quantity)
                    })
                    st.success("Product added to your cart!")
                    st.rerun()
        else:
            st.warning("All products in this store are currently out of stock.")
    else:
        st.info("No products are available in this store yet.")

    st.divider()
    st.subheader("🛒 Your Shopping Cart")

    if not st.session_state.shopping_cart:
        st.info("Your cart is empty. Add a product to continue.")
    else:
        cart_total = 0.0
        for index, item in enumerate(st.session_state.shopping_cart):
            line_total = item["price"] * item["quantity"]
            cart_total += line_total
            col_a, col_b, col_c, col_d = st.columns([4, 2, 2, 1])
            col_a.write(item["product_name"])
            col_b.write(f"₹{item['price']:.2f}")
            col_c.write(f"Qty: {item['quantity']}")
            if col_d.button("Remove", key=f"remove_cart_{item['product_id']}"):
                st.session_state.shopping_cart.pop(index)
                st.rerun()
            st.caption(f"Item total: ₹{line_total:.2f}")

        st.markdown(f"### Cart Total: ₹{cart_total:.2f}")
        st.subheader("Place Your Order")
        customer_mobile = st.text_input(
            "Mobile Number", value=st.session_state.user_mobile, key="online_order_mobile"
        )
        payment_method = st.selectbox("Payment Method", ["Cash", "UPI"], key="online_order_payment")

        if st.button("Place Online Order", type="primary"):
            if len(customer_mobile) != 10 or not customer_mobile.isdigit():
                st.error("Please enter a valid 10-digit mobile number.")
            else:
                invoice_number = "ORD-" + datetime.now().strftime("%Y%m%d%H%M%S%f")
                conn = get_connection()
                try:
                    # Recheck stock and save the order as one database transaction.
                    for item in st.session_state.shopping_cart:
                        result = conn.execute(
                            """UPDATE products SET quantity = quantity - ?
                            WHERE id = ? AND store_id = ? AND quantity >= ?""",
                            (item["quantity"], item["product_id"], customer_store_id, item["quantity"])
                        )
                        if result.rowcount == 0:
                            raise ValueError(
                                f"Not enough stock for {item['product_name']}. Please refresh your cart."
                            )

                    conn.execute(
                        """INSERT INTO sales
                        (invoice_number, store_id, customer_name, customer_mobile,
                         order_type, payment_method, subtotal, total_amount, order_status)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                        (invoice_number, customer_store_id, st.session_state.user_name,
                         customer_mobile, "Online", payment_method, cart_total,
                         cart_total, "Placed")
                    )
                    sale_id = conn.execute(
                        "SELECT id FROM sales WHERE invoice_number = ?", (invoice_number,)
                    ).fetchone()[0]

                    for item in st.session_state.shopping_cart:
                        conn.execute(
                            """INSERT INTO sale_items
                            (sale_id, product_id, product_name, quantity, unit_price, line_total)
                            VALUES (?, ?, ?, ?, ?, ?)""",
                            (sale_id, item["product_id"], item["product_name"],
                             item["quantity"], item["price"], item["price"] * item["quantity"])
                        )
                    conn.commit()

                except Exception as error:
                    conn.rollback()
                    st.error(f"Could not place order: {error}")
                    conn.close()
                    st.stop()
                finally:
                    conn.close()

                try:
                    store_row = next(row for row in stores if row[0] == customer_store_id)
                    store_name = store_row[1]
                    store_address = f"{store_row[3] or ''}, {store_row[2] or ''}"
                    pdf_path = generate_bill(
                        invoice_number, store_name, store_address,
                        st.session_state.user_name, customer_mobile,
                        [{"product_name": item["product_name"],
                          "quantity": item["quantity"], "price": item["price"]}
                         for item in st.session_state.shopping_cart],
                        payment_method, cart_total
                    )
                    st.success("Your online order has been placed successfully!")
                    st.write("**Order Number:**", invoice_number)
                    st.write("**Order Status:** Placed")
                    st.write("**Total Amount:** ₹", f"{cart_total:.2f}")
                    with open(pdf_path, "rb") as pdf_file:
                        st.download_button(
                            "📄 Download Order Bill", pdf_file.read(),
                            file_name=f"{invoice_number}.pdf", mime="application/pdf"
                        )
                except Exception as error:
                    st.success(f"Your order {invoice_number} was placed successfully.")
                    st.warning(f"The order bill could not be created: {error}")

                st.session_state.shopping_cart = []
                st.rerun()

    st.stop()


# --------------------------------------------------
# SHOP OWNER PORTAL
# --------------------------------------------------

if st.session_state.user_role == "owner":

    selected_store_id = st.session_state.user_store_id

    conn = get_connection()

    store = conn.execute(
        """
        SELECT store_name, owner_name, mobile,
               state, district, area, address
        FROM stores
        WHERE id = ?
        """,
        (selected_store_id,)
    ).fetchone()

    conn.close()

    if store is None:

        st.error("Your registered store could not be found.")
        st.stop()

    st.title("🛒 Smart Kirana Management System")

    st.subheader(
        "AI-Enabled Smart Kirana Management and POS Platform for Rural Retail"
    )

   
    st.sidebar.title("Shop Owner Menu")

    option = st.sidebar.selectbox(
        "Choose Module",
        [
            "Home",
            "Store Management",
            "Products",
            "Billing",
            "Online Orders",
            "Customers",
            "Stock Management",
            "AI Prediction",
            "Reports"
        ]
    )

    st.title("🛒 Smart Kirana Management System")

    # --------------------------------------------------
    # HOME
    # --------------------------------------------------

    if option == "Home":

        st.header("Welcome to Smart Kirana Management System")

    
    # --------------------------------------------------
    # HOME DASHBOARD
    # --------------------------------------------------

    if option == "Home":

        st.header("Dashboard")

        st.success(f"Welcome to {store[0]}!")

        conn = get_connection()

        total_products = conn.execute(
            "SELECT COUNT(*) FROM products WHERE store_id = ?",
            (selected_store_id,)
        ).fetchone()[0]

        low_stock = conn.execute(
            """
            SELECT COUNT(*) FROM products
            WHERE quantity <= 5 AND store_id = ?
            """,
            (selected_store_id,)
        ).fetchone()[0]

        total_stock = conn.execute(
            """
            SELECT COALESCE(SUM(quantity), 0)
            FROM products WHERE store_id = ?
            """,
            (selected_store_id,)
        ).fetchone()[0]

        conn.close()

        col1, col2, col3 = st.columns(3)

        col1.metric("Total Products", total_products)
        col2.metric("Total Stock", total_stock)
        col3.metric("Low Stock Items", low_stock)

        st.info("Select a module from the left menu.")

    # --------------------------------------------------
    # STORE MANAGEMENT
    # --------------------------------------------------

    elif option == "Store Management":

        st.header("🏪 My Store Details")

        st.write("**Store Name:**", store[0])
        st.write("**Owner Name:**", store[1])
        st.write("**Mobile Number:**", store[2])
        st.write("**State:**", store[3])
        st.write("**District:**", store[4])
        st.write("**Village / Town:**", store[5])
        st.write("**Address:**", store[6])

        st.info(
            "This account can manage only its own registered store."
        )

    # --------------------------------------------------
    # PRODUCT MANAGEMENT
    # --------------------------------------------------

    elif option == "Products":

        st.header("📦 Product Management")

        st.subheader("Select Product from Catalogue")

        catalog = get_product_catalog()

        product_options = [
            f"{p['name']} - {p['brand']}"
            for p in catalog
        ]

        selected_product = st.selectbox(
            "Choose Product",
            product_options
        )

        product_index = product_options.index(selected_product)
        product = catalog[product_index]

        col1, col2 = st.columns(2)

        with col1:

            image_path = product.get("image")

            if image_path and os.path.exists(image_path):
                st.image(
                    image_path,
                    caption=product["name"],
                    width=250
                )
            else:
                st.info("Product image is not available yet.")

        with col2:

            st.write("**Product Name:**", product["name"])
            st.write("**Brand:**", product["brand"])
            st.write("**Category:**", product["category"])

        st.divider()

        st.subheader("Enter Price and Stock")

        price = st.number_input(
            "Product Price (₹)",
            min_value=0.0,
            step=1.0
        )

        quantity = st.number_input(
            "Available Stock",
            min_value=0,
            step=1
        )

        if st.button("Add Product to My Store"):

            conn = get_connection()

            try:

                existing_product = conn.execute(
                    """
                    SELECT id FROM products
                    WHERE name = ? AND category = ? AND store_id = ?
                    """,
                    (
                        product["name"],
                        product["category"],
                        selected_store_id
                    )
                ).fetchone()

                if existing_product:

                    st.warning(
                        "This product is already in your store."
                    )

                else:

                    conn.execute(
                        """
                        INSERT INTO products
                        (name, category, price, quantity, store_id)
                        VALUES (?, ?, ?, ?, ?)
                        """,
                        (
                            product["name"],
                            product["category"],
                            price,
                            quantity,
                            selected_store_id
                        )
                    )

                    conn.commit()

                    st.success("Product added successfully!")

            except Exception as e:

                conn.rollback()
                st.error(f"Product error: {e}")

            finally:

                conn.close()

        st.divider()

        st.subheader("Available Products")

        conn = get_connection()

        products = conn.execute(
            """
            SELECT id, name, category, price, quantity
            FROM products
            WHERE store_id = ?
            """,
            (selected_store_id,)
        ).fetchall()

        conn.close()

        if products:

            df = pd.DataFrame(
                products,
                columns=[
                    "ID", "Product Name", "Category",
                    "Price", "Quantity"
                ]
            )

            st.dataframe(
                df,
                use_container_width=True
            )

        else:

            st.info("No products added to this store yet.")

    # --------------------------------------------------
    # BILLING MODULE - PDF INVOICE
    # --------------------------------------------------

    elif option == "Billing":

        st.header("🧾 POS Billing")

        customer_name = st.text_input("Customer Name")
        customer_mobile = st.text_input("Customer Mobile Number")

        conn = get_connection()

        products = conn.execute(
            """
            SELECT id, name, price, quantity
            FROM products
            WHERE store_id = ?
            """,
            (selected_store_id,)
        ).fetchall()

        conn.close()

        if products:

            product_options = {
                f"{p[1]} - ₹{p[2]} (Stock: {p[3]})": p
                for p in products
            }

            selected_label = st.selectbox(
                "Choose Product",
                list(product_options.keys())
            )

            product_details = product_options[selected_label]

            product_id = product_details[0]
            selected_product = product_details[1]
            item_price = product_details[2]
            available_stock = product_details[3]

            st.write("Product Price: ₹", item_price)
            st.write("Available Stock:", available_stock)

            if available_stock > 0:

                item_quantity = st.number_input(
                    "Enter Quantity",
                    min_value=1,
                    max_value=int(available_stock),
                    step=1
                )

                payment_method = st.selectbox(
                    "Select Payment Method",
                    ["Cash", "UPI"]
                )

                total = item_price * item_quantity

                st.divider()

                st.subheader("Bill Summary")

                st.write("Customer:", customer_name)
                st.write("Product:", selected_product)
                st.write("Price: ₹", item_price)
                st.write("Quantity:", item_quantity)
                st.write("Payment Method:", payment_method)

                st.subheader("Total Amount")

                st.success(f"₹ {total:.2f}")

                if st.button("Generate Bill"):

                    if customer_name.strip() == "":

                        st.error("Please enter customer name.")

                    elif (
                        len(customer_mobile) != 10
                        or not customer_mobile.isdigit()
                    ):

                        st.error(
                            "Please enter a valid 10-digit mobile number."
                        )

                    else:

                        invoice_number = (
                            "INV-" +
                            datetime.now().strftime("%Y%m%d%H%M%S%f")
                        )

                        conn = get_connection()

                        try:

                            update_result = conn.execute(
                                """
                                UPDATE products
                                SET quantity = quantity - ?
                                WHERE id = ?
                                AND store_id = ?
                                AND quantity >= ?
                                """,
                                (
                                    item_quantity,
                                    product_id,
                                    selected_store_id,
                                    item_quantity
                                )
                            )

                            if update_result.rowcount == 0:

                                raise ValueError(
                                    "Insufficient stock. Refresh and try again."
                                )

                            conn.execute(
                                """
                                INSERT INTO sales (
                                    invoice_number,
                                    store_id,
                                    customer_name,
                                    customer_mobile,
                                    order_type,
                                    payment_method,
                                    subtotal,
                                    total_amount,
                                    order_status
                                )
                                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                                """,
                                (
                                    invoice_number,
                                    selected_store_id,
                                    customer_name,
                                    customer_mobile,
                                    "Offline",
                                    payment_method,
                                    total,
                                    total,
                                    "Completed"
                                )
                            )

                            sale_id = conn.execute(
                                """
                                SELECT id FROM sales
                                WHERE invoice_number = ?
                                """,
                                (invoice_number,)
                            ).fetchone()[0]

                            conn.execute(
                                """
                                INSERT INTO sale_items (
                                    sale_id,
                                    product_id,
                                    product_name,
                                    quantity,
                                    unit_price,
                                    line_total
                                )
                                VALUES (?, ?, ?, ?, ?, ?)
                                """,
                                (
                                    sale_id,
                                    product_id,
                                    selected_product,
                                    item_quantity,
                                    item_price,
                                    total
                                )
                            )

                            conn.commit()

                        except Exception as e:

                            conn.rollback()
                            conn.close()

                            st.error(f"Billing error: {e}")
                            st.stop()

                        conn.close()

                        try:

                            store_name = store[0] or "Smart Kirana Store"
                            store_address = store[6] or "India"

                            pdf_path = generate_bill(
                                invoice_number,
                                store_name,
                                store_address,
                                customer_name,
                                customer_mobile,
                                [
                                    {
                                        "product_name": selected_product,
                                        "quantity": item_quantity,
                                        "price": item_price
                                    }
                                ],
                                payment_method,
                                total
                            )

                            st.success(
                                "Bill generated and saved successfully!"
                            )

                            st.subheader("📄 Invoice Details")

                            st.write("**Invoice Number:**", invoice_number)
                            st.write("**Customer:**", customer_name)
                            st.write("**Mobile:**", customer_mobile)
                            st.write("**Product:**", selected_product)
                            st.write("**Quantity:**", item_quantity)
                            st.write("**Total Amount:** ₹", total)
                            st.write("**Payment:**", payment_method)

                            with open(pdf_path, "rb") as pdf_file:

                                st.download_button(
                                    label="📄 Download PDF Bill",
                                    data=pdf_file.read(),
                                    file_name=f"{invoice_number}.pdf",
                                    mime="application/pdf"
                                )

                            st.info(
                                "Remaining Stock: "
                                f"{available_stock - item_quantity}"
                            )

                        except Exception as e:

                            st.error(
                                "Sale was saved, but PDF generation failed: "
                                f"{e}"
                            )

            else:

                st.warning("This product is out of stock.")

        else:

            st.warning("Please add products to this store first.")


        
    # --------------------------------------------------
    # ONLINE ORDERS
    # --------------------------------------------------

    elif option == "Online Orders":

        st.header("🛍️ Online Customer Orders")

        conn = get_connection()

        orders = conn.execute(
            """
            SELECT id, invoice_number, customer_name, customer_mobile,
                   total_amount, payment_method, order_status, created_at
            FROM sales
            WHERE store_id = ? AND order_type = 'Online'
            ORDER BY id DESC
            """,
            (selected_store_id,)
        ).fetchall()

        conn.close()

        if not orders:
            st.info("No online orders found for your store yet.")

        else:

            st.write(f"Total Online Orders: {len(orders)}")
            
            st.subheader("📋 All Online Orders")
            search_order = st.text_input(
                "🔍 Search by Customer Name, Invoice Number or Mobile"
            )

            if search_order:
                filtered_orders = [
                    order for order in orders
                    if search_order.lower() in str(order[1]).lower()
                    or search_order.lower() in str(order[2]).lower()
                    or search_order.lower() in str(order[3]).lower()
                ]
            else:
                filtered_orders = orders
            

            all_orders_df = pd.DataFrame(
              filtered_orders,
                columns=[
                    "Order ID",
                    "Invoice Number",
                    "Customer Name",
                    "Mobile Number",
                    "Total Amount",
                    "Payment Method",
                    "Order Status",
                    "Order Date"
                ]
            )

            st.dataframe(
                all_orders_df,
                width="stretch",
                hide_index=True
            )

           
            order_options = {
                f"{o[1]} | {o[2]} | ₹{o[4]:.2f}": o
                for o in orders
            }

            selected_order_label = st.selectbox(
                "Select an Order",
                list(order_options.keys()),
                key="online_order_selector"
            )

            selected_order = order_options[selected_order_label]

            order_id = selected_order[0]

            st.subheader("Order Details")

            st.write("Invoice Number:", selected_order[1])
            st.write("Customer Name:", selected_order[2])
            st.write("Mobile Number:", selected_order[3])
            st.write("Total Amount: ₹", selected_order[4])
            st.write("Payment Method:", selected_order[5])
            st.write("Order Status:", selected_order[6])
            st.write("Order Date:", selected_order[7])

            st.subheader("Ordered Products")

            conn = get_connection()

            items = conn.execute(
                """
                SELECT product_name, quantity, unit_price, line_total
                FROM sale_items
                WHERE sale_id = ?
                """,
                (order_id,)
            ).fetchall()

            conn.close()

            items_df = pd.DataFrame(
                items,
                columns=["Product", "Quantity", "Unit Price", "Total"]
            )

            st.dataframe(items_df, width="stretch")

            st.subheader("Update Order Status")

            status_options = [
                "Placed",
                "Accepted",
                "Preparing",
                "Delivered",
                "Cancelled"
            ]

            current_status = selected_order[6]

            if current_status not in status_options:
                status_options.append(current_status)

            selected_status = st.selectbox(
                "Select New Status",
                status_options,
                index=status_options.index(current_status),
                key=f"online_order_status_{order_id}"
            )

            # SMS NOTIFICATION PREVIEW
            st.subheader("📩 SMS Notification Preview")

            message = (
                f"Hello {selected_order[2]}, "
                f"your order {selected_order[1]} "
                f"is now {selected_status}. "
                "Thank you for shopping with us!"
            )

            st.info(message)

            # UPDATE ORDER STATUS
            if st.button(
                "Update Order Status",
                key=f"update_online_order_{order_id}"
            ):

                conn = get_connection()

                conn.execute(
                    """
                    UPDATE sales
                    SET order_status = ?
                    WHERE id = ? AND store_id = ?
                    AND order_type = 'Online'
                    """,
                    (selected_status, order_id, selected_store_id)
                )

                conn.commit()
                conn.close()

                st.success("Order status updated successfully!")

                st.rerun()


    
    # --------------------------------------------------
    # CUSTOMER MANAGEMENT
    # --------------------------------------------------

    elif option == "Customers":

        st.header("👥 Customer Management")

        customer_name = st.text_input("Enter Customer Name")
        mobile = st.text_input("Enter Mobile Number")

        if st.button("Save Customer"):

            if customer_name.strip() == "":
                st.error("Please enter customer name.")

            elif len(mobile) != 10 or not mobile.isdigit():
                st.error("Please enter a valid 10-digit mobile number.")

            else:

                conn = get_connection()

                existing_customer = conn.execute(
                    """
                    SELECT id FROM customers
                    WHERE mobile = ? AND store_id = ?
                    """,
                    (mobile, selected_store_id)
                ).fetchone()

                if existing_customer:

                    st.error(
                        "Customer with this mobile number already exists!"
                    )

                else:

                    conn.execute(
                        """
                        INSERT INTO customers
                        (name, mobile, store_id)
                        VALUES (?, ?, ?)
                        """,
                        (customer_name.strip(), mobile, selected_store_id)
                    )

                    conn.commit()
                    st.success("Customer saved successfully!")

                conn.close()
                st.rerun()

        st.divider()

        st.subheader("Registered Customers")

        search_customer = st.text_input(
            "🔍 Search by Customer Name or Mobile Number"
        )

        conn = get_connection()

        customers = conn.execute(
            """
            SELECT id, name, mobile
            FROM customers
            WHERE store_id = ?
            """,
            (selected_store_id,)
        ).fetchall()

        conn.close()

        if customers:

            df = pd.DataFrame(
                customers,
                columns=["ID", "Customer Name", "Mobile Number"]
            )

            if search_customer:

                df = df[
                    df["Customer Name"].str.contains(
                        search_customer,
                        case=False,
                        na=False
                    )
                    |
                    df["Mobile Number"].str.contains(
                        search_customer,
                        case=False,
                        na=False
                    )
                ]

            if not df.empty:

                st.dataframe(
                    df,
                    use_container_width=True,
                    hide_index=True
                )

            else:

                st.warning("No matching customers found.")

        else:

            st.info("No customers registered in this store yet.")

    # --------------------------------------------------
    # STOCK MANAGEMENT
    # --------------------------------------------------

    elif option == "Stock Management":

        st.header("📊 Stock Management")

        conn = get_connection()

        products = conn.execute(
            """
            SELECT id, name, quantity
            FROM products
            WHERE store_id = ?
            """,
            (selected_store_id,)
        ).fetchall()

        conn.close()

        if products:

            df = pd.DataFrame(
                products,
                columns=["ID", "Product Name", "Available Quantity"]
            )

            st.subheader("Available Stock")
            st.dataframe(df, use_container_width=True)

            st.divider()

            st.subheader("Update Product Stock")

            product_options = {
                f"{p[1]} (Stock: {p[2]})": p
                for p in products
            }

            selected_label = st.selectbox(
                "Select Product",
                list(product_options.keys())
            )

            selected_details = product_options[selected_label]

            product_id = selected_details[0]
            current_stock = selected_details[2]

            st.write("Current Stock:", current_stock)

            new_quantity = st.number_input(
                "Enter New Quantity",
                min_value=0,
                step=1,
                value=int(current_stock)
            )

            if st.button("Update Stock"):

                conn = get_connection()

                conn.execute(
                    """
                    UPDATE products
                    SET quantity = ?
                    WHERE id = ? AND store_id = ?
                    """,
                    (new_quantity, product_id, selected_store_id)
                )

                conn.commit()
                conn.close()

                st.success("Stock updated successfully!")
                st.rerun()

            st.divider()

            st.subheader("Low Stock Alerts")

            low_stock = [
                p for p in products if p[2] <= 5
            ]

            if low_stock:

                for item in low_stock:

                    st.warning(
                        f"{item[1]} has only {item[2]} items remaining!"
                    )

            else:

                st.success("All products have sufficient stock.")

        else:

            st.info("Please add products first.")

    # --------------------------------------------------
    # AI PREDICTION
    # --------------------------------------------------

    elif option == "AI Prediction":

        st.header("🤖 AI-Based Demand Prediction")

        st.write(
            "This module checks current product stock "
            "and provides restocking suggestions."
        )

        conn = get_connection()

        products = conn.execute(
            """
            SELECT name, quantity
            FROM products
            WHERE store_id = ?
            """,
            (selected_store_id,)
        ).fetchall()

        conn.close()

        if products:

            st.subheader("Product Demand Analysis")

            for product in products:

                product_name = product[0]
                stock = product[1]

                if stock <= 5:

                    st.warning(
                        f"{product_name}: High Priority - Purchase more stock."
                    )

                elif stock <= 15:

                    st.info(
                        f"{product_name}: Medium Priority - Maintain sufficient stock."
                    )

                else:

                    st.success(
                        f"{product_name}: Stock is sufficient."
                    )

            st.caption(
                "Note: These recommendations use stock-level rules, "
                "not a trained machine learning model."
            )

        else:

            st.info("Please add products before prediction.")

    # --------------------------------------------------
    # REPORTS
    # --------------------------------------------------

    elif option == "Reports":

        st.header("📊 Reports and Analytics")

        conn = get_connection()

        total_products = conn.execute(
            """
            SELECT COUNT(*)
            FROM products
            WHERE store_id = ?
            """,
            (selected_store_id,)
        ).fetchone()[0]

        total_customers = conn.execute(
            """
            SELECT COUNT(*)
            FROM customers
            WHERE store_id = ?
            """,
            (selected_store_id,)
        ).fetchone()[0]

        total_stock = conn.execute(
            """
            SELECT COALESCE(SUM(quantity), 0)
            FROM products
            WHERE store_id = ?
            """,
            (selected_store_id,)
        ).fetchone()[0]

        low_stock = conn.execute(
            """
            SELECT id, name, category, price, quantity
            FROM products
            WHERE quantity <= 5 AND store_id = ?
            """,
            (selected_store_id,)
        ).fetchall()

        products = conn.execute(
            """
            SELECT id, name, category, price, quantity
            FROM products
            WHERE store_id = ?
            """,
            (selected_store_id,)
        ).fetchall()

        total_sales = conn.execute(
            """
            SELECT COALESCE(SUM(total_amount), 0)
            FROM sales
            WHERE store_id = ?
            """,
            (selected_store_id,)
        ).fetchone()[0]

        total_bills = conn.execute(
            """
            SELECT COUNT(*)
            FROM sales
            WHERE store_id = ?
            """,
            (selected_store_id,)
        ).fetchone()[0]

        conn.close()

        st.subheader("Business Summary")

        col1, col2, col3 = st.columns(3)

        col1.metric("Total Products", total_products)
        col2.metric("Total Customers", total_customers)
        col3.metric("Total Stock", total_stock)

        col4, col5 = st.columns(2)

        col4.metric("Total Sales", f"₹ {total_sales:.2f}")
        col5.metric("Total Bills", total_bills)

        st.divider()

        st.subheader("Low Stock Products")

        if low_stock:

            low_df = pd.DataFrame(
                low_stock,
                columns=[
                    "ID", "Product Name", "Category",
                    "Price", "Quantity"
                ]
            )

            st.dataframe(low_df, use_container_width=True)

        else:

            st.success("No low-stock products.")

        st.divider()

        st.subheader("Complete Product Report")

        if products:

            df = pd.DataFrame(
                products,
                columns=[
                    "ID", "Product Name", "Category",
                    "Price", "Quantity"
                ]
            )

            st.dataframe(df, use_container_width=True)

        else:

            st.info("No products available in this store.")

        st.success("Reports generated successfully!")
