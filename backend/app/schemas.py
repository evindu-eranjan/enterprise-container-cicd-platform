from typing import Literal
from pydantic import BaseModel, Field


class Ticket(BaseModel):
    title: str = Field(min_length=3, max_length=150)
    description: str = Field(min_length=3, max_length=2000)
    department: str = Field(min_length=1, max_length=100)

    priority: Literal[
        "Low", "Medium", "High", "Critical"
    ] = "Medium"

    status: Literal[
        "Open", "In Progress", "Resolved", "Closed"
    ] = "Open"

    assigned_to: str = Field(
        default="Unassigned", max_length=100
    )
