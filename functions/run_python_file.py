import os
import subprocess

from google.genai import types

def run_python_file(working_directory, file_path, args=None):
    try:
        abs_working_dir = os.path.abspath(working_directory)
        real_file_path = os.path.abspath(os.path.join(abs_working_dir, file_path))
        print(real_file_path)
        if os.path.commonpath([abs_working_dir, real_file_path]) != abs_working_dir:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
        
        if not os.path.isfile(real_file_path):
            return f'Error: "{file_path}" does not exist or is not a regular file'
        
        if real_file_path[-3:] != ".py":
            return f'Error: "{file_path}" is not a Python file'
            
        command = ["python", real_file_path]
        
        if args is not None:
            command.extend(args)
            
        result = subprocess.run(command, capture_output=True, text=True, timeout=30)
        output = ""
        if result.returncode != 0:
            output += f"Process exited with code {result.returncode}\n"
        if len(result.stdout) > 0:
            output += f"STDOUT: {result.stdout}\n"
        if len(result.stderr) > 0:
            output += f"STDERR: {result.stderr}\n"
        return output
    except Exception as e:
        return f"Error: executing Python file: {e}"
        
schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Runs given python file",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="path to python file. Relative to working directory",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                items=types.Schema(type=types.Type.STRING),
                description="optional array of string containing the args to python file",
            ),
        },
    ),
)
    