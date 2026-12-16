# Hands-On Lab 2 — Tool-Using Agent

**Goal:** Build an AI agent that can use tools to take real actions.

You will upgrade their first CLI agent to:

- Use a calculator tool
- Use an external API tool
- Decide when to use each tool
- Respond with the final answer after tool execution

**Deliverable:** A CLI-based agent that can act, not just respond.

## Lab Outcome

By the end of this lab, you will build an agent that:

- Accepts user input in the terminal
- Chooses whether a tool is needed
- Calls either a calculator or API tool
- Returns a useful final answer
- Demonstrates a basic agent action loop

## What Students Will Learn

You will learn how to:

- Define tools as Python functions
- Describe tools to an LLM
- Let the model decide which tool to use
- Execute the selected tool in Python
- Pass tool results back to the model
- Generate a final user-friendly response

## Recommended Stack

- Python 3.10+
- OpenAI Python SDK or compatible API
- python-dotenv
- requests

## Step 1 — Create or Reuse the Project Folder

If you already completed Lab 1, they can reuse the same folder.

```shell
cd first-ai-agent
```

If starting fresh:

```shell
mkdir tool-using-agent
cd tool-using-agent
```

## Step 2 — Activate Virtual Environment

```shell
source venv/bin/activate
```

On Windows:

```powershell
venv\Scripts\activate
```

If needed, create it first:

```shell
python -m venv venv
source venv/bin/activate
```

## Step 3 — Install Dependencies

```shell
pip install openai python-dotenv requests
```

Optional:

```shell
pip freeze > requirements.txt
```

## Step 4 — Create the Project Files

Create:

```shell
touch app.py .env
```

## Step 5 — Add API Key to `.env`

```dotenv
OPENAI_API_KEY=your_api_key_here
```

If you want to use a real weather API later, you can also add:

```dotenv
WEATHER_API_KEY=your_weather_api_key_here
```

For a beginner-friendly lab, a public API with no key is easier.

## Step 6 — Start with the Basic Setup

In `app.py`:

```python
import os
import json
import requests
from dotenv import load_dotenv
from openai import OpenAI
 
load_dotenv()
 
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
```

## Step 7 — Define the Agent System Prompt

This prompt tells the model it can use tools and should decide when needed.

```python
SYSTEM_PROMPT = """
You are a helpful AI agent.
 
You have access to tools.
Use tools when needed to answer the user's question accurately.
 
Available tools:
1. calculator - use for math calculations
2. get_weather - use for weather questions
 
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
```

This introduces:

- Tool-use prompting
- Structured output
- A simple action format

## Step 8 — Build the Calculator Tool

Create a Python function for calculations.

```python
def calculator(expression: str) -> str:
    try:
        result = eval(expression, {"__builtins__": {}}, {})
        return str(result)
    except Exception as e:
        return f"Calculator error: {str(e)}"
```

This keeps the tool simple for teaching purposes.

You can explain:

- Tool input = math expression
- Tool output = result

Example:

- Input: `"25 * 4"`
- Output: `"100"`

## Step 9 — Build the External API Tool

Use a simple weather API with no authentication required.

Example using wttr.in:

```python
def get_weather(location: str) -> str:
    try:
        url = f"https://wttr.in/{location}?format=3"
        response = requests.get(url, timeout=10)
        return response.text
    except Exception as e:
        return f"Weather API error: {str(e)}"
```

This tool returns simple weather information for a city.

Example:

- Input: `"New York"`
- Output: `"New York: 🌦 +61°F"`

## Step 10 — Add a Tool Dispatcher

This function maps tool names to Python functions.

```python
def execute_tool(action: str, action_input: str) -> str:
    if action == "calculator":
        return calculator(action_input)
    elif action == "get_weather":
        return get_weather(action_input)
    else:
        return f"Unknown tool: {action}"
```

This is the bridge between:

- Model decision
- Actual tool execution

## Step 11 — Create a Helper to Clean JSON Output

Sometimes the model adds code fences. Clean them first.

````python
def clean_json_output(content: str) -> str:
    content = content.strip()
 
    if content.startswith("```json"):
        content = content.replace("```json", "").replace("```", "").strip()
    elif content.startswith("```"):
        content = content.replace("```", "").strip()
 
    return content
````

## Step 12 — Ask the Model What to Do First

Now create a function that gets the agent’s next action.

```python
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
```

This gives the agent a choice:

- Use calculator
- Use weather API
- Answer directly

## Step 13 — Add the Action Loop

Now create the logic that:

- Gets the model’s decision
- Executes the tool if needed
- Sends tool result back to the model
- Gets the final answer

```python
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
```

This is the basic reason → act → respond loop.

## Step 14 — Add the CLI Interface

Now wrap everything in a terminal app.

```python
def main():
    print("=" * 60)
    print("Tool-Using AI Agent")
    print("Ask for math or weather. Type 'exit' to quit.")
    print("=" * 60)
 
    while True:
        user_input = input("\nYou: ")
 
        if user_input.lower() in ["exit", "quit"]:
            print("\nAgent: Goodbye!")
            break
 
        answer = run_agent(user_input)
        print(f"\nAgent: {answer}")
```

Add:

```python
if __name__ == "__main__":
    main()
```

## Step 15 — Run the Agent

```shell
python app.py
```

Example prompts:

- What is 25 * 14?
- What is the weather in London?
- Add 455 and 120
- Do I need a jacket in Chicago today?

## Step 16 — Explain the Decision Flow to Students

How the agent works:

### Example 1 — Calculator

User asks:

> What is 18 * 7?

Model returns:

```json
{
  "action": "calculator",
  "action_input": "18 * 7"
}
```

Python executes:

```python
calculator("18 * 7")
```

Tool returns:

```text
126
```

Model then generates final answer:

```json
{
  "action": "final",
  "answer": "18 multiplied by 7 is 126."
}
```