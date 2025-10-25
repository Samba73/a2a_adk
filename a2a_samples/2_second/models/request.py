from models.json_rpc import JSONRPCRequest, JSONRPCResponse

from pydantic import Field
from typing import Annotated, Union, Literal
from pydantic.type_adapter import TypeAdapter

from models.task import Task, TaskSendParams, TaskQueryParams

class SendTaskRequest(JSONRPCRequest):
    """
    Represents a JSON-RPC request for the `tasks/send` method.
    """
    method: Literal['tasks/send'] = 'tasks/send'
    """
    The method name. Must be 'tasks/get'.
    """
    params: TaskSendParams
    """
    The parameters for querying a task.
    """

class GetTaskRequest(JSONRPCRequest):
    """
    Represents a JSON-RPC request for the `tasks/get` method.
    """
    method: Literal['tasks/get'] = 'tasks/get'
    """
    The method name. Must be 'tasks/get'.
    """
    params: TaskQueryParams
    """
    The parameters for querying a task.
    """

A2ARequest = TypeAdapter(
    Annotated[
        Union[
            SendTaskRequest,
            GetTaskRequest,
            #CancelTaskRequest
        ],
        Field(discriminator="method")
    ]
)

class SendTaskResponse(JSONRPCResponse):
    result: Task | None = None

class GetTaskResponse(JSONRPCResponse):
    result: Task | None = None    