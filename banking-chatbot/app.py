from flask import Flask, render_template, request, jsonify
import uuid
from chatbot import BankingChatbot

app = Flask(__name__)
bot = BankingChatbot()

@app.route('/')
def index():
    # Return the main chat UI
    return render_template('index.html')

@app.route('/api/chat', methods=['POST'])
def api_chat():
    data = request.get_json()
    
    if not data or 'message' not in data:
        return jsonify({"error": "Invalid request, missing message"}), 400
        
    user_message = data.get('message', '').strip()
    session_id = data.get('session_id', str(uuid.uuid4()))
    
    if not user_message:
        return jsonify({
            "intent": "empty",
            "response": "Please type a message.",
            "session_id": session_id
        })
        
    # Process message through the rule-based engine
    result = bot.process_message(session_id, user_message)
    
    return jsonify({
        "intent": result["intent"],
        "response": result["response"],
        "session_id": session_id
    })

if __name__ == '__main__':
    app.run(debug=True, port=5000)
