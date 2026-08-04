from pydantic import BaseModel,EmailStr, Field
from typing import Optional

# sign-up
class SignupRequest(BaseModel):
    employee_id: str = Field(..., min_length=1)
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=128)
    name: Optional[str] = None

# log in 
class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=1)

# TOKEN
class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"

# CHAT
class ChatIn(BaseModel):
    message: str = Field(..., min_length=1)
    thread_id: Optional[str] = Field(
        default=None,
        max_length=64,
        pattern=r"^[A-Za-z0-9_-]+$",
    )


# ticket
class TicketAnalysis(BaseModel):
    is_it_related: bool
    needs_clarification: bool = False
    clarification_question: str | None = None

    category: str |None = None
    subcategory: str | None = None

    priority: str | None = None
    summary: str | None = None
    description: str | None = None