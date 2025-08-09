import os
import sys
from dotenv import load_dotenv
from google import genai
from google.genai import types
from functions.get_files_info import schema_get_files_info
from functions.get_file_content import schema_get_file_content
from functions.write_file import schema_write_file
from functions.run_python_file import schema_run_python_file
from functions.call_function import call_function
from prompts import system_prompt

available_functions = types.Tool(
    function_declarations=[
        schema_get_files_info, schema_get_file_content, schema_run_python_file, schema_write_file
    ]
)

messages = [
    types.Content(role="user", parts=[types.Part(text=sys.argv[1])]),
]

load_dotenv()
verbose = "--verbose" in sys.argv
api_key = os.environ.get("GEMINI_API_KEY")

client = genai.Client(api_key=api_key)

def main():
    content_call = 0
    while content_call < 20: 
        content_call += 1
        try:
            response = client.models.generate_content(
                model="gemini-2.0-flash-001",
                contents=messages,
                config=types.GenerateContentConfig(tools=[available_functions],system_instruction=system_prompt))
            
            for candidate in response.candidates:
                content = candidate.content
                # If the response role is 'assistant', convert it to 'model'
                if getattr(content, 'role', None) == 'assistant':
                    content = types.Content(role="model", parts=content.parts)
                # Only append if it's one of the allowed roles
                if content.role in ("user", "model"):
                    messages.append(content)
            
            if response.function_calls:
                for function_call_part in response.function_calls:
                    function_result = call_function(function_call_part, verbose)
                    if not function_result.parts or not function_result.parts[0].function_response.response:
                        raise Exception
                    if verbose: print(f"-> {function_result.parts[0].function_response.response}")
                    messages.append(function_result)
                    # print(f"Calling function: {function_call_part.name}({function_call_part.args})")
            elif response.text:
                print(response.text)
                break

            if len(sys.argv) >2 and verbose:
                print(f"User prompt: {sys.argv[1]}")
                print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
                print(f"Response tokens: {response.usage_metadata.candidates_token_count}")
        except Exception as e:
            print(e)
            sys.exit(1)

if __name__ == "__main__":
    main()

