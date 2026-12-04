import os
import google.generativeai as genai

# Make sure your key is still active in the terminal!
api_key = os.environ.get("GEMINI_API_KEY")
genai.configure(api_key=api_key)

print("Models available to your API key for text generation:")
for m in genai.list_models():
    if 'generateContent' in m.supported_generation_methods:
        print(m.name)