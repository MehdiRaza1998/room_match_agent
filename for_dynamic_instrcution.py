from agents import Agent, Runner, AsyncOpenAI, OpenAIChatCompletionsModel, function_tool, ModelSettings, set_tracing_disabled, RunContextWrapper
import os
import asyncio
from dotenv import load_dotenv, find_dotenv
from tavily import TavilyClient, AsyncTavilyClient
import UserClass
from openai.types.responses import ResponseTextDeltaEvent


set_tracing_disabled(True)

load_dotenv()

GEMINI_KEY = os.getenv("GEMINI_API_KEY")
tavily_api_key = os.getenv("TAVILY_API_KEY")
tavily_client = AsyncTavilyClient(api_key=tavily_api_key)

provider : AsyncOpenAI = AsyncOpenAI(
    api_key=GEMINI_KEY,
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
)

model : OpenAIChatCompletionsModel = OpenAIChatCompletionsModel(
    model="gemini-2.5-flash",
    openai_client=provider,
)

def special_prompt(local_context: RunContextWrapper[UserClass.User], agent: Agent) -> str:
    print("CALLED SPECIAL PROMPT")
    print(local_context.context)
    print(agent.name)
    # return f"you are a an agent with user name {local_context.context.name} and agent name {agent.name}, who tells what he knows" 
    return f"you are a an agent who helps in everything"

def setup_agent_with_context(user: UserClass.User):
    # Dynamic max_tokens based on user age
    max_tokens = 10000 if user.age > 30 else 50
    print(f"Setting max_tokens to {max_tokens} for user age {user.age}")
    
    my_agent : Agent = Agent(
        name="hello_agent",
        model=model,
        instructions=special_prompt,
        tools=[fetch_user_age, fetch_user_context],
        model_settings=ModelSettings(
            temperature=0.7,
            max_tokens=max_tokens,
        ),
    )
    return my_agent


#CONTEXT BASED FUNCTION TOOLS NOW
@function_tool
async def fetch_user_age(wrapper: RunContextWrapper[UserClass.User]) -> str:  
    print("CALLED FETCH USER AGE")
    return f"User {wrapper.context.name} is {wrapper.context.age} years old"

@function_tool
async def fetch_user_context(wrapper: RunContextWrapper[UserClass.User]) -> str:  
    print("CALLED FETCH USER CONTEXT")
    return f"{wrapper.context}"


async def call_agent_with_context(my_agent, user):
    # prompt = "What's the user age? and what's the best anime as per his age to watch now in 2025? favorite genre is action";
    # prompt2 = "what's the user age and email?"
    # prompt = "hi, what's user name, and what's your name? and what is lucid dreaming?"
    prompt = "what is lucid dreaming?"
    result: Runner =  Runner.run_streamed(my_agent, 
        prompt, 
        context=user)

    async for event in result.stream_events():
        if event.type == "raw_response_event" and isinstance(event.data, ResponseTextDeltaEvent):
            print(event.data.delta, end="", flush=True)
    # print(result.final_output)





user = UserClass.User(name="Mehdi", age=25, email="mehdi@example.com")

agent = setup_agent_with_context(user)
asyncio.run(call_agent_with_context(agent, user))

