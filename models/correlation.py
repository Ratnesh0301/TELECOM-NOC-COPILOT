from pydantic import BaseModel


class CorrelatedIncident(BaseModel):

    incident_group_id: str

    affected_devices: list[str]

    related_events: list[str]

    cascading_failure: bool

    correlation_summary: str