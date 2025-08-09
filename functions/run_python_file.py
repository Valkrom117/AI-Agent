import os
import subprocess
from google.genai import types

def run_python_file(working_directory, file_path, args=[]):
    working_directory_path = os.path.abspath(working_directory)
    full_path = os.path.abspath(os.path.join(working_directory, file_path))

    if not full_path.startswith(working_directory_path):
        return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
    
    if not os.path.isfile(full_path):
        return f'Error: File "{file_path}" not found.'
    
    if not file_path.endswith(".py"):
        return f'Error: "{file_path}" is not a Python file.'

    try:
        completed_process = subprocess.run(["python", file_path] + args ,capture_output=True, timeout=30, cwd=working_directory, text=True)
        
        if completed_process.returncode != 0:
            err_string = f"\nProcess exited with code {completed_process.returncode}"
        else:
            err_string = ""
        
        if not completed_process.stdout and not completed_process.stderr:
            return "No output produced."

        return f"STDOUT: {completed_process.stdout}, STDERR: {completed_process.stderr}" + err_string
    
    except Exception as e:
        return f"Error: executing Python file: {e}"

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Runs python file in the specified directory, constrained to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The path to run files from, relative to the working directory.",
            ),
            "args": types.Schema(
                type=types.Type.STRING,
                description="List of arguments for passing to the function when needed",
            ),
        },
    ),
)