from pydantic import BaseModel


class RemediationPlan(BaseModel):

    actions: list[str]

    cli_commands: list[str]

    validation_checks: list[str]

    rollback_steps: list[str]