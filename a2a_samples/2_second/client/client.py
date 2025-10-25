import json
import re
from uuid import uuid4
import httpx
from httpx_sse import connect_sse
from typing import Any

from models.agent import AgentCard
from models.request import SendTaskRequest, GetTaskRequest
from models.json_rpc import JSONRPCRequest
from models.task import Task, TaskSendParams

class A2AClientHTTPError(Exception):
    """
    raised when HTTP request fails
    """
    pass

class A2AClientJSONError(Exception):
    """
    raised when request is not valid JSON
    """
    pass


class A2AClient:
    def __init__(self, agent_card: AgentCard=None, url: str = None):
        """
        initializes A2A client using either Agent Card or a direct Url
        """

        if agent_card:
            self.url = agent_card.url
        elif url:
            self.url = url
        else:
            raise ValueError('Must provide either Agent Card or Url')

    async def get_task(self, payload=dict[str, Any])-> Task:
        request = GetTaskRequest(params=payload)
        response = await self._send_request(request)
        return Task(**response["result"])
    
    async def send_task(self, payload=dict[str, Any])-> Task:
        request = SendTaskRequest(
            id=uuid4().hex,
            params=TaskSendParams(**payload)
        )
        print(f'\n 📤 Sending JSON-RPC request')
        print(json.dumps(request.model_dump(), indent=2))

        response = await self._send_request(request)
        # 🔍 Print the full raw response
        print("\n📥 Received JSON-RPC response:")
        print(json.dumps(response, indent=2))
        return Task(**response["result"])
    
    async def _send_request(self, request: JSONRPCRequest)-> dict[str, Any]:
        async with httpx.AsyncClient() as client:
            try:
                response = await client.post(
                    self.url,
                    json=request.model_dump(),
                    timeout=30
                )
                response.raise_for_status()
                return response.json()

            except httpx.HTTPStatusError as e:
                raise A2AClientHTTPError(e.response.status_code, str(e)) from e
            except json.JSONDecodeError as e:
                raise A2AClientJSONError(str(e)) from e    
        
    
