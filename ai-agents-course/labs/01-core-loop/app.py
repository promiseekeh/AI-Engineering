import os
import json
from dotenv import load_dotenv
from openai import OpenAI
 
load_dotenv()
 
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


SYSTEM_PROMPT = """
You are a helpful AI assistant.
 
For every user request:
1. Understand what the user is asking
2. Think briefly about the best response
3. Provide a clear final answer
 
Return output in valid JSON only:
{
  "thought": "brief reasoning",
  "answer": "final answer"
}
Do not include any extra text outside JSON.
"""
def clean_json_output(content: str) -> str:
    content = content.strip()
 
    if content.startswith("```json"):
        content = content.replace("```json", "").replace("```", "").strip()
    elif content.startswith("```"):
        content = content.replace("```", "").strip()
 
    return content

# Create a Function to Call the LLM
def run_agent(user_input: str) -> dict:
    response = client.chat.completions.create(
        model="gpt-4.1-mini",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_input}
        ],
        temperature=0.2
    )
 
    content = response.choices[0].message.content
    content = clean_json_output(content)
 
    try:
        return json.loads(content)
    except json.JSONDecodeError:
        return {
            "thought": "Could not parse structured output.",
            "answer": content
        }

# Add CI Loop
def main():
    print("=" * 50)
    print("First AI Agent CLI")
    print("Type 'exit' to quit.\n")
    print("=" * 50)
 
    while True:
        user_input = input("You: ")
 
        if user_input.lower() in ["exit", "quit"]:
            print("Goodbye!")
            break
 
        result = run_agent(user_input)
 
        print("\nThinking:", result.get("thought", ""))
        print("Answer:", result.get("answer", ""))
        print("-" * 50)
 
 
if __name__ == "__main__":
    main()