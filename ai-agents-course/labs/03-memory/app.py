import os
import json
import requests
from dotenv import load_dotenv
from openai import OpenAI
from pathlib import Path
import re

MEMORY_FILE = Path(__file__).with_name("memory.json")

load_dotenv()
 
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# system prompt for the AI agent
SYSTEM_PROMPT = """
You are a helpful AI assistant with memory.

Use previous conversation context when it is relevant.
If the user asks a follow-up question, use past messages to respond accurately.

 
Return clear and concise answers.
"""
user_profile = {
    "experience_level": "beginner",
    "preferred_explanation": "step-by-step",
}

def load_history() -> list:
    if os.path.exists(MEMORY_FILE):
        with open(MEMORY_FILE, "r") as f:
            return json.load(f)
    return []

def save_history():
    with open(MEMORY_FILE, "w") as f:
        json.dump(conversation_history, f)

conversation_history = load_history()

def add_to_history(role: str, content: str):
    conversation_history.append({
        "role": role,
        "content": content
    })

def get_recent_memory(limit: int = 6):
    return conversation_history[-limit:]

def build_messages(user_input: str):
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    messages.append({
    "role": "system",
    "content": f"User profile: {json.dumps(user_profile)}",
})
    recent_memory = get_recent_memory()
    relevant_memory = retrieve_relevant_memory(user_input)
 
    added = set()
 
    for msg in recent_memory + relevant_memory:
        key = (msg["role"], msg["content"])
        if key not in added:
            messages.append(msg)
            added.add(key)
 
    messages.append({"role": "user", "content": user_input})
    return messages


def meaningful_words(text: str) -> set[str]:
    stopwords = {"a", "an", "the", "is", "and", "or", "to", "of"}
    words = re.findall(r"\b\w+\b", text.lower())
    return set(words) - stopwords

def retrieve_relevant_memory(user_input: str, max_items: int = 3):
    user_words = meaningful_words(user_input)
    scored_memories = []
 
    for message in conversation_history:
        content_words = meaningful_words(message["content"])
        overlap = len(user_words.intersection(content_words))
 
        if overlap > 0:
            scored_memories.append((overlap, message))
 
    scored_memories.sort(key=lambda x: x[0], reverse=True)
 
    return [item[1] for item in scored_memories[:max_items]]

# Run the agent with user input and handle tool execution if needed
def run_agent(user_input: str) -> str:
    messages = build_messages(user_input)
 
    print("\n[DEBUG] Memory being sent to model:")
    for msg in messages[1:-1]:
        print(f"{msg['role']}: {msg['content']}")
 
    response = client.chat.completions.create(
        model="gpt-4.1-mini",
        temperature=0.2,
        messages=messages
    )
 
    answer = response.choices[0].message.content.strip()
    return answer



def main():
    print("=" * 60)
    print("Memory-Enabled AI Agent")
    print("Type 'exit' to quit.")
    print("=" * 60)

    while True:
        user_input = input("\nYou: ")

 
        if user_input.lower() in ["exit", "quit"]:
            print("\nAgent: Goodbye!")
            break
        if user_input.lower() == "/memory":
            for message in conversation_history:
                print(f"{message['role']}: {message['content']}")
            continue
 
        answer = run_agent(user_input)
        print(f"\nAgent: {answer}")
        add_to_history("user", user_input)

        add_to_history("assistant", answer)
        save_history()

if __name__ == "__main__":
    main()