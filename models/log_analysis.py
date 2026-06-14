from pydantic import BaseModel

class LogAnalysisResult(BaseModel):
    total_errors: int
    total_warnings: int
    detected_patterns: list[str]
    anamolies: list[str]
    summary: str

    