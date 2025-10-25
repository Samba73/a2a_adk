from abc import ABC, abstractmethod
from typing import Dict
import asyncio

from models.request import (
    SendTaskRequest, SendTaskResponse,
    GetTaskRequest, GetTaskResponse
)

from models.task import (
    Task, TaskSendParams, TaskQueryParams,
    TaskStatus, TaskState, Message
)

class TaskManager(ABC):
    """
    this is base interface class.

    All task managers must implement these 2 async methods
    - on_send_task(): to recieve and process new tasks
    - on_get_task(): to fetch the current status or conversation history of a task
    
    This ensures implementation follows a consistent structure
    """

    @abstractmethod
    async def on_send_task(self, request:SendTaskRequest)-> SendTaskResponse:
        """ this method will handle new incoming requests"""
        pass

    @abstractmethod
    async def on_get_task(seld, request:GetTaskRequest)-> GetTaskResponse:
        """this method will fetch task details by Task ID"""
        pass

class InMemoryTaskManager(TaskManager):
    """
    a simple temporary task manager that stores everything in memory (RAM)

    this can be used for Demo, development and single session interactions

    For production, persistent storage should be used 
    """
    def __init__(self):
        self.tasks: Dict[str, Task] = {}
        self.lock=asyncio.Lock()

    async def upsert_task(self, params: TaskSendParams)->Task:
        """
        Create / Update task

        Create a new task  if it doesnt exists, or update the history if it does exists
        """    
        async with self.lock:
            task = self.tasks.get(params.id)

            if task is None:
                task = Task(
                    id=params.id,
                    status=TaskStatus(state=TaskState.SUBMITTED),
                    history=[params.message]
                )
            else:
                task.history.append(params.message)

            return task        

    async def on_send_task(self, request: SendTaskRequest)-> SendTaskResponse:
        raise NotImplementedError("on_send_task() must be implemented in subclass")
    
    async def on_get_task(self, request: GetTaskRequest)-> GetTaskResponse:
        async with self.lock:
            query: TaskQueryParams = request.params
            task=self.tasks.get(query.id)

            if not task:
                return GetTaskResponse(id=request.id, error={"message": "Task not found"})
            
            task_copy=task.model_copy()
            if query.history_length is not None:
                task_copy.history = task_copy.history[-query.history_length:]
            else:
                task_copy.history = task_copy.history    

            return GetTaskResponse(id=request.id, result=task_copy)    