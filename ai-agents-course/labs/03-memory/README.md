# Hands-On Lab 3 — Add Memory

**Goal:** Upgrade the agent so it remembers past interactions.

You will extend your CLI agent to:

- Store conversation history
- Retrieve relevant past context
- Use memory in future responses

**Deliverable:** A CLI-based agent that remembers users.

## Lab Outcome

By the end of this lab, you will build an agent that:

- Stores previous user and assistant messages
- Retrieves recent conversation context
- Injects past context into new prompts
- Gives more coherent follow-up responses
- Behaves like a stateful agent instead of a stateless one

## What Will You Learn

You will learn how to:

- Store chat history in Python
- Structure conversation memory
- Retrieve relevant prior context
- Pass memory back into the model
- Make the agent aware of what happened earlier
- Build the foundation for long-term memory systems

## Recommended Stack

- Python 3.10+
- OpenAI Python SDK or compatible API
- python-dotenv
- requests if continuing from previous labs

## Step 1 — Reuse the Existing Project

Use the same project from Lab 1 or Lab 2.

```shell
cd first-ai-agent
```

Or:

```shell
cd tool-using-agent
```

Activate the virtual environment:

```shell
source venv/bin/activate
```

On Windows:

```powershell
venv\Scripts\activate
```

## Step 2 — Confirm Dependencies

If needed:

```shell
pip install openai python-dotenv requests
```

## Step 3 — Define the Goal of This Upgrade

Previously, the agent responded only to the current message.
Now we want it to remember:

- What the user asked before
- What the agent already answered
- What context matters for follow-up questions

Example:

User:

> Explain what RAG is.

Then later:

> Can you make that simpler?

Without memory, the agent does not know what “that” refers to.
With memory, it does.

## Step 4 — Start with a Basic In-Memory History Store

In `app.py`, create a list to store conversation history.

```python
conversation_history = []
```

This will hold past messages in order.

Each message can be stored like this:

```python
{
    "role": "user",
    "content": "What is an AI agent?"
}
```

Or:

```python
{
    "role": "assistant",
    "content": "An AI agent is a system that can reason and act."
}
```

## Step 5 — Create a Function to Save Messages

Add a helper function:

```python
def add_to_history(role: str, content: str):
    conversation_history.append({
        "role": role,
        "content": content
    })
```

This keeps message storage clean and reusable.

## Step 6 — Create a Function to Retrieve Recent Memory

Start simple by returning the last few messages.

```python
def get_recent_memory(limit: int = 6):
    return conversation_history[-limit:]
```

This gives the model recent context without sending the entire history every time.

Explain:

- Short-term memory = recent conversation
- Limited because of token constraints

## Step 7 — Update the System Prompt

Add memory behavior to the prompt.

```python
SYSTEM_PROMPT = """
You are a helpful AI assistant with memory.
 
Use previous conversation context when it is relevant.
If the user asks a follow-up question, use past messages to respond accurately.
 
Return clear and concise answers.
"""
```

## Step 8 — Build the Message Payload with Memory

Previously, the app likely sent only:

- System prompt
- Current user message

Now update it to include conversation history.

```python
def build_messages(user_input: str):
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    messages.extend(get_recent_memory())
    messages.append({"role": "user", "content": user_input})
    return messages
```

This is the core memory mechanism:

- Store past messages
- Inject them back into the next prompt

## Step 9 — Update the LLM Call

Modify your agent function to use `build_messages()`.

```python
def run_agent(user_input: str) -> str:
    messages = build_messages(user_input)
 
    response = client.chat.completions.create(
        model="gpt-4.1-mini",
        temperature=0.2,
        messages=messages
    )
 
    answer = response.choices[0].message.content.strip()
    return answer
```

## Step 10 — Save User and Assistant Messages

Now update the CLI loop so each interaction is stored.

```python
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
 
        add_to_history("user", user_input)
 
        answer = run_agent(user_input)
        print(f"\nAgent: {answer}")
 
        add_to_history("assistant", answer)
```

At this point, the agent remembers recent conversation history.

## Step 11 — Test Short-Term Memory

Test with multi-turn prompts:

**Example 1:**

```text
You: What is RAG?
You: Explain that in simpler words.
```

**Example 2:**

```text
You: My favorite industry is healthcare.
You: Give me 3 AI use cases for that industry.
```

**Example 3:**

