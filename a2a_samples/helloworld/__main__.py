import uvicorn

from a2a.server.apps import A2AStarletteApplication
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.tasks import InMemoryTaskStore
from a2a.types import (
    AgentCapabilities,
    AgentCard,
    AgentSkill
)

from .agent_executor import (
    HelloWorldAgentExecutor
)


if __name__ == "__main__":

    skill = AgentSkill(
        id="hello_world",
        name="Return hello world",
        description="A simple skill that returns hello world",
        tags=["hello","hello world"],
        examples=["hi", "hello", "hey"],
    )

    extended_skill = AgentSkill(
        id="super_hello_world",
        name="Returns a SUPER hello world",
        description="A more enthusiastic greeting, only for authenticated users",
        tags=["super", "hello", "hello world", "extended"],
        examples=["super hi", "give me a super hello", "hey"])

    public_agent_card = AgentCard(
        name="Hello World Agent",
        description="A simple agent that returns hello world",
        url="http://localhost:9999",
        version="1.0.0",
        default_input_modes=["text"],
        default_output_modes=["text"],
        capabilities=AgentCapabilities(streaming=True),
        skills=[skill],
        supports_authenticated_extended_card=True)

    specific_extended_agent_card = public_agent_card.model_copy(
        update={
                "name": "Hello World Agent - Extended",
                "description": "Fully featured hello world agent for authenticated users",
                'version': "1.0.1",
                'skills': [
                    skill, 
                    extended_skill]
                }
    )

    request_handler = DefaultRequestHandler(
        agent_executor=HelloWorldAgentExecutor(),
        task_store=InMemoryTaskStore(),
    )

    server  = A2AStarletteApplication(
        agent_card=public_agent_card,
        extended_agent_card=specific_extended_agent_card,
        http_handler=request_handler,
   )
    
    uvicorn.run(server.build(), host="localhost", port=9999)