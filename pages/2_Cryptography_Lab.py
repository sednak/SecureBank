
import streamlit as st
from Crypto.Cipher import DES
from Crypto.Util.Padding import pad, unpad
from Crypto.Random import get_random_bytes
import base64

st.set_page_config(
    page_title="Cryptography Lab",
    page_icon="🔐",
    layout="wide"
)

st.title("🔐 SecureBank - Cryptography Lab")
st.subheader("DES Encryption and Decryption")

st.warning(
    "DES is an outdated encryption algorithm. "
    "This page is for academic demonstration only."
)

message = st.text_area(
    "Enter the message to encrypt",
    placeholder="Enter a sample banking transaction..."
)

if st.button("Encrypt using DES"):

    if message.strip():

        # Generate an 8-byte DES key
        key = get_random_bytes(8)

        # Generate an 8-byte initialization vector
        iv = get_random_bytes(8)

        # Create DES cipher in CBC mode
        cipher = DES.new(key, DES.MODE_CBC, iv)

        # Encrypt message with padding
        encrypted = cipher.encrypt(
            pad(message.encode(), DES.block_size)
        )

        # Convert encrypted data to Base64
        encrypted_text = base64.b64encode(encrypted).decode()

        st.success("DES Encryption Successful!")

        st.write("**Original Message:**")
        st.code(message)

        st.write("**DES Encrypted Message:**")
        st.code(encrypted_text)

        # Decrypt the message
        decrypt_cipher = DES.new(key, DES.MODE_CBC, iv)

        decrypted = unpad(
            decrypt_cipher.decrypt(encrypted),
            DES.block_size
        ).decode()

        st.write("**Decrypted Message:**")
        st.code(decrypted)

        if decrypted == message:
            st.success("Decryption Verified Successfully!")

        st.write("**DES Key (demo only):**")
        st.code(base64.b64encode(key).decode())

    else:
        st.error("Please enter a message first.")