```text
You: I want to build a customer support agent.
You: What tools should I add to it?
```

Observe:

- The agent refers to earlier context
- Follow-up questions work better
- The interaction feels more natural

## Step 12 — Add Retrieval for Past Context

Now go beyond just recent messages.

We’ll create a very simple retrieval function that finds past messages related to the current input using keyword overlap.

This is a lightweight intro to retrieval before vector databases.

Add:

```python
def retrieve_relevant_memory(user_input: str, max_items: int = 3):
    user_words = set(user_input.lower().split())
    scored_memories = []
 
    for message in conversation_history:
        content_words = set(message["content"].lower().split())
        overlap = len(user_words.intersection(content_words))
 
        if overlap > 0:
            scored_memories.append((overlap, message))
 
    scored_memories.sort(key=lambda x: x[0], reverse=True)
 
    return [item[1] for item in scored_memories[:max_items]]
```

This retrieves past messages that share words with the current question.

## Step 13 — Combine Recent Memory + Relevant Memory

Now create a smarter memory builder.

```python
def build_messages(user_input: str):
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
 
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
```

This gives the agent:

- Recent conversation continuity
- Retrieved past context that may be useful

This is a simple but powerful upgrade.

## Step 14 — Explain the Retrieval Logic

The agent now uses two kinds of memory:

1. **Recent memory**
   - What happened most recently
   - Helps with immediate follow-up questions
2. **Retrieved memory**
   - Older messages that are relevant to the current query
   - Helps the agent “remember” useful past information

This is the bridge between:

- Short-term conversation memory
- Retrieval-based memory systems

## Step 15 — Add a Debug View for Teaching

Print the retrieved context.

```python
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
```

This is optional, but very helpful in a live workshop.

## Step 16 — Full Example Code

```python
import os
from dotenv import load_dotenv
from openai import OpenAI
 
load_dotenv()
 
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
 
conversation_history = []
 
SYSTEM_PROMPT = """
You are a helpful AI assistant with memory.
 
Use previous conversation context when it is relevant.
If the user asks a follow-up question, use past messages to respond accurately.
 
Return clear and concise answers.
"""
 
def add_to_history(role: str, content: str):
    conversation_history.append({
        "role": role,
        "content": content
    })
 
def get_recent_memory(limit: int = 6):
    return conversation_history[-limit:]
 
def retrieve_relevant_memory(user_input: str, max_items: int = 3):
    user_words = set(user_input.lower().split())
    scored_memories = []
 
    for message in conversation_history:
        content_words = set(message["content"].lower().split())
        overlap = len(user_words.intersection(content_words))
 
        if overlap > 0:
            scored_memories.append((overlap, message))
 
    scored_memories.sort(key=lambda x: x[0], reverse=True)
    return [item[1] for item in scored_memories[:max_items]]
 
def build_messages(user_input: str):
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
 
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
 
def run_agent(user_input: str) -> str:
    messages = build_messages(user_input)
 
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
 
        add_to_history("user", user_input)
 
        answer = run_agent(user_input)
        print(f"\nAgent: {answer}")
 
        add_to_history("assistant", answer)
 
if __name__ == "__main__":
    main()
```

## Step 17 — Sample Test Scenarios

### Test 1 — Follow-up understanding

```text
You: What is prompt engineering?
You: Can you explain that with an example?
```

### Test 2 — Preference memory

```text
You: I work in healthcare.
You: Suggest an AI agent idea for my industry.
```

### Test 3 — Project continuity

```text
You: I want to build a research assistant.
You: What tools should I add to it?
You: Which one should I build first?
```

## Step 18 — Teaching Points to Emphasize

Make sure you understand:

- The model does not remember by itself
- Memory is created by storing and re-sending context
- Short-term memory is recent history
- Retrieval helps find relevant older context
- This is the foundation for more advanced memory systems later

## Step 19 — Stretch Goals

Once you finish, add one or more of these:

### A. Save memory to a file

Store conversation history in `memory.json`.

### B. Add user profile memory

Example:

```python
user_profile = {
    "name": "Vivian",
    "industry": "education",
    "goal": "build AI agents"
}
```

Then inject it into prompts.

### C. Improve retrieval

Use better text cleaning:

- Lowercase
- Remove punctuation
- Ignore stopwords

### D. Add a `/memory` command

Show current conversation memory in the terminal

