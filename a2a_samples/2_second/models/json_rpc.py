from unittest.mock import Base
from pydantic import BaseModel, Field
from typing import List, Literal, Any
from uuid import uuid4

class JSONRPCMessage(BaseModel):
    """
    Defines the base structure for any JSON-RPC 2.0 request, response, or notification.
    """

    id: str | int | None = None
    """
    A unique identifier established by the client. It must be a String, a Number, or null.
    The server must reply with the same value in the response. This property is omitted for notifications.
    """
    jsonrpc: Literal['2.0'] = '2.0'
    """
    The version of the JSON-RPC protocol. MUST be exactly "2.0".
    """

class JSONRPCRequest(JSONRPCMessage):
    """
    Represents a JSON-RPC 2.0 Request object.
    """
    method: str
    """
    A string containing the name of the method to be invoked.
    """
    params: dict[str, Any] | None = None
    """
    A structured value holding the parameter values to be used during the method invocation.
    """

class JSONRPCError(BaseModel):
    """
    Represents a JSON-RPC 2.0 Error object, included in an error response.
    """

    code: int
    """
    A number that indicates the error type that occurred.
    """
    data: Any | None = None
    """
    A primitive or structured value containing additional information about the error.
    This may be omitted.
    """
    message: str
    """
    A string providing a short description of the error.
    """

class JSONRPCResponse(JSONRPCMessage):
    result: Any | None = None
    """
    the successful result from method call
    """
    error: JSONRPCError | None = None
    """
    error object if the method fails
    """

class InternalError(JSONRPCError):
    """
    An error indicating an internal error on the server.
    """

    code: Literal[-32603] = -32603
    """
    The error code for an internal server error.
    """
    
    # Default error message describing the type of error
    message: str = "Internal error"

    # Optional debug details (e.g., traceback or context info)
    data: Any | None = None
