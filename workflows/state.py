from typing import TypedDict
from models.alarms import AlarmRecord
from models.log_analysis import LogAnalysisResult

class NOCState(TypedDict):
    alarms: AlarmRecord
    logs: list[str]
    log_analysis: LogAnalysisResult