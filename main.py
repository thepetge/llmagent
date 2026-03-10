import os
import argparse
from dotenv import load_dotenv
from google import genai
from google.genai import types
from functions.call_functions import available_functions, call_function


def main():
    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")
    if (api_key is None):
        raise Exception("Invalid api key")
        
        
    parser = argparse.ArgumentParser(description="Chatbot")
    parser.add_argument("user_prompt", type=str, help="Question to bot")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()
    client = genai.Client(api_key = api_key)
    
    
    
    system_prompt = """
    You are a helpful AI coding agent.
    
    When a user asks a question or makes a request, make a function call plan. You can perform the following operations:
    
    - List files and directories
    - Read file contents
    - Execute Python files with optional arguments
    - Write or overwrite files
    
    All paths you provide should be relative to the working directory. You do not need to specify the working directory in your function calls as it is automatically injected for security reasons.
    """
    
    config=types.GenerateContentConfig(
        tools=[available_functions], system_instruction=system_prompt
    )
    
    messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]
    prompt = args.user_prompt
    
    for _ in range(20):
        content = client.models.generate_content(
            model = "gemini-2.5-flash",
            contents = messages,
            config=config
        )
        
        if content.candidates is not None:
            for candidate in content.candidates:
                if candidate.content is not None:
                    messages.append(candidate.content)
    
        if content.usage_metadata is None:
            raise RuntimeError("usage_metadata not found")
            
        if args.verbose:
            print(f"User prompt: {prompt}")
            print(f"Prompt tokens: {content.usage_metadata.prompt_token_count}")
            print(f"Response tokens: {content.usage_metadata.candidates_token_count}")
        
        if content.function_calls is not None:
            function_results = []
            for function_call in content.function_calls:
                result = call_function(function_call, args.verbose)
                if result.parts is None:
                    raise Exception("no parts found")
                resp = result.parts[0].function_response
                if resp is None:
                    raise Exception("empty response")
                if resp.response is None:
                    raise Exception("empty response")
                function_results.append(result.parts[0])
                if args.verbose:
                    print(f"-> {resp.response}")
            messages.append(types.Content(role="user", parts=function_results))
                    
        else:
            print(f"Response: {content.text}")
            return
        

if __name__ == "__main__":
    main()
