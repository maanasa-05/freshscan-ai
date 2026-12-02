from pydantic import BaseModel

class ErrorResponse(BaseModel):
    status: str = "error"
    error_code: str
    message: str
