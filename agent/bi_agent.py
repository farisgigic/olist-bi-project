"""
BI Agent for Olist E-Commerce Data Warehouse.
Uses Groq API (Llama 3.3 70B) + MCP Server to translate natural language to SQL and return insights.
"""

import json
import os
import sys
import logging
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv(dotenv_path=Path(__file__).resolve().parent.parent / ".env")

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

# Add parent to path for mcp_server imports
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from mcp_server.mcp_server import get_schema, execute_query, get_table_stats

SYSTEM_PROMPT_PATH = Path(__file__).resolve().parent / "system_prompt.txt"


def load_system_prompt():
    with open(SYSTEM_PROMPT_PATH, "r") as f:
        return f.read()


def create_client():
    return OpenAI(
        api_key=os.getenv("GROQ_API_KEY"),
        base_url="https://api.groq.com/openai/v1",
    )


TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "execute_sql",
            "description": "Execute a read-only SQL query against the Olist data warehouse. Returns results as JSON.",
            "parameters": {
                "type": "object",
                "properties": {
                    "sql": {
                        "type": "string",
                        "description": "The SQL SELECT query to execute"
                    }
                },
                "required": ["sql"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_warehouse_schema",
            "description": "Get the full schema of the data warehouse including all tables, columns, and types.",
            "parameters": {
                "type": "object",
                "properties": {}
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_warehouse_stats",
            "description": "Get row counts for all tables in the data warehouse.",
            "parameters": {
                "type": "object",
                "properties": {}
            }
        }
    },
]


def handle_tool_call(tool_name, arguments):
    if tool_name == "execute_sql":
        sql = arguments.get("sql", "")
        logging.info(f"Executing SQL:\n{sql}")
        return execute_query(sql)
    elif tool_name == "get_warehouse_schema":
        return get_schema()
    elif tool_name == "get_warehouse_stats":
        return get_table_stats()
    else:
        return json.dumps({"error": f"Unknown tool: {tool_name}"})


def chat(user_question: str, conversation_history: list = None):
    client = create_client()
    system_prompt = load_system_prompt()

    if conversation_history is None:
        conversation_history = []

    messages = [{"role": "system", "content": system_prompt}]
    messages.extend(conversation_history)
    messages.append({"role": "user", "content": user_question})

    while True:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=messages,
            tools=TOOLS,
            tool_choice="auto",
            parallel_tool_calls=False,
        )

        msg = response.choices[0].message

        if msg.tool_calls:
            messages.append(msg)
            for tc in msg.tool_calls:
                fn_name = tc.function.name
                fn_args = json.loads(tc.function.arguments)
                result = handle_tool_call(fn_name, fn_args)
                messages.append({
                    "role": "tool",
                    "tool_call_id": tc.id,
                    "content": result,
                })
        else:
            answer = msg.content
            conversation_history.append({"role": "user", "content": user_question})
            conversation_history.append({"role": "assistant", "content": answer})
            return answer, conversation_history


def main():
    print("=" * 60)
    print("  Olist E-Commerce BI Agent")
    print("  Ask business questions in natural language.")
    print("  Type 'quit' to exit.")
    print("=" * 60)

    history = []

    while True:
        print()
        question = input("You: ").strip()
        if not question:
            continue
        if question.lower() in ("quit", "exit", "q"):
            print("Goodbye!")
            break

        try:
            answer, history = chat(question, history)
            print(f"\nAgent: {answer}")
        except Exception as e:
            logging.error(f"Error: {e}")
            print(f"\nError: {e}")


if __name__ == "__main__":
    main()
