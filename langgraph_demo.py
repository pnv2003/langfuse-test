import os
from dotenv import load_dotenv
from typing import Annotated
from typing_extensions import TypedDict

from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.tools import tool
from langgraph.graph import StateGraph
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode
from langfuse.langchain import CallbackHandler

# Load environment variables
load_dotenv()


# Define the state for our graph
class State(TypedDict):
    """State represents the data passed between nodes in the graph."""
    messages: Annotated[list, add_messages]


# Define some tools for the agent
@tool
def get_weather(city: str) -> str:
    """Get the current weather for a given city.
    
    Args:
        city: The name of the city to get weather for
    """
    # Mock weather data
    weather_data = {
        "san francisco": "Foggy, 65°F",
        "new york": "Sunny, 72°F",
        "london": "Rainy, 58°F",
        "tokyo": "Clear, 68°F",
    }
    return weather_data.get(city.lower(), f"Weather data not available for {city}")


@tool
def calculate(expression: str) -> str:
    """Safely evaluate a mathematical expression.
    
    Args:
        expression: A mathematical expression to evaluate (e.g., "2 + 2")
    """
    try:
        result = eval(expression, {"__builtins__": {}}, {})
        return f"Result: {result}"
    except Exception as e:
        return f"Error evaluating expression: {str(e)}"


def create_agent():
    """Create a LangGraph agent with tools."""
    
    # Initialize LLM with tools
    tools = [get_weather, calculate]
    llm = ChatOpenAI(
        base_url="https://integrate.api.nvidia.com/v1",
        api_key=os.getenv("NVIDIA_API_KEY"),
        model_name="qwen/qwen3-235b-a22b",
        temperature=0.2,
    )
    llm_with_tools = llm.bind_tools(tools)
    
    # Define the chatbot node
    def chatbot(state: State):
        """Main chatbot logic that invokes the LLM."""
        return {"messages": [llm_with_tools.invoke(state["messages"])]}
    
    # Build the graph
    graph_builder = StateGraph(State)
    
    # Add nodes
    graph_builder.add_node("chatbot", chatbot)
    graph_builder.add_node("tools", ToolNode(tools))
    
    # Add edges
    graph_builder.set_entry_point("chatbot")
    
    # Conditional edge: if tools are called, go to tools node, otherwise finish
    def should_continue(state: State):
        """Determine if we should continue to tools or end."""
        messages = state["messages"]
        last_message = messages[-1]
        # If there are tool calls, continue to tools
        if hasattr(last_message, "tool_calls") and last_message.tool_calls:
            return "tools"
        # Otherwise, end
        return "end"
    
    graph_builder.add_conditional_edges(
        "chatbot",
        should_continue,
        {
            "tools": "tools",
            "end": "__end__",
        }
    )
    
    # After tools, go back to chatbot
    graph_builder.add_edge("tools", "chatbot")
    
    # Compile the graph
    return graph_builder.compile()


def main():
    """Run the LangGraph agent with Langfuse tracing."""
    
    # Initialize Langfuse callback handler
    # It will automatically read from environment variables:
    # - LANGFUSE_PUBLIC_KEY
    # - LANGFUSE_SECRET_KEY
    # - LANGFUSE_BASE_URL
    langfuse_handler = CallbackHandler()
    
    # Create the agent
    graph = create_agent()
    
    # Example conversations
    conversations = [
        "What's the weather in San Francisco?",
        "What is 15 * 23?",
        "Can you check the weather in Tokyo and calculate 100 / 4?"
    ]
    
    print("=" * 60)
    print("LangGraph Agent with Langfuse Tracing Demo")
    print("=" * 60)
    
    for idx, query in enumerate(conversations, 1):
        print(f"\n🤔 User: {query}")
        print("-" * 60)
        
        # Stream the response with Langfuse tracing
        # Set session_id, user_id, and tags via metadata (not in CallbackHandler constructor)
        for event in graph.stream(
            {"messages": [HumanMessage(content=query)]},
            config={
                "callbacks": [langfuse_handler],
                "metadata": {
                    "langfuse_session_id": "langgraph-demo-session",
                    "langfuse_user_id": "demo-user",
                    "langfuse_tags": ["langgraph", "weather-agent", f"query-{idx}"]
                }
            }
        ):
            # Print intermediate steps
            for node_name, node_data in event.items():
                if "messages" in node_data and node_data["messages"]:
                    last_msg = node_data["messages"][-1]
                    if hasattr(last_msg, "content") and last_msg.content:
                        print(f"✅ {node_name}: {last_msg.content}")
                    elif hasattr(last_msg, "tool_calls") and last_msg.tool_calls:
                        for tool_call in last_msg.tool_calls:
                            print(f"🔧 Tool call: {tool_call['name']}({tool_call['args']})")
        
        print()
    
    print("=" * 60)
    print("✨ All traces sent to Langfuse!")
    print("📊 View traces at: http://localhost:3000")
    print("=" * 60)


if __name__ == "__main__":
    main()
