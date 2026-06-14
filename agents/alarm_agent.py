from datetime import datetime

from agents.base_agent import BaseAgent

# pyrefly: ignore [missing-import]
from models.alarm import AlarmRecord

class AlarmIngestionAgent(BaseAgent):

    async def run(self, alarm_json: dict) -> AlarmRecord:

        return AlarmRecord(
            alarm_id=alarm_json["alarm_id"],
            device_name=alarm_json["device_name"],
            device_type=alarm_json["device_type"],
            severity=alarm_json["severity"],
            event_type=alarm_json["event_type"],
            source_ip=alarm_json["source_ip"],
            timestamp=datetime.fromisoformat(
                alarm_json["timestamp"]
            ),
            description=alarm_json["description"]
        )