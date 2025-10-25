from flask import Flask, jsonify, request
from datetime import datetime

app = Flask(__name__)

@app.route("/.well-known/agent.json", methods=['GET'])
def agent_card():
    agent_info = {
        "name": "TimeTellerAgent",
        "description": "A simple agent that tells the current time.",
        "url": "http://localhost:5000",
        "version": "1.0.0",
        "capabilities": {
            "streaming": False,
            "pushNotifications": False
        }
    
    }
    return jsonify(agent_info)

@app.route("/tasks/send", methods=['POST'])
def handle_task():
    try:
        task = request.get_json()

        task_id = task.get("id")

        user_message = task["message"]["parts"][0]["text"]

    except (KeyError, IndexError, TypeError) as e:
        return jsonify({"error": str(e)}), 400    
    
    current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    response_message = f"The current time is: {current_time}"
    response = {
        "task_id": task_id,
        "status": {"state": "completed"},
        "messages": [
            task["message"],
            {
                "role": "agent",
            "parts": [
                {
                    "text": response_message
                }
            ]
        }
        ]
    }
    return jsonify(response)

if __name__ == "__main__":
    app.run(port=5000)

