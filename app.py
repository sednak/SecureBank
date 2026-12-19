
import streamlit as st
import sqlite3
import hashlib
import os
import json
import base64
import pandas as pd

from Crypto.PublicKey import RSA
from Crypto.Cipher import AES, PKCS1_OAEP
from Crypto.Random import get_random_bytes

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DATA_DIR = os.path.join(BASE_DIR, "data")
DB = os.path.join(DATA_DIR, "securebank.db")

KEY_DIR = os.path.join(DATA_DIR, "keys")

# Create required folders automatically
os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(KEY_DIR, exist_ok=True)

# Generate RSA keys if they do not exist
if not os.path.exists(f"{KEY_DIR}/private.pem"):
    key = RSA.generate(2048)

    with open(f"{KEY_DIR}/private.pem", "wb") as f:
        f.write(key.export_key())

    with open(f"{KEY_DIR}/public.pem", "wb") as f:
        f.write(key.publickey().export_key())

with open(f"{KEY_DIR}/public.pem", "rb") as f:
    public_key = RSA.import_key(f.read())

with open(f"{KEY_DIR}/private.pem", "rb") as f:
    private_key = RSA.import_key(f.read())


# DATABASE SETUP
def setup_database():
    conn = sqlite3.connect(DB)
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        user_id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS accounts (
        account_id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        account_number TEXT UNIQUE NOT NULL,
        balance REAL DEFAULT 10000,
        FOREIGN KEY(user_id) REFERENCES users(user_id)
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS transactions (
        transaction_id INTEGER PRIMARY KEY AUTOINCREMENT,
        sender_account TEXT NOT NULL,
        receiver_account TEXT NOT NULL,
        amount REAL NOT NULL,
        transaction_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        encrypted_data TEXT,
        encrypted_key TEXT,
        nonce TEXT,
        auth_tag TEXT
    )
    """)

    conn.commit()
    conn.close()


setup_database()


# PASSWORD SECURITY
def hash_password(password):
    salt = os.urandom(16)

    hashed = hashlib.pbkdf2_hmac(
        "sha256", password.encode(), salt, 100000
    )

    return salt.hex() + ":" + hashed.hex()


def verify_password(password, stored):
    salt_hex, hash_hex = stored.split(":")
    salt = bytes.fromhex(salt_hex)

    hashed = hashlib.pbkdf2_hmac(
        "sha256", password.encode(), salt, 100000
    )

    return hashed.hex() == hash_hex


# REGISTRATION
def register_user(username, password):
    conn = sqlite3.connect(DB)
    cursor = conn.cursor()

    try:
        cursor.execute(
            "INSERT INTO users(username,password_hash) VALUES (?,?)",
            (username, hash_password(password))
        )

        user_id = cursor.lastrowid
        account_number = f"SB{100000 + user_id}"

        cursor.execute(
            """INSERT INTO accounts(user_id,account_number,balance)
               VALUES (?,?,?)""",
            (user_id, account_number, 10000.00)
        )

        conn.commit()
        return f"Registration successful! Account: {account_number}"

    except sqlite3.IntegrityError:
        conn.rollback()
        return "Username already exists."

    finally:
        conn.close()


# LOGIN
def login_user(username, password):
    conn = sqlite3.connect(DB)
    cursor = conn.cursor()

    cursor.execute(
        "SELECT user_id,password_hash FROM users WHERE username=?",
        (username,)
    )

    user = cursor.fetchone()
    conn.close()

    if user and verify_password(password, user[1]):
        return user[0]

    return None


# ACCOUNT DETAILS
def get_account(user_id):
    conn = sqlite3.connect(DB)

    result = conn.execute(
        "SELECT account_number,balance FROM accounts WHERE user_id=?",
        (user_id,)
    ).fetchone()

    conn.close()
    return result


# ENCRYPTION
def encrypt_transaction(data):
    aes_key = get_random_bytes(32)

    cipher = AES.new(aes_key, AES.MODE_GCM)
    ciphertext, tag = cipher.encrypt_and_digest(
        json.dumps(data).encode()
    )

    rsa_cipher = PKCS1_OAEP.new(public_key)
    encrypted_key = rsa_cipher.encrypt(aes_key)

    return (
        base64.b64encode(ciphertext).decode(),
        base64.b64encode(encrypted_key).decode(),
        base64.b64encode(cipher.nonce).decode(),
        base64.b64encode(tag).decode()
    )


# MONEY TRANSFER
def transfer_money(user_id, receiver, amount):

    if amount <= 0:
        return "Enter a valid amount."

    conn = sqlite3.connect(DB)

    try:
        cursor = conn.cursor()
        cursor.execute("BEGIN IMMEDIATE")

        sender = cursor.execute(
            "SELECT account_number,balance FROM accounts WHERE user_id=?",
            (user_id,)
        ).fetchone()

        if not sender:
            return "Sender account not found."

        sender_number, balance = sender

        if sender_number == receiver:
            return "Cannot transfer to your own account."

        receiver_exists = cursor.execute(
            "SELECT account_number FROM accounts WHERE account_number=?",
            (receiver,)
        ).fetchone()

        if not receiver_exists:
            return "Receiver account not found."

        if balance < amount:
            return "Insufficient balance."

        transaction = {
            "sender": sender_number,
            "receiver": receiver,
            "amount": amount,
            "purpose": "SecureBank transfer"
        }

        encrypted = encrypt_transaction(transaction)

        cursor.execute(
            "UPDATE accounts SET balance=balance-? WHERE user_id=?",
            (amount, user_id)
        )

        cursor.execute(
            "UPDATE accounts SET balance=balance+? WHERE account_number=?",
            (amount, receiver)
        )

        cursor.execute("""
            INSERT INTO transactions
            (sender_account,receiver_account,amount,
             encrypted_data,encrypted_key,nonce,auth_tag)
            VALUES (?,?,?,?,?,?,?)
        """, (
            sender_number, receiver, amount,
            encrypted[0], encrypted[1], encrypted[2], encrypted[3]
        ))

        conn.commit()
        return "Transfer successful!"

    except Exception as e:
        conn.rollback()
        return f"Transfer failed: {e}"

    finally:
        conn.close()


# TRANSACTION HISTORY
def get_history(user_id):
    conn = sqlite3.connect(DB)

    account = conn.execute(
        "SELECT account_number FROM accounts WHERE user_id=?",
        (user_id,)
    ).fetchone()

    if not account:
        conn.close()
        return pd.DataFrame()

    history = pd.read_sql_query("""
        SELECT transaction_id AS 'Transaction ID',
               sender_account AS 'Sender',
               receiver_account AS 'Receiver',
               amount AS 'Amount (₹)',
               transaction_date AS 'Date'
        FROM transactions
        WHERE sender_account=? OR receiver_account=?
        ORDER BY transaction_id DESC
    """, conn, params=(account[0], account[0]))

    conn.close()
    return history


# STREAMLIT INTERFACE
st.set_page_config(
    page_title="SecureBank",
    page_icon="🏦",
    layout="wide"
)

st.title("🏦 SecureBank")
st.caption("Secure Digital Banking — Simulation Project")

if "user_id" not in st.session_state:
    st.session_state.user_id = None


# LOGIN AND REGISTRATION
if st.session_state.user_id is None:

    choice = st.radio(
        "Choose an option",
        ["Login", "Register"],
        horizontal=True
    )

    username = st.text_input("Username")
    password = st.text_input("Password", type="password")

    if choice == "Register":

        if st.button("Create Account"):
            if len(username.strip()) < 3 or len(password) < 8:
                st.error("Username must have 3 characters and password 8 characters.")
            else:
                st.info(register_user(username.strip(), password))

    else:

        if st.button("Login"):
            user_id = login_user(username.strip(), password)

            if user_id:
                st.session_state.user_id = user_id
                st.rerun()
            else:
                st.error("Invalid username or password.")


# BANKING DASHBOARD
else:

    user_id = st.session_state.user_id
    account = get_account(user_id)

    st.success("Welcome to SecureBank!")

    st.subheader("Your Banking Dashboard")

    col1, col2 = st.columns(2)

    with col1:
        st.metric("Account Number", account[0])

    with col2:
        st.metric("Available Balance", f"₹ {account[1]:,.2f}")

    st.divider()

    tab1, tab2 = st.tabs([
        "💸 Money Transfer",
        "📜 Transaction History"
    ])

    with tab1:

        st.subheader("Transfer Money")

        receiver = st.text_input("Receiver Account Number")
        amount = st.number_input(
            "Transfer Amount (₹)",
            min_value=0.0,
            step=100.0
        )

        if st.button("Transfer Money"):
            if not receiver.strip():
                st.warning("Enter receiver account number.")
            else:
                result = transfer_money(
                    user_id, receiver.strip(), amount
                )

                if result == "Transfer successful!":
                    st.success(result)
                    st.rerun()
                else:
                    st.error(result)

    with tab2:

        st.subheader("Your Transaction History")
        st.dataframe(
            get_history(user_id),
            use_container_width=True
        )

    st.divider()

    if st.button("Logout"):
        st.session_state.user_id = None
        st.rerun()
