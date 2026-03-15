"""
Provides PromptFactory for loading prompt templates.
"""
import os
from docx import Document

class PromptFactory:
    """
    Factory for loading and assembling agent prompts.
    """

    def read_docx_file(self, file_path):
        try:
            doc = Document(file_path)
            paragraphs = [para.text for para in doc.paragraphs]
            return "\n".join(paragraphs)
        except Exception as e:
            print(f"Error reading DOCX file {file_path}: {e}")
            return ""

    def load_prompt_content(self, file_path):
        if not os.path.exists(file_path):
            raise Exception(f"File not found: {file_path}")

        _, extension = os.path.splitext(file_path)
        extension = extension.lower()
        if extension == ".txt":
            try:
                with open(file_path, "r", encoding="utf-8") as f:
                    return f.read()
            except Exception as e:
                print(f"Error reading text file {file_path}: {e}")
                return ""
        elif extension == ".docx":
            return self.read_docx_file(file_path)
        else:
            print(f"Unsupported file type: {extension}")
            return ""

    def get_agent_prompt(self):
        """
        Loads prompt templates and concatenates them.
        """
        current_file_directory = os.path.dirname(os.path.abspath(__file__))
        prompt_library_folder = "prompt_library"
        
        # We'll use a simple agent prompt for now
        agent_prompt_file = os.path.join(current_file_directory, prompt_library_folder, "AgentPrompt.txt")

        # If it doesn't exist, return a default
        if not os.path.exists(agent_prompt_file):
             return "You are an AI agent that can interact with Figma files. Use the available tools to fetch file content when asked. You are helpful and concise."

        return self.load_prompt_content(agent_prompt_file)
