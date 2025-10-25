import logging
import re
from server.task_manager import InMemoryTaskManager
from agents.google_adk.agent import TellTimeAgent

from models.request import SendTaskRequest, GetTaskRequest, SendTaskResponse
from models.task import Message, Task, TextPart, TaskStatus, TaskState

logger = logging.getLogger(__name__)

class AgentTaskManager(InMemoryTaskManager):
    """
    This class connects the Gemini model agent to the task system

    - it inherits all the logic from InMemoryTaskManager
    - it overrides the part where we handle a new task (on_send_task)
    - it uses gemini agent to generate a response
    """
    def __init__(self, agent:TellTimeAgent):
        super().__init__()
        self.agent = agent


    def _get_user_query(self, request: SendTaskRequest) -> str:
        """
        Get the users' text input from the request object

        Args:
            request: A SendTaskRequest object
        Return:
            str - The actual text the user asked    
        """    
        return request.params.message.parts[0].text
    
    async def on_send_task(self, request: SendTaskRequest) -> SendTaskResponse:
        """
        this is heart of task manager

        it does following
        - save the task to memory
        - ask gemeini agent for a response
        - format the reply as message
        - save the response into task history
        - return the updated task to the caller

        """
        logger.info(f'Processing new task: {request.params.id}')

        task = await self.upsert_task(request.params)

        query = self._get_user_query(request)

        result_text = await self.agent.invoke(query, request.params.session_id)

        agent_message = Message(
            role="agent",
            parts=[TextPart(text=result_text)]
        )

        async with self.lock:
            task.status = TaskStatus(state=TaskState.COMPLETED)
            task.history.append(agent_message)
        return SendTaskResponse(id=request.id, result=task)