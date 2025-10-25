
from fastapi.encoders import jsonable_encoder
from models.json_rpc import JSONRPCResponse, InternalError
from models.agent import AgentCard
from models.request import A2ARequest, SendTaskRequest, SendTaskResponse
from agents.google_adk import task_manager

from starlette.applications import Starlette
from starlette.requests import Request
from starlette.responses import JSONResponse

import json
import logging
logger = logging.getLogger(__name__)


class A2AServer:
    def __init__(self, host="localhost", port=5000, agent_card:AgentCard=None, task_manager:task_manager=None):
        
        self.host=host
        self.port=port
        self.agent_card=agent_card
        self.task_manager=task_manager

        self.app = Starlette()

        self.app.add_route("/", self._handle_request, methods=["POST"])

        self.app.add_route("/.well-known/agent.json", self._get_agent_card, methods=["GET"])

    def start(self):
        if not self.agent_card or not self.task_manager:
            raise ValueError("Agent card and task manager are required")
        
        import uvicorn
        uvicorn.run(self.app, host=self.host, port=self.port)

    def _get_agent_card(self, request:Request) -> JSONResponse:
        """
        EP for agent discovery
        """    
        return JSONResponse(self.agent_card.model_dump(exclude_none=True))
    
    async def _handle_request(self, request:Request):
        """
        This method handles task requests sent to the root path ('/')

        - Parses incoming request
        - Validates the JSON-RPC message
        - For supported task types, delegates to task_manager
        - Returns response or error
        
        """
        try:
            body = await request.json()
            print(f'\n Incoming JSON: {json.dumps(body, indent=2)}')

            json_rpc = A2ARequest.validate_python(body)

            if isinstance(json_rpc, SendTaskRequest):
                # print("SendTaskRequest")
                result = await self.task_manager.on_send_task(json_rpc)
                # print(f'result: {result}')
            else:
                raise ValueError(f'Unsupported A2A method: {type(json_rpc)}')
            return self._create_response(result)    
        
        except Exception as e:    
            logger.error(f'Exception: {e}')
            return JSONResponse(
                JSONRPCResponse(id=None, error=InternalError(message=str(e))).model_dump(),
                status_code=400
            )
        
    def _create_response(self, result):
        """
        converts JSONRPCResponse object into a JSON Http Response
        """
        
        if isinstance(result, JSONRPCResponse):
            print(f'type of result: {type(result)}')
            return JSONResponse(content=jsonable_encoder(result.model_dump(exclude_none=True)))
        else:
            raise ValueError('Invalid Response type')