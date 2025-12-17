from openai import OpenAI
from mcp import ClientSession, StdioServerParameters, types
from mcp.client.stdio import stdio_client
from typing import List
import asyncio
import nest_asyncio
import os
import json

nest_asyncio.apply()

class MCP_ChatBot:

    def __init__(self, api_key: str = None):
        # Initialize session and client objects
        self.session: ClientSession = None
        self.available_tools: List[dict] = []
        api_key = api_key or os.getenv("OPENAI_API_KEY")

        if not api_key:
            raise ValueError("OpenAI API key not provided. Set OPENAI_API_KEY environment variable or pass it to __init__")

        self.client = OpenAI(api_key=api_key)



    async def process_query(self, query):
        # Create initial input list with user query
        input_list = [
            {"role": "user", "content": query}
        ]

        # Make initial call with the query
        response = self.client.responses.create(
            model="gpt-5",
            tools=self.available_tools,
            input=input_list,
        )

        # Save function call outputs for subsequent requests
        input_list += response.output

        process_query = True
        while process_query:
            # Print any text content from the response
            if hasattr(response, 'output_text') and response.output_text:
                print(response.output_text)

            # Check for function calls in output
            function_calls = [item for item in response.output if item.type == "function_call"]

            if function_calls:
                # Process each function call
                for function_call in function_calls:
                    call_id = function_call.call_id
                    function_name = function_call.name
                    function_args = json.loads(function_call.arguments)

                    print(f"\nCalling tool {function_name} with args {function_args}")

                    # Call the tool through MCP session
                    result = await self.session.call_tool(function_name, arguments=function_args)

                    # Extract the actual content from MCP response
                    # result.content is a list of content items (TextContent, ImageContent, etc.)
                    output_data = []
                    for content_item in result.content:
                        if hasattr(content_item, 'text'):
                            # It's a TextContent object
                            output_data.append(content_item.text)
                        elif hasattr(content_item, 'data'):
                            # Handle other content types if needed
                            output_data.append(content_item.data)

                    # Join all text content
                    output_text = "\n".join(str(item) for item in output_data)

                    # Add function call result to input list
                    input_list.append({
                        "type": "function_call_output",
                        "call_id": call_id,
                        "output": output_text
                    })

                # Make follow-up call with function results
                response = self.client.responses.create(
                    model="gpt-5",
                    tools=self.available_tools,
                    input=input_list,
                )

                # Save new outputs for potential next iteration
                input_list += response.output
            else:
                # No more function calls, we're done
                process_query = False

    
    
    async def chat_loop(self):
        """Run an interactive chat loop"""
        print("\nMCP Chatbot Started!")
        print("Type your queries or 'quit' to exit.")
        
        while True:
            try:
                query = input("\nQuery: ").strip()
        
                if query.lower() == 'quit':
                    break
                    
                await self.process_query(query)
                print("\n")
                    
            except Exception as e:
                print(f"\nError: {str(e)}")
    
    async def connect_to_server_and_run(self):
        # Create server parameters for stdio connection
        server_params = StdioServerParameters(
            command="uv",
            args=["run", "weaviate_server.py"],
            env=None,
        )
        async with stdio_client(server_params) as (read, write):
            async with ClientSession(read, write) as session:
                self.session = session
                # Initialize the connection
                await session.initialize()
    
                # List available tools
                response = await session.list_tools()
                
                tools = response.tools

                print("\nConnected to server with tools:", [tool.name for tool in tools])
                
                self.available_tools = [{
                    "type": "function",
                    "name": tool.name,
                    "description": tool.description,
                    "parameters": tool.inputSchema
                    } for tool in response.tools]

                await self.chat_loop()


async def main():
    chatbot = MCP_ChatBot()
    await chatbot.connect_to_server_and_run()
  

if __name__ == "__main__":
    asyncio.run(main())