import os
import json
import requests
from dotenv import load_dotenv
from openai import OpenAI
 
load_dotenv()
 
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# system prompt for the AI agent
SYSTEM_PROMPT = """
You are a helpful AI agent.
 
You have access to tools.
Use tools when needed to answer the user's question accurately.
 
Available tools:
1. calculator - use for math calculations
2. get_weather - use for weather questions
3. get_stock_price - use for stock price queries

 
When you need a tool, return JSON in this format:
{
  "action": "tool_name",
  "action_input": "input for the tool"
}
 
When no tool is needed, return JSON in this format:
{
  "action": "final",
  "answer": "your final answer"
}
 
Return valid JSON only. Do not include markdown.
"""
# Tools
## Calculator
def calculator(expression: str) -> str:
    try:
        result = eval(expression, {"__builtins__": {}}, {})
        return str(result)
    except Exception as e:
        return f"Calculator error: {str(e)}"

## Get Weather
def get_weather(location: str) -> str:
    try:
        url = f"https://wttr.in/{location}?format=3"
        response = requests.get(url, timeout=10)
        return response.text
    except Exception as e:
        return f"Weather API error: {str(e)}"

## Finance Tool
def get_stock_price(ticker: str) -> str:
    api_key = os.getenv("ALPHA_VANTAGE_API_KEY")
    if not api_key:
        return "Stock quote error: ALPHA_VANTAGE_API_KEY is not set."

    try:
        # url = f"https://www.alphavantage.co/query?function=GLOBAL_QUOTE&symbol={ticker}&apikey={api_key}"
        # response = requests.get(url, timeout=10)

        response= requests.get(
            "https://www.alphavantage.co/query",
            params={
                "function": "GLOBAL_QUOTE",
                "symbol": ticker.strip().upper(),
                "apikey": api_key
            },
            timeout=10
        )
        response.raise_for_status()
        data = response.json()

    except requests.RequestException:
        return "Stock quote error: Could not reach the finance API."
    except ValueError:
        return "Stock quote error: The API returned invalid JSON."
    except Exception as e:
        return f"Finance API error: {str(e)}"

    quote = data.get("Global Quote")
    if not quote:
        return f"Stock quote unavailable: {data.get('Note') or data.get('Information') or data.get('Error Message') or 'Check the symbol.'}"

    return (
        f"{quote.get('01. symbol')}: {quote.get('05. price')} "
        f"as of {quote.get('07. latest trading day')}"
    )

# Execute Tool
def execute_tool(action: str, action_input: str) -> str:
    if action == "calculator":
        return calculator(action_input)
    elif action == "get_weather":
        return get_weather(action_input)
    elif action == "get_stock_price":
        return get_stock_price(action_input)
    else:
        return f"Unknown tool: {action}"
    
def clean_json_output(content: str) -> str:
    content = content.strip()
 
    if content.startswith("```json"):
        content = content.replace("```json", "").replace("```", "").strip()
    elif content.startswith("```"):
        content = content.replace("```", "").strip()
 
    return content

def get_agent_action(user_input: str) -> dict:
    response = client.chat.completions.create(
        model="gpt-4.1-mini",
        temperature=0.2,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_input}
        ]
    )
 
    content = response.choices[0].message.content
    content = clean_json_output(content)
 
    try:
        return json.loads(content)
    except json.JSONDecodeError:
        return {
            "action": "final",
            "answer": f"Could not parse model output: {content}"
        }

# Run the agent with user input and handle tool execution if needed
def run_agent(user_input: str) -> str:
    action_response = get_agent_action(user_input)
 
    if action_response["action"] == "final":
        return action_response["answer"]
 
    action = action_response["action"]
    action_input = action_response["action_input"]
 
    tool_result = execute_tool(action, action_input)
 
    follow_up_prompt = f"""
The user asked: {user_input}
 
You chose the tool: {action}
Tool input: {action_input}
Tool result: {tool_result}
 
Now provide the final answer to the user in this JSON format:
{{
  "action": "final",
  "answer": "your final answer"
}}
 
Return valid JSON only.
"""
 
    response = client.chat.completions.create(
        model="gpt-4.1-mini",
        temperature=0.2,
        messages=[
            {"role": "system", "content": "You are a helpful AI agent. Return JSON only."},
            {"role": "user", "content": follow_up_prompt}
        ]
    )
 
    content = response.choices[0].message.content
    content = clean_json_output(content)
 
    try:
        final_response = json.loads(content)
        return final_response["answer"]
    except json.JSONDecodeError:
        return f"Tool result: {tool_result}"
    
def main():
    print("=" * 50)
    print("Tool Using AI Agent")
    print("Ask for math or weather. Type 'exit' to quit.\n")
    print("=" * 50)

    while True:
        user_input = input("\nYou: ")

        if user_input.lower() in ["exit", "quit"]:
            print("Goodbye!")
            break

        answer = run_agent(user_input)
        print(f"\nAgent: {answer}")

if __name__ == "__main__":
    main()