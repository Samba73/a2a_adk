import requests
import uuid


base_url = "http://localhost:5000"

def get_agent_info():
    response = requests.get(f"{base_url}/.well-known/agent.json")
    if response.status_code != 200:
        raise Exception("Failed to get agent info")
    return response.json()
    # messages = response.json().get("messages", [])

    # if messages:
    #     final_reply = messages[-1].parts[0].text
    #     return final_reply
    # else:
    #     return "No messages found"
    # print(f'Connected to agent: {agent_info["name"]} - {agent_info["description"]}')


def send_task(message):
    task_id = str(uuid.uuid4())
    task = {
        "id": task_id,
        "message": {
            "role": "user",
            "parts": [
                {
                    "text": message
                }
            ]
        }
    }
    response = requests.post(f"{base_url}/tasks/send", json=task)
    if response.status_code != 200:
        raise Exception("Failed to send task")
    response_data = response.json()
    messages = response_data.get("messages", [])
    if messages:
        final_reply = messages[-1]["parts"][0]["text"]
        return final_reply
    else:
        return "No messages found"

if __name__ == "__main__":
    agent_info = get_agent_info()
    print("Agent Info:", agent_info)

    user_message = "What time is it?"
    response = send_task(user_message)
    print("Response:", response)
