from pydantic import BaseModel


class IncidentSummary(BaseModel):

    incident_summary: str

    impact_analysis: str

    executive_report: str