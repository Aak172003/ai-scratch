import asyncio

from client.llm_client import LLMClient
print("Hello World")

async def main():
    client = LLMClient()
    message =[{
        "role":"user", 
        "content":"what's up?"
    }]

    # now we are using AsyncGenerator so we can avoid await and async 

    # await client.chat_completion(message , False)

    async for event in  client.chat_completion(message , False):
        print("Inside AsyncGenerator")
        print(event)

    print("Outside AsyncGenerator")

# we can't call main function using await we need to use asyncio.run(function_name())
asyncio.run(main())