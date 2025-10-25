from google.adk.agents.llm_agent import LlmAgent
from google.adk.sessions import InMemorySessionService
from google.adk.memory import InMemoryMemoryService
from google.adk.artifacts import InMemoryArtifactService
from google.adk.runners import Runner
from google.genai import types

from dotenv import load_dotenv
import traceback

load_dotenv()

class TellTimeAgent:
    SUPPORTED_CONTENT_TYPES = ["text", "text/plain"]

    def __init__(self):
        """
        Initialize the agent TellTimeAgent
        - creates the LLM agent (Gemini model)
        - setup session handling, memory and a runner to execute tasks
        """
        self._agent = self._build_agent()
        self._user_id = "time_agent_user"

        self._runner = Runner(
            app_name=self._agent.name,
            agent=self._agent,
            artifact_service=InMemoryArtifactService(),
            session_service=InMemorySessionService(),
            memory_service=InMemoryMemoryService()
        )

        


    def _build_agent(self) -> LlmAgent:
        """
        Creates and returns a Gemini agent with basic settings
        """    
        return LlmAgent(
            model='gemini-2.0-flash',
            name='tell_time_agent',
            description='Returns the current time',
            instruction='Reply with current time in the format YYYY-MM-DD HH:MM:SS'
        )
    
    async def invoke(self, query:str, session_id:str) -> str:
        """
        Handle user query adn resturn agent response as string
        
        Args:
        query- user query
        session_id - helps group messages into a session
        Returns:
        Agents response as string
        """

        try:
            session = await self._runner.session_service.get_session(
                app_name=self._agent.name,
                user_id=self._user_id,
                session_id=session_id
            )
            if session is None:
                session = await self._runner.session_service.create_session(
                    app_name=self._agent.name,
                    user_id=self._user_id,
                    session_id=session_id,
                    state={}
                )
            content = types.Content(
                role="user",
                parts=[types.Part.from_text(text=query)]
            )    

            last_event = None

            async for event in self._runner.run_async(
                user_id=self._user_id,
                session_id=session.id,
                new_message=content
            ):
                last_event = event

            if not last_event or not last_event.content or not last_event.content.parts:
                return ""

            return '\n'.join([p.text for p in last_event.content.parts if p.text])    

        except Exception as e:
            print(f'An error occured in TellTimeAgent.invoke: {e}')
            traceback.print_exc()
            return "Sorry, I encountered an internal error and couldn't process your request"
