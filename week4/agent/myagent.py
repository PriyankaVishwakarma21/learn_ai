import os
import json

from dotenv import load_dotenv
from groq import Groq
from tavily import TavilyClient

load_dotenv()

groq = Groq(api_key=os.getenv("GROQ_API_KEY"))
tavily = TavilyClient(api_key=os.getenv("TAVILY_API_KEY")) # tavily is responsible to search on web without opening web browser

MODEL="openai/gpt-oss-120b"

# Tool 1 - Web Search
def web_search(query:str)->str:
    """Search the web for current information """
    try:
        response = tavily.search(query,max_results=3,search_depth="basic")
        results = []
        for result in response["results"]:
            results.append(f"Title: {result['title']}\n"
                           f"URL: {result['url']}\n"
                           f"Content: {result['content']}\n")
        return "\n\n".join(results)
    except Exception as e:
        return f"Error searching web: {str(e)}"

# tool 2 - calculate
def calculator(expression:str)->str:
    """Evaluate mathematical expressions"""
    try:
        result= eval(expression)
        return f"Result: {result}"
    except Exception as e:
        return f"Error calculating: {str(e)}"


# TOOL REGISTER
AVAILABLE_TOOLS = {
    "web_search": web_search,
    "calculate": calculator,
}


# Build Schema for tools for groq

TOOL_SCHEMA = [
    {
        "type": "function",
        "function":{
         "name": "web_search",
         "description": "Search the web for current information",
         "parameters": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "The query to search for",
                }
            },
            "required": ["query"],
         },
        }
    },
    {
        "type": "function",
        "function":{

        "name": "calculate",
        "description": "Evaluate mathematical expressions",
        "parameters": {
            "type": "object",
            "properties": {
                "expression": {
                    "type": "string",
                    "description": "The expression to evaluate",
                }
            },
            "required": ["expression"],
        },
        }
    },
]


# Agetn instruction
system_prompt="""
Yor are research assistant.
Rules:
1. Use web_search for current and changing information
2. Use calculator for calculations
3. You may use the tools multiple times if needed
4. When you have enough information, answer the user.
5. Include useful source URLs from web search results.
"""

# Agent 
def run_agent(query:str, max_iterations: int = 5)->str:
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": query},
    ]

    for iteration in range(max_iterations):
        print(f"\n--- Iteration {iteration + 1} ---")
        response=groq.chat.completions.create(
            model=MODEL,
            messages=messages,
            tools=TOOL_SCHEMA,
            tool_choice="auto",
        )

        message = response.choices[0].message
        # Keep the LLM response in conversation history
        messages.append(message)

        # if not tools call
        if not message.tool_calls:
            print("\nFINAL ANSWER:")
            print(message.content)

            return message.content
        
        # tool call
        print(f"""LLM Request """
        f"""{len(message.tool_calls)} tool calls""")

        for tool_call in message.tool_calls:
            tool_name = tool_call.function.name
            tool_args = json.loads(
                tool_call.function.arguments
            )
            print(f"Tool: {tool_name}")
            print(f"Arguments: {tool_args}")

        # find the actual python function
        if tool_name not in AVAILABLE_TOOLS:
            print(f"Error: Unknown tool {tool_name}")
        else:
            result=AVAILABLE_TOOLS[tool_name](**tool_args)
            print("Tool result received.") 
            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "name": tool_name,
                "content": result,
            })
            print(f"Tool Result: {result}")

    print("\nMaximum iterations reached.")
    return (
        "I couldn't complete the task "
        "within the iteration limit."
    )


# Run the Agent
if __name__ == "__main__":

    print("=" * 60)
    print("AI RESEARCH AGENT")
    print("=" * 60)

    question = input("\nAsk me anything: ")

    run_agent(question)