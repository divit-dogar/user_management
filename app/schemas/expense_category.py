from pydantic import BaseModel


class ExpenseCategoryCreate(BaseModel):
    name: str
    description: str | None = None


class ExpenseCategoryResponse(BaseModel):
    id: int
    name: str
    description: str | None = None

    model_config = {
        "from_attributes": True
    }
    