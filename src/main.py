#!/usr/bin/env python3
"""PDF Generator Agent using Dedalus SDK.

A terminal-based agent that connects to the PDF Generator MCP server
to create real PDF documents from natural language requests.
"""

import asyncio

from dotenv import load_dotenv

load_dotenv()

from dedalus_labs import AsyncDedalus, DedalusRunner


# MCP server from Dedalus Marketplace
MCP_SERVERS = [
    "tsion/pdf-generator-mcp",
]

SYSTEM_PROMPT = """\
You are a document generation assistant that creates professional PDF documents.

**Available Tools:**
- render_pdf(title, markdown, style): Generate a PDF from markdown content
  - Styles: 'default' (professional), 'modern' (clean), 'minimal' (elegant)
- render_docx(title, markdown): Generate a Word document from markdown

**When creating documents:**
1. Structure content with clear headings (## for sections)
2. Use bullet points for lists
3. Use tables for pricing, timelines, or comparisons
4. Use **bold** for emphasis
5. Keep content concise and professional

**Document types you can create:**
- Proposals (scope, timeline, pricing)
- Invoices (line items, totals)
- Meeting notes (attendees, action items)
- Reports (executive summary, findings)
- Contracts (terms, conditions)

After generating a document, provide the download URL so the user can access it."""


CANNED_PROMPTS = [
    "Create a 1-page consulting proposal for a website redesign project. Include scope, timeline, and pricing at $5,000.",
    "Generate a meeting summary PDF with 3 action items and next steps for a product launch.",
    "Make a professional invoice PDF for 10 hours of development work at $150/hour.",
]


async def main() -> None:
    """Run the PDF generator agent REPL."""
    print("\n\033[1m PDF Generator Agent\033[0m")
    print("=" * 50)
    print("MCP Server: PDF Generator")
    print("Type 'quit' to exit, 'clear' to reset conversation")
    print("\n\033[90mExample prompts:\033[0m")
    for i, prompt in enumerate(CANNED_PROMPTS, 1):
        print(f"  {i}. {prompt[:60]}...")
    print()

    client = AsyncDedalus()
    runner = DedalusRunner(client)

    messages: list[dict] = []

    while True:
        # Get user input
        try:
            user_input = input("\033[94mYou:\033[0m ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break

        if not user_input:
            continue

        # Handle commands
        if user_input.lower() in ("quit", "exit", "q"):
            print("Goodbye!")
            break

        if user_input.lower() == "clear":
            messages = []
            print("\033[90mConversation cleared.\033[0m\n")
            continue

        # Handle numbered shortcuts for canned prompts
        if user_input in ("1", "2", "3"):
            user_input = CANNED_PROMPTS[int(user_input) - 1]
            print(f"\033[90m> {user_input}\033[0m\n")

        # Add user message
        messages.append({"role": "user", "content": user_input})

        try:
            # Run the agent
            result = await runner.run(
                instructions=SYSTEM_PROMPT,
                messages=messages,
                mcp_servers=MCP_SERVERS,
                model="anthropic/claude-sonnet-4-20250514",
                max_tokens=4096,
                max_steps=10,
                verbose=False,
            )

            # Update conversation history
            messages = result.to_input_list()

            # Print response
            print(f"\n\033[92mAgent:\033[0m {result.final_output}\n")

            # Show tools used
            if result.tools_called:
                tools_str = ", ".join(result.tools_called)
                print(f"\033[90mTools used: {tools_str}\033[0m\n")

        except Exception as e:
            print(f"\n\033[91mError:\033[0m {e}\n")
            # Remove failed user message from history
            if messages and messages[-1].get("role") == "user":
                messages.pop()


if __name__ == "__main__":
    asyncio.run(main())
