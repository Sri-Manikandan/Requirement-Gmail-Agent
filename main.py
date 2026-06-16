import os
from dotenv import load_dotenv
from langchain_anthropic import ChatAnthropic
from langgraph.prebuilt import create_react_agent
from tools.gmail_reader_tool import gmail_reader_tool
from tools.claude_analyzer_tool import claude_analyzer_tool
from tools.gmail_sender_tool import gmail_sender_tool

load_dotenv()


def run_agent():
    llm = ChatAnthropic(
        model="claude-sonnet-4-6",
        api_key=os.getenv("ANTHROPIC_API_KEY"),
    )

    tools = [gmail_reader_tool, claude_analyzer_tool, gmail_sender_tool]

    agent = create_react_agent(
        model=llm,
        tools=tools,
        prompt=(
            "You are an AI agent that processes client requirement emails. "
            "Complete these steps in order:\n"
            "1. Call gmail_reader_tool with empty string to fetch the latest unread email\n"
            "2. Extract the body field from the JSON result\n"
            "3. Call claude_analyzer_tool with the email body to get structured analysis JSON\n"
            "4. Call gmail_sender_tool with a JSON string payload: "
            '{\"analysis\": <the analysis dict>, \"original_subject\": <subject string>}'
        ),
    )

    input_text = (
        "Process the latest unread client requirement email: "
        "read it from Gmail, analyze it with Claude, "
        "and send the analysis report to the internal team."
    )

    result = agent.invoke({"messages": [("human", input_text)]})

    final_message = result["messages"][-1].content
    print("\n✅ Agent finished:", final_message)


if __name__ == "__main__":
    run_agent()
