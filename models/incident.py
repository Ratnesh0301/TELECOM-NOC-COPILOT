from pydantic import BaseModel

class IncidentReport(BaseModel):
    incident_id: str
    severity: str
    probable_root_cause: str
    confidence_score: float
    summary: str
