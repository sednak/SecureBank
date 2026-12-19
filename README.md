
# 🔐 SecureBank – Secure Banking Application

A simulated banking application developed using Python and Streamlit, integrating cryptographic algorithms to demonstrate secure transaction processing and data protection.

## 🌐 Project Overview

SecureBank is a simulated banking system that allows users to register, log in, check account balances, transfer money, and view transaction history.

It demonstrates how cryptographic techniques can help protect sensitive banking information against unauthorized access and data tampering.

## ✨ Features

- User Registration and Login
- Password Hashing using PBKDF2
- Account Balance Management
- Simulated Money Transfers
- Transaction History
- AES-GCM Encryption
- RSA-OAEP Key Protection
- DES Encryption and Decryption Demonstration
- Cryptography Lab for testing encryption algorithms

## 🖥️ Application Preview

### 1. Login and Registration
<!-- Add login page screenshot here -->

### 2. Banking Dashboard
<!-- Add dashboard screenshot here -->

### 3. Money Transfer
<!-- Add money transfer screenshot here -->

### 4. Transaction History
<!-- Add transaction history screenshot here -->

### 5. Cryptography Lab
<!-- Add DES, AES and RSA screenshots here -->

## 🔐 Cryptography Implementation

| Algorithm | Purpose |
|---|---|
| AES-GCM | Encrypts and authenticates transaction data |
| RSA-OAEP | Protects AES encryption keys |
| DES | Educational encryption and decryption demonstration |
| PBKDF2 | Password hashing |

**Hybrid Encryption Workflow:**

1. Generate a random AES encryption key.
2. Encrypt transaction data using AES-GCM.
3. Protect the AES key using RSA-OAEP.
4. Store the encrypted transaction and associated encryption information.
5. Recover the AES key using the RSA private key.
6. Decrypt and authenticate the transaction using AES-GCM.

DES is included for academic comparison only and is not used for banking transactions.

## 🛠️ Technologies Used

- Python
- Streamlit
- SQLite
- Pandas
- PyCryptodome
- AES
- DES
- RSA

## ⚙️ Installation and Setup

Clone the repository:

```bash
git clone https://github.com/sednak/SecureBank.git
```

Navigate to the project folder:

```bash
cd SecureBank
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the application:

```bash
streamlit run app.py
```

## 📁 Project Structure

```text
SecureBank/
│
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
│
└── pages/
    └── 2_Cryptography_Lab.py
```

## 🚀 Project Links

## 🚀 Live Application

**Try SecureBank:** [Launch SecureBank Simulation](https://securebank-sednak.streamlit.app/)

Explore the working simulated banking application, including:

- User registration and login
- Account balance management
- Secure money transfers
- Transaction history
- AES, DES and RSA cryptography demonstrations

*Note: This application is developed for educational purposes only. It does not support real financial transactions.*

## ⚠️ Disclaimer

This project is developed for educational purposes. It is a simulated banking application and is not intended for real financial transactions or production banking environments.

## 👩‍💻 Developer

**Sedna K**

GitHub: https://github.com/sednak

