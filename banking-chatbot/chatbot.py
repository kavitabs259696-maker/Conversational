import re

class BankingChatbot:
    def __init__(self):
        # Conversational state store: session_id -> state data
        self.sessions = {}
        
        # Predefined demo data
        self.demo_balance = 50000.0
        self.demo_transactions = [
            {"amount": 5000, "desc": "Salary Credit", "type": "credit"},
            {"amount": 1200, "desc": "Grocery Store", "type": "debit"},
            {"amount": 500, "desc": "Electricity Bill", "type": "debit"},
            {"amount": 2000, "desc": "Online Shopping", "type": "debit"},
            {"amount": 800, "desc": "Restaurant", "type": "debit"}
        ]

    def get_intent(self, message):
        """Detect the intent based on keywords."""
        msg = message.lower()
        
        rules = {
            "greeting": ["hello", "hi", "hey", "good morning", "good evening", "good afternoon"],
            "balance": ["balance", "account balance", "how much money", "available balance"],
            "transactions": ["transaction", "transactions", "statement", "recent transactions", "what did i spend"],
            "transfer": ["transfer", "send money", "transfer money", "pay"],
            "card_block": ["block card", "freeze card", "stolen card", "lost card"],
            "card": ["card", "debit card", "credit card"],
            "pin": ["pin", "forgot pin", "reset pin", "change pin"],
            "loan": ["loan", "personal loan", "home loan", "apply loan"],
            "interest": ["interest rate", "interest", "rates"],
            "working_hours": ["working hours", "opening hours", "bank timing", "timings"],
            "branch": ["branch", "nearest branch", "location"],
            "support": ["support", "customer service", "contact bank", "help", "contact support"],
            "goodbye": ["bye", "goodbye", "see you", "exit"]
        }
        
        for intent, keywords in rules.items():
            if any(word in msg for word in keywords):
                return intent
                
        return "unknown"

    def process_message(self, session_id, message):
        """
        Process user message and handle conversational state (like multi-step transfers).
        Returns a dictionary with 'intent' and 'response'.
        """
        # Ensure session exists
        if session_id not in self.sessions:
            self.sessions[session_id] = {"state": "normal"}
            
        session = self.sessions[session_id]
        
        # 1. Check if we are in the middle of a transfer flow
        if session["state"] == "transfer_awaiting_account":
            # Assume any input is the account number
            session["recipient_account"] = message
            session["state"] = "transfer_awaiting_amount"
            return {
                "intent": "transfer_flow",
                "response": "How much would you like to transfer?"
            }
            
        elif session["state"] == "transfer_awaiting_amount":
            # Extract number
            try:
                amount = float(re.sub(r'[^\d.]', '', message))
                if amount <= 0:
                    raise ValueError
                session["transfer_amount"] = amount
                session["state"] = "transfer_awaiting_confirmation"
                
                acct = session["recipient_account"][-4:] if len(session["recipient_account"]) >= 4 else session["recipient_account"]
                return {
                    "intent": "transfer_flow",
                    "response": f"You are about to transfer ₹{amount:,.2f} to account ending in {acct}.<br><br>This is a demo transaction. Confirm? (Yes/No)"
                }
            except ValueError:
                return {
                    "intent": "transfer_flow",
                    "response": "Please enter a valid amount (e.g. 5000)."
                }
                
        elif session["state"] == "transfer_awaiting_confirmation":
            msg = message.lower()
            session["state"] = "normal" # Reset state regardless
            if "yes" in msg or "y" == msg:
                # Deduct from demo balance
                self.demo_balance -= session.get("transfer_amount", 0)
                return {
                    "intent": "transfer_flow",
                    "response": "Demo transfer successful. Thank you."
                }
            else:
                return {
                    "intent": "transfer_flow",
                    "response": "Transfer cancelled."
                }

        # 2. If not in a special flow, detect standard intent
        intent = self.get_intent(message)
        
        # 3. Generate response based on intent
        if intent == "transfer":
            session["state"] = "transfer_awaiting_account"
            response_text = "Sure. Please enter the recipient account number."
        
        elif intent == "greeting":
            response_text = "Hello! Welcome to our Banking Assistant. How can I help you today?"
            
        elif intent == "balance":
            response_text = f"Your current demo account balance is ₹{self.demo_balance:,.2f}."
            
        elif intent == "transactions":
            tx_html = "Here are your recent transactions:<br><ul style='list-style:none; padding-left:0; margin-top:10px;'>"
            for tx in self.demo_transactions:
                color = "green" if tx["type"] == "credit" else "red"
                sign = "+" if tx["type"] == "credit" else "-"
                tx_html += f"<li style='margin-bottom:5px; border-bottom:1px solid #eee; padding-bottom:5px;'>{tx['desc']}: <strong style='color:{color}'>{sign}₹{tx['amount']:,.2f}</strong></li>"
            tx_html += "</ul>"
            response_text = tx_html
            
        elif intent == "card_block":
            response_text = "If your card is lost or stolen, it is blocked immediately in this demo. To unblock it, please contact customer support."
            
        elif intent == "card":
            response_text = "We offer various debit and credit cards with exciting rewards. You can apply for a new card in your account dashboard."
            
        elif intent == "pin":
            response_text = "To reset your PIN, please verify your identity at the nearest branch or use our secure online banking portal."
            
        elif intent == "loan":
            response_text = "We offer personal, home, and education loans at competitive interest rates. Please contact customer support for more information."
            
        elif intent == "interest":
            response_text = "Our current interest rates are 4.5% for Savings Accounts and up to 7% for Fixed Deposits."
            
        elif intent == "working_hours":
            response_text = "Our bank branches are open Monday to Friday, 9:00 AM to 5:00 PM."
            
        elif intent == "branch":
            response_text = "You can find your nearest branch using the Branch Locator tool on our main website."
            
        elif intent == "support":
            response_text = "You can reach our customer service 24/7 at 1-800-DEMO-BNK or email support@demobank.com."
            
        elif intent == "goodbye":
            response_text = "Goodbye! Thank you for banking with us. Have a great day!"
            
        else:
            response_text = "Sorry, I don't understand that banking request. You can ask me about your balance, transactions, transfers, cards, PIN, loans, or customer support."

        return {
            "intent": intent,
            "response": response_text
        }
