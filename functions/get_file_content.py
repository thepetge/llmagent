import os

from google.genai import types

def get_file_content(working_directory, file_path):
        try:
            abs_working_dir = os.path.abspath(working_directory)
            real_file_path = os.path.join(abs_working_dir, file_path)
            print(real_file_path)
            if os.path.commonpath([abs_working_dir, real_file_path]) != abs_working_dir:
                return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'
            if not os.path.isfile(real_file_path):
                return f'Error: File not found or is not a regular file: "{file_path}"'
                
            max_chars = 10000
            
            with open(real_file_path, "r") as f:
                content = f.read(max_chars)
                    
                # After reading the first MAX_CHARS...
                if f.read(1):
                    content += f'[...File "{file_path}" truncated at {max_chars} characters]' 
                return content
        except Exception as e:
            return f"Error: {e}"

schema_get_files_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Gets contens of a given file",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Path to a file, relative to the working directory",
            ),
        },
    ),
)
        
    
