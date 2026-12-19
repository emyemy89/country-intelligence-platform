"""Run the LangGraph travel assistant in the terminal."""

from langchain_core.messages import HumanMessage, SystemMessage

from country_intelligence_platform.agent.graph import graph
from country_intelligence_platform.agent.model import SYSTEM_PROMPT


def main():
    messages = [
        SystemMessage(content=SYSTEM_PROMPT)
    ]

    print("Intelligent Travel Helper")
    print("Type 'exit' to quit.\n")

    while True:
        user_input = input("You: ").strip()

        if user_input.lower() in {"exit", "quit"}:
            break

        if not user_input:
            continue

        messages.append(HumanMessage(content=user_input))

        try:
            result = graph.invoke({
                "messages": messages
            })

            messages = result["messages"]

            print(f"\nAssistant: {messages[-1].content}\n")

        except Exception as error:
            messages.pop()
            print(f"\nError: {error}\n")


if __name__ == "__main__":
    main()
