# Rule-Based Banking Chatbot

A simple, rule-based banking chatbot built with Flask and Vanilla JavaScript. This project relies entirely on predefined rules and keywords for intent detection without using any external AI or LLM APIs.

## Features
- Fast keyword-based intent detection.
- Conversational state management for complex flows (like money transfers).
- Clean, responsive, modern banking UI.
- Simulated backend API interactions for Demo Balances and Transactions.
- Quick Reply buttons for easy navigation.

## Running Instructions

1. Ensure Python 3 is installed.
2. Create and activate a virtual environment:
   ```bash
   python -m venv venv
   # Windows:
   venv\Scripts\activate
   # macOS/Linux:
   source venv/bin/activate
   ```
3. Install requirements:
   ```bash
   pip install -r requirements.txt
   ```
4. Start the Flask server:
   ```bash
   python app.py
   ```
5. Open your web browser and navigate to `http://localhost:5000`.

## Disclaimer
**Demo Banking Assistant — No real financial transactions are performed.**
This project is strictly for educational purposes and should not be connected to any real payment processing systems.
