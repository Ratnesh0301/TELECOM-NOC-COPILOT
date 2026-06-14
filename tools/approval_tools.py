from models.approval import (
    ApprovalRequest
)


class HumanApprovalTool:

    def create_request(
        self,
        incident_id: str,
        plan: str
    ):

        return ApprovalRequest(
            incident_id=incident_id,
            remediation_plan=plan
        )

    def approve(
        self,
        request: ApprovalRequest
    ):

        request.approved = True

        return request