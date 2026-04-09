import streamlit as st
import sqlite3
import joblib
from datetime import datetime
import pandas as pd

# ---------------- CONFIG ----------------
st.set_page_config(page_title="Fraud Detection", page_icon="🛡️")

# ---------------- LOAD MODEL ----------------
@st.cache_resource
def load_model():
    return joblib.load("best_model.pkl")

model = load_model()

# ---------------- DATABASE ----------------
def get_db():
    return sqlite3.connect("fraud_app.db")

# ---------------- AUTH FUNCTIONS ----------------
def user_exists(u):
    conn = get_db()
    c = conn.cursor()
    c.execute("SELECT * FROM users WHERE username=?", (u,))
    data = c.fetchone()
    conn.close()
    return data is not None

def register_user(u, p):
    conn = get_db()
    c = conn.cursor()
    try:
        c.execute("INSERT INTO users VALUES (?, ?)", (u, p))
        conn.commit()
        return True
    except:
        return False
    finally:
        conn.close()

def login_user(u, p):
    conn = get_db()
    c = conn.cursor()
    c.execute("SELECT * FROM users WHERE username=? AND password=?", (u, p))
    data = c.fetchone()
    conn.close()
    return data is not None

# ---------------- SESSION ----------------
if "page" not in st.session_state:
    st.session_state.page = "login"

if "user" not in st.session_state:
    st.session_state.user = None

# ---------------- UI ----------------
st.title("🛡️ Credit Card Fraud Detection System")

# ---------------- LOGIN PAGE ----------------
if st.session_state.page == "login":

    st.subheader("Login")

    username = st.text_input("Username")
    password = st.text_input("Password", type="password")

    if st.button("Login"):

        if not username or not password:
            st.warning("Please enter both fields")

        elif not user_exists(username):
            st.error("Username does not exist!")
            st.info("Redirecting to Register page...")
            st.session_state.page = "register"
            st.rerun()

        elif not login_user(username, password):
            st.error("Incorrect password")

        else:
            st.success("Login successful!")
            st.session_state.user = username
            st.session_state.page = "app"
            st.rerun()

# ---------------- REGISTER PAGE ----------------
elif st.session_state.page == "register":

    st.subheader("Register")

    username = st.text_input("Create Username")
    password = st.text_input("Create Password", type="password")

    if st.button("Register"):

        if not username or not password:
            st.warning("Fill all fields")

        elif user_exists(username):
            st.error("Username already exists")

        else:
            register_user(username, password)
            st.success("Registered successfully! Please login.")
            st.session_state.page = "login"
            st.rerun()

    if st.button("Back to Login"):
        st.session_state.page = "login"
        st.rerun()

# ---------------- MAIN APP ----------------
elif st.session_state.page == "app":

    st.sidebar.success(f"Logged in as {st.session_state.user}")

    menu = st.sidebar.radio("Menu", ["Predict", "History", "Logout"])

    # -------- PREDICT --------
    if menu == "Predict":

        st.subheader("Enter Transaction Features")

        # 🔴 Fraud Example Button
        if st.button("🔴 Load Fraud Example"):
            fraud_example = [3.2, -4.1, 2.8, -3.5, 4.0, -2.9, 3.7, -3.2, 2.5, -4.0,
                             3.8, -3.6, 2.9, -3.1, 3.4, -2.8, 3.1, -3.3, 2.7, -3.9,
                             3.5, -3.0, 2.6, -3.4, 3.3, -2.7, 3.0, -3.2, 2.8, 500.0]

            for i, val in enumerate(fraud_example):
                st.session_state[f"f{i}"] = str(val)

            st.success("Fraud example loaded!")
            st.rerun()

        # 🟢 Legitimate Example Button
        if st.button("🟢 Load Legitimate Example"):
            legit_example = [0.1] * 30

            for i, val in enumerate(legit_example):
                st.session_state[f"f{i}"] = str(val)

            st.success("Legitimate example loaded!")
            st.rerun()

        # Input fields
        features = []
        cols = st.columns(4)

        for i in range(30):
            with cols[i % 4]:
                val = st.text_input(f"Feature {i+1}", key=f"f{i}")
                features.append(val)

        # -------- PREDICT BUTTON (FIXED INDENTATION) --------
        if st.button("Predict"):
            try:
                features = [float(x) for x in features]

                # 👉 Probability logic
                prob = model.predict_proba([features])[0][1]

                # 👉 Threshold = 0.25
                if prob > 0.25:
                    result = "Fraud"
                else:
                    result = "Legitimate"

                # 👉 Display only result
                if result == "Fraud":
                    st.error("🚨 Fraud Detected")
                else:
                    st.success("✅ Legitimate Transaction")

                # 👉 Save history
                conn = get_db()
                c = conn.cursor()

                c.execute(
                    "INSERT INTO history(username,result,timestamp) VALUES(?,?,?)",
                    (st.session_state.user,
                     result,
                     datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
                )

                conn.commit()
                conn.close()

            except:
                st.error("Enter valid numeric values")

    # -------- HISTORY --------
    elif menu == "History":

        st.subheader("Prediction History")

        conn = get_db()
        df = pd.read_sql_query(
            "SELECT * FROM history WHERE username=?",
            conn,
            params=(st.session_state.user,)
        )
        conn.close()

        if df.empty:
            st.info("No history yet")
        else:
            st.dataframe(df)

    # -------- LOGOUT --------
    elif menu == "Logout":
        st.session_state.user = None
        st.session_state.page = "login"
        st.rerun()