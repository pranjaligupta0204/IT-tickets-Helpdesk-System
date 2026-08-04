# 🤖 AI-Powered IT Helpdesk Ticket Generation System

<p align="center">

![Python](https://img.shields.io/badge/Python-3.11-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-green)
![LangGraph](https://img.shields.io/badge/LangGraph-Agentic_AI-purple)
![Gemini](https://img.shields.io/badge/Gemini-2.5_Flash-orange)
![MongoDB](https://img.shields.io/badge/MongoDB-Atlas-success)
![Redis](https://img.shields.io/badge/Redis-Chat_Memory-red)
![JWT](https://img.shields.io/badge/JWT-Authentication-black)

</p>

An enterprise-grade AI-powered IT Helpdesk Assistant that automates ticket generation using **Agentic AI**, **LangGraph**, and **Google Gemini**. Instead of relying on rigid forms, the assistant engages users in natural conversations, gathers missing information, classifies incidents, predicts priorities, and generates structured IT support tickets.

---

# 📌 Table of Contents

- Overview
- Features
- Workflow
- Architecture
- Project Structure
- File Explanation
- Tech Stack
- Installation
- Running the Project
- API Endpoints
- Future Improvements

---

# 🚀 Overview

Traditional IT ticketing systems require users to manually fill lengthy forms before submitting support requests.

This project replaces that process with an AI assistant capable of:

- Understanding natural language
- Maintaining conversation history
- Asking only the required follow-up questions
- Detecting IT-related issues
- Predicting ticket category and priority
- Generating structured tickets
- Waiting for user approval before ticket creation

---

# ✨ Features

- Multi-Agent Workflow using LangGraph
- Conversational Ticket Generation
- JWT Authentication
- Redis-based Chat Memory
- MongoDB Ticket Storage
- Gemini Structured Output
- Dynamic Clarification Questions
- Automatic Category Prediction
- Automatic Priority Prediction
- Email Notification Support
- Pydantic Schema Validation
- REST APIs with FastAPI

---

# 🔄 Workflow

<p align="center">
<img src="assets/workflow.png" width="650">
</p>

### Step 1 — Context Collection

The workflow begins by collecting:

- User Profile
- Previous Tickets
- Chat History

This additional context helps the LLM generate more accurate tickets.

---

### Step 2 — Ticket Analysis

Gemini analyzes the complete conversation and predicts:

- Is the request IT-related?
- Does it need clarification?
- Category
- Subcategory
- Priority
- Summary
- Description

---

### Step 3 — Decision Routing

Depending on the LLM output, LangGraph routes the workflow into one of three paths.

### Clarify

If information is missing,

➡ Ask intelligent follow-up questions.

---

### Reject

If the request is unrelated to IT,

➡ Reject ticket generation.

---

### Finalize

If sufficient information exists,

➡ Generate ticket draft.

---

### User Approval

Before storing the ticket,

the assistant asks:

> Should I generate this ticket? (Yes / No)

Only after confirmation is the ticket saved inside MongoDB.

---

# 🏗 Architecture

```
                 Streamlit UI
                      │
                      ▼
                 FastAPI Backend
                      │
          JWT Authentication
                      │
                      ▼
                LangGraph Engine
                      │
        ┌─────────────┼─────────────┐
        ▼             ▼             ▼
    Context       LLM Analysis    Routing
                      │
                      ▼
              Gemini Structured Output
                      │
        ┌─────────────┼──────────────┐
        ▼             ▼              ▼
    Clarify       Finalize        Reject
                      │
                      ▼
               User Confirmation
                      │
          ┌───────────┴────────────┐
          ▼                        ▼
      MongoDB                  Email Service
```

---

# 📂 Project Structure

```
project/
│
├── app.py                 # Streamlit frontend
├── main.py                # FastAPI backend
├── graph.py               # LangGraph workflow
├── llm.py                 # Gemini prompting
├── auth.py                # JWT Authentication
├── mongo.py               # MongoDB operations
├── redis_chat.py          # Chat memory
├── schemas.py             # Pydantic models
├── emailer.py             # Email notifications
├── categories.py          # Category validation
├── categories.json        # Allowed categories
├── assets/
│      workflow.png
├── README.md
└── requirements.txt
```

---

# 📁 File Explanation

## app.py

Implements the Streamlit frontend.

Responsibilities:

- Login & Signup
- Chat Interface
- API Communication
- Ticket Display

---

## main.py

Main FastAPI application.

Responsibilities:

- Authentication APIs
- Chat Endpoint
- LangGraph Invocation
- Ticket Approval
- Ticket Creation

---

## auth.py

Handles authentication.

Includes:

- Password Hashing
- Password Verification
- JWT Creation
- Token Validation

---

## graph.py

Core orchestration layer.

Defines the complete LangGraph workflow.

Nodes:

- Context
- Analyze
- Clarify
- Reject
- Finalize

Routes requests dynamically depending on LLM decisions.

---

## llm.py

Contains the prompting logic.

Responsible for:

- Structured JSON Output
- Intent Detection
- Category Prediction
- Priority Prediction
- Clarification Question Generation
- Ticket Summary Generation

---

## mongo.py

Handles MongoDB operations.

Includes:

- User Management
- Ticket Storage
- Ticket ID Generation
- Recent Ticket Retrieval

---

## redis_chat.py

Stores temporary conversational memory.

Features:

- Thread Management
- Chat History
- Pending Draft Storage
- Conversation Expiry

---

## emailer.py

Responsible for sending ticket confirmation emails using SMTP.

---

## schemas.py

Defines all Pydantic validation models used across APIs.

---

## categories.py

Loads category definitions and validates LLM outputs against approved IT categories.

---

## categories.json

Central knowledge base containing valid ticket categories and subcategories.

---

# 🛠 Tech Stack

| Technology | Purpose |
|------------|----------|
| Python | Programming Language |
| FastAPI | REST Backend |
| Streamlit | Frontend |
| LangGraph | Agent Workflow |
| Google Gemini | LLM |
| MongoDB Atlas | Database |
| Redis | Chat Memory |
| JWT | Authentication |
| Pydantic | Validation |
| SMTP | Email Service |

---

# ⚙ Installation

```bash
git clone https://github.com/username/helpdesk-ai.git

cd helpdesk-ai

python -m venv venv

source venv/bin/activate

pip install -r requirements.txt
```

---

# ▶ Running

Start Backend

```bash
uvicorn main:app --reload
```

Start Streamlit

```bash
streamlit run app.py
```

---

# 🌐 API Endpoints

| Method | Endpoint | Description |
|---------|----------|-------------|
| POST | /auth/signup | Register User |
| POST | /auth/login | Login |
| POST | /chat | Generate Ticket |
| GET | /health | Health Check |
| GET | /docs | Swagger UI |

---

# 💡 Future Improvements

- Slack Integration
- Microsoft Teams Integration
- Voice-based Ticket Creation
- Knowledge Base Retrieval (RAG)
- Automatic Ticket Resolution
- Analytics Dashboard
- Admin Portal
- Multi-language Support

---

# 👩‍💻 Author

**Pranjali Gupta**

AI/ML Engineer • Backend Developer • Generative AI Enthusiast
