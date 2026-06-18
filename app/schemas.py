from pydantic import BaseModel

class UserBase(BaseModel):
    name: str
    email: str

class UserCreate(UserBase):
    pass

class User(UserBase):
    id: int
    class Config:
        orm_mode = True

class AgentBase(BaseModel):
    name: str
    system_instruction: str
    model: str = "gemini-2.5-flash"
    temperature: float = 1.0

class AgentCreate(AgentBase):
    pass

class Agent(AgentBase):
    id: int
    class Config:
        orm_mode = True

class GenerationRequest(BaseModel):
    prompt: str

class GenerationResponse(BaseModel):
    text: str
    image_base64: str | None = None