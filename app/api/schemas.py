from pydantic import BaseModel, Field


# DTO: defines the input contract of the API.
class AskRequest(BaseModel):
    question: str = Field(min_length=1, max_length=2000)


# DTO: defines the output contract of the API.
class AskResponse(BaseModel):
    answer: str
    model: str
    input_tokens: int
    output_tokens: int
