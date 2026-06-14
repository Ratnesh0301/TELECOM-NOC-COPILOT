from pydantic import BaseModel


class RootCauseReport(BaseModel):

    root_cause: str

    confidence: float

    reasoning: str