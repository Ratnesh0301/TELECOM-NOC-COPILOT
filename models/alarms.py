from pydantic import BaseModel
from datetime import datetime

class AlarmRecord(BaseModel):
    alarm_id: str
    device_name: str
    device_type: str
    severity: str
    event_type: str
    source_ip: str
    timestamp: datetime
    description: str