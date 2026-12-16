# 🛡️ Enterprise LLM Security Gateway

## 📌 Project Overview

The Enterprise LLM Security Gateway is a security-focused application designed to protect Large Language Model (LLM) applications from privacy leaks and prompt injection attacks.

It detects Personally Identifiable Information (PII), redacts sensitive information, identifies malicious prompts, and securely processes user inputs using a local LLM.

## 🎯 Objectives

- Protect sensitive user information.
- Detect and prevent prompt injection attacks.
- Automatically identify and redact PII.
- Provide secure LLM response generation.
- Maintain audit logs and security analytics.

## 🚀 Features

- **PII Detection:** Detects email addresses, phone numbers, URLs, and other sensitive information using Microsoft Presidio.
- **PII Redaction:** Replaces sensitive information with appropriate placeholders.
- **Prompt Injection Detection:** Identifies potentially malicious prompts.
- **LLM Integration:** Generates responses using Ollama and Llama 3.2.
- **Security Dashboard:** Displays total scans, PII detections, threats, and security score.
- **Audit Logs:** Maintains records of scanned prompts.
- **Analytics:** Visualizes security statistics using charts.
- **Authentication:** Login, signup, and password reset functionality.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| FastAPI | Backend framework |
| HTML, CSS, JavaScript | Frontend |
| SQLite | Database |
| Microsoft Presidio | PII detection |
| Ollama | Local LLM execution |
| Llama 3.2 | Language model |
| Chart.js | Data visualization |

## 📂 Project Structure

```text
enterprise-llm-security-gateway/
│
├── app/
│   ├── main.py
│   ├── auth.py
│   ├── config.py
│   ├── database.py
│   ├── llm.py
│   ├── models.py
│   ├── pii_detector.py
│   ├── prompt_filter.py
│   ├── rate_limiter.py
│   └── routes.py
│
├── static/
│   ├── css/
│   └── js/
│
├── templates/
│   ├── dashboard.html
│   ├── login.html
│   ├── signup.html
│   ├── forgot_password.html
│   └── reset_password.html
│
├── .gitignore
├── requirements.txt
└── README.md
```

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/gayathriseelam-077/enterprise-llm-security-gateway.git
```

### 2. Navigate to the project folder

```bash
cd enterprise-llm-security-gateway
```

### 3. Create a virtual environment

```bash
python -m venv venv
```

### 4. Activate the virtual environment

Windows PowerShell:

```powershell
venv\Scripts\activate
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

### 6. Install and run Ollama

Install Ollama and download the Llama 3.2 model:

```bash
ollama pull llama3.2
```

Make sure the Ollama service is running.

### 7. Start the application

```bash
uvicorn app.main:app --reload
```

### 8. Open the application

Visit:

```text
http://127.0.0.1:8000
```

## 🔐 Security Capabilities

- Personally Identifiable Information detection.
- Sensitive data redaction.
- Prompt injection detection.
- API key protection through environment variables.
- Request rate limiting.
- Audit logging.

## 📊 Expected Outcome

The application provides a centralized security layer for LLM interactions. It helps identify sensitive information, detect malicious prompts, and improve the security of AI-powered applications.

## 👩‍💻 Author

**Gayathri Seelam**

GitHub: https://github.com/gayathriseelam-077

