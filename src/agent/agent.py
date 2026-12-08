import asyncio
import sys

from llama_index.core.agent.workflow import FunctionAgent, ReActAgent, ToolCall
from llama_index.llms.ollama import Ollama

from src.agent.tools import make_tools
from src.config import llm

prompt = "You answer questions about a company report. Use search_pdf to find facts, extract_table to read the tables on a page, and calculate for any arithmetic. Never calculate in your head. End with the answer and the page numbers."

def make_agent(kind="function"):
    model = Ollama(model=llm, request_timeout=240.0, temperature=0, context_window=4096)
    return (FunctionAgent if kind == "function" else ReActAgent)(tools=make_tools(), llm=model, system_prompt=prompt)

async def ask_agent(agent, question):
    handler = agent.run(question, max_iterations=8)
    used = [e.tool_name async for e in handler.stream_events() if isinstance(e, ToolCall)]
    out = await handler
    return out.response.content or "", used

def main():
    agent = make_agent(sys.argv[1] if len(sys.argv) > 1 else "function")
    print("agent ready, empty line to quit")
    with asyncio.Runner() as runner:
        while q := input("\nagent> ").strip():
            text, used = runner.run(ask_agent(agent, q))
            print(f"{text}\n\ntools: {', '.join(used) or 'none'}")

if __name__ == "__main__":
    main()
