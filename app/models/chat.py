from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime

class ChatMessageBase(BaseModel):
    role: str = Field(..., description="Role of the sender (user, assistant, system)")
    content: str = Field(..., description="Content of the message")

class ChatMessageCreate(ChatMessageBase):
    pass

class ChatMessageResponse(ChatMessageBase):
    id: str
    user_id: str
    clerk_id: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
