import os
import functions.config as c
from google.genai import types

def get_file_content(working_directory, file_path):
    working_directory_path = os.path.abspath(working_directory)
    full_path = os.path.abspath(os.path.join(working_directory, file_path))

    if not full_path.startswith(working_directory_path):
        return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'
    
    if not os.path.isfile(full_path):
        return f'Error: File not found or is not a regular file: "{file_path}"'
    
    try:
        with open(full_path, "r") as f:
            file_content_string = f.read(c.MAX_CHARS)
            if len(f.read()) > 0:
                truncated = f'[...File "{file_path}" truncated at 10000 characters]'
            else:
                truncated = ""
        return file_content_string + truncated
    except Exception as e:
        return f"Error: reading the path {e}"
    
schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="read file contents in the specified directory to a maximun of 10000 characters, constrained to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The path to read files from, relative to the working directory.",
            ),
        },
    ),
)