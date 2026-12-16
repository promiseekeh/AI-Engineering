# Lab 1: The Core Loop

Keep this lab's code and dependencies in this folder.

**Goal:** Build a simple CLI-based AI assistant in Python.

You will build:

- User input → LLM → output
- A system prompt
- Structured output
- A basic reasoning loop

## Lab Outcome

By the end of this lab, you will have a working Python agent that:

- Runs in the terminal
- Accepts user questions
- Uses a system prompt for behavior
- Returns structured JSON-like output
- Follows a simple think → answer flow

## Recommended Stack

- Python 3.10+
- OpenAI API or any compatible LLM API
- python-dotenv

## Step 1 — Open the Project Folder

From the repository root, enter the existing lab folder.

```powershell
cd ai-agents-course\labs\01-core-loop
```

## Step 2 — Create a Virtual Environment

```shell
python -m venv venv
source venv/bin/activate
```

On Windows:

```powershell
venv\Scripts\activate

.\.venv\Scripts\Activate.ps1
```

## Step 3 — Install Dependencies

```shell
pip install openai python-dotenv
```

or 
create requirements.txt

```pip install -r requirements.txt
```

## Step 4 — Create Project Files

Create these files:

```shell
touch app.py .env
```

On Windows PowerShell:

```powershell
New-Item -ItemType File -Path app.py, .env
```

You can also create:

- `README.md`
- `requirements.txt`

Optional:

```shell
pip freeze > requirements.txt
```

## Step 5 — Add Your API Key

Inside `.env`:

```dotenv
OPENAI_API_KEY=your_api_key_here
```

## Step 6 — Start with Basic Python Setup

In `app.py`, load environment variables and initialize the client.

```python
import os
import json
from dotenv import load_dotenv
from openai import OpenAI
 
load_dotenv()
 
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
```

## Step 7 — Define the System Prompt

The system prompt defines the assistant’s behavior.

```python
SYSTEM_PROMPT = """
You are a helpful AI assistant.
Your job is to answer clearly and concisely.
 
Always return your response in this JSON format:
{
  "thought": "short reasoning about the request",
  "answer": "final answer to the user"
}
"""
```

This introduces:

- Role prompting
- Structured output
- Basic reasoning behavior

## Step 8 — Create a Function to Call the LLM

```python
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
 
    try:
        return json.loads(content)
    except json.JSONDecodeError:
        return {
            "thought": "Could not parse structured output.",
            "answer": content
        }
```

This gives students:

- Input
- Model call
- Output parsing

## Step 9 — Add a CLI Loop

Now make the app interactive.

```python
def main():
    print("First AI Agent CLI")
    print("Type 'exit' to quit.\n")
 
    while True:
        user_input = input("You: ")
 
        if user_input.lower() in ["exit", "quit"]:
            print("Goodbye!")
            break
 
        result = run_agent(user_input)
 
        print("\nAgent Thought:", result.get("thought", ""))
        print("Agent Answer:", result.get("answer", ""))
        print("-" * 50)
 
 
if __name__ == "__main__":
    main()
```

This creates the CLI-based assistant.

## Step 10 — Run the Agent

```shell
python app.py
```

Example:

```text
You: What is machine learning?
 
Agent Thought: The user wants a simple explanation of machine learning.
Agent Answer: Machine learning is a branch of AI where systems learn patterns from data to make predictions or decisions.
```

## Step 11 — Add a Basic Reasoning Loop

Now upgrade the agent so it explicitly follows:

1. Understand request
2. Think
3. Answer

Update the system prompt:

```python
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
```

This gives students a simple reasoning loop without extra complexity.

## Step 12 — Improve Reliability of Structured Output

Sometimes models return extra formatting like markdown. Add cleanup logic.

````python
def clean_json_output(content: str) -> str:
    content = content.strip()
 
    if content.startswith("```json"):
        content = content.replace("```json", "").replace("```", "").strip()
    elif content.startswith("```"):
        content = content.replace("```", "").strip()
 
    return content
````

Update `run_agent()`:

```python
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
```

## Step 13 — Add Friendly CLI Formatting

Make the terminal experience cleaner.

```python
def main():
    print("=" * 50)
    print("First AI Agent CLI")
    print("Ask anything. Type 'exit' to quit.")
    print("=" * 50)
 
    while True:
        user_input = input("\nYou: ")
 
        if user_input.lower() in ["exit", "quit"]:
            print("\nAgent: Goodbye!")
            break
 
        result = run_agent(user_input)
 
        print("\nThinking:", result.get("thought", ""))
        print("Answer:", result.get("answer", ""))
```

## Step 14 — Test with Sample Prompts

Test with:

- What is an AI agent?
- Explain RAG in simple terms
- Give me 3 use cases for AI in healthcare
- Summarize the difference between a chatbot and an agent

You should verify:

- The app runs continuously
- JSON is parsed correctly
- Reasoning appears in `thought`
- Final answer appears in `answer`