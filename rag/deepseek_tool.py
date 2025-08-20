import os

from openai import OpenAI, api_key

# load from .env DEEPSEEK_API_KEY
deepseek_api_key = os.getenv('DEEPSEEK_API_KEY')

client = OpenAI(api_key=deepseek_api_key, base_url="https://api.deepseek.com")

# write a function to handle the chat completion
def chat(user_message:str,
         system_message="You are a helpful assistant",
         model="deepseek-chat", stream=False):
    messages = [
        {"role": "system", "content": system_message},
        {"role": "user", "content": user_message},
    ]
    response = client.chat.completions.create(
        model=model,
        messages=messages,
        stream=stream
    )

    return response.choices[0].message.content
