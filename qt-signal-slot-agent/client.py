import asyncio
import os
import sys
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

async def main():
    # Set up server parameter to launch 'server.py' using the same Python interpreter
    server_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "server.py")
    
    server_params = StdioServerParameters(
        command=sys.executable,
        args=[server_path],
        env={**os.environ}
    )
    
    print("="*60)
    print("Connecting to Qt Signal-Slot Expert Agent MCP Server [v1.1 - 15s Timeout Active]...")
    print("="*60)
    
    try:
        async with stdio_client(server_params) as (read_stream, write_stream):
            async with ClientSession(read_stream, write_stream) as session:
                # Initialize the connection
                await session.initialize()
                print("Status: Connected Successfully! [v1.1]\n")
                
                # Fetch registered tools
                tools_response = await session.list_tools()
                tools = tools_response.tools
                
                while True:
                    print("\n" + "="*50)
                    print("Select an MCP Tool to Execute:")
                    print("="*50)
                    for idx, tool in enumerate(tools, 1):
                        print(f"  [{idx}] {tool.name} - {tool.description.split('.')[0]}")
                    print("  [q] Quit")
                    
                    choice = input("\nSelection: ").strip()
                    if choice.lower() == 'q':
                        print("Exiting client. Goodbye!")
                        break
                    
                    try:
                        choice_idx = int(choice) - 1
                        if choice_idx < 0 or choice_idx >= len(tools):
                            print("Invalid selection. Try again.")
                            continue
                    except ValueError:
                        print("Invalid input. Enter a number or 'q'.")
                        continue
                    
                    selected_tool = tools[choice_idx]
                    print(f"\n>>> Running tool: {selected_tool.name}")
                    
                    # Gather inputs based on which tool was selected
                    arguments = {}
                    if selected_tool.name == "explain_signal_slot":
                        arguments["query"] = input("Enter concept/question: ").strip()
                        if not arguments["query"]:
                            print("Query cannot be empty.")
                            continue
                            
                    elif selected_tool.name == "generate_connection_code":
                        arguments["sender_class"] = input("Sender Class (e.g., QPushButton): ").strip()
                        arguments["signal_name"] = input("Signal Name (e.g., clicked): ").strip()
                        arguments["receiver_class"] = input("Receiver Class (e.g., MainWindow): ").strip()
                        arguments["slot_name"] = input("Slot Name (e.g., onButtonClicked): ").strip()
                        
                        if not all(arguments.values()):
                            print("All fields are required.")
                            continue
                            
                    elif selected_tool.name == "debug_connection_error":
                        arguments["error_message"] = input("Enter error message or warning: ").strip()
                        if not arguments["error_message"]:
                            print("Error message cannot be empty.")
                            continue
                            
                    elif selected_tool.name == "generate_custom_signal_example":
                        arguments["description"] = input("Describe the custom signal (e.g., 'emits string on network receive'): ").strip()
                        if not arguments["description"]:
                            print("Description cannot be empty.")
                            continue
                    
                    print("\nSending request to server. Please wait...")
                    try:
                        result = await session.call_tool(selected_tool.name, arguments=arguments)
                        print("\n" + "-"*50)
                        print("SERVER RESPONSE:")
                        print("-"*50)
                        for content in result.content:
                            if hasattr(content, "text"):
                                print(content.text)
                            else:
                                print(content)
                        print("-"*50)
                    except Exception as e:
                        print(f"\n[Error] Tool execution failed: {e}")
                        
    except Exception as e:
        print(f"\n[Connection Error] Failed to start or connect to the server: {e}")
        print("Please verify that all dependencies are installed and `.env` is configured correctly.")

if __name__ == "__main__":
    try:
        # Run the asyncio main loop
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nClient terminated by user.")
