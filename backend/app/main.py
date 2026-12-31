import logging
from uuid import uuid4
from datetime import datetime, timezone

from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.responses import JSONResponse
from botocore.exceptions import BotoCoreError, ClientError

from app.database import get_table
from app.schemas import Ticket

app = FastAPI(
    title="Enterprise IT Support Platform",
    version="1.0.0"
)

logger = logging.getLogger(__name__)


def timestamp():
    return datetime.now(timezone.utc).isoformat()


@app.exception_handler(ClientError)
@app.exception_handler(BotoCoreError)
async def database_error(request: Request, exc: Exception):
    logger.error("Database operation failed: %s", type(exc).__name__)

    return JSONResponse(
        status_code=503,
        content={"detail": "Database unavailable"}
    )


@app.get("/")
def home():
    return {
        "application": "Enterprise IT Support Platform",
        "version": "1.0.0",
        "status": "running"
    }


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.get("/ready")
def readiness():
    get_table().scan(Select="COUNT", Limit=1)

    return {
        "status": "ready",
        "database": "connected"
    }


@app.post("/tickets", status_code=201)
def create_ticket(ticket: Ticket):
    item = ticket.model_dump()

    item["ticket_id"] = str(uuid4())
    item["created_at"] = timestamp()
    item["updated_at"] = item["created_at"]

    get_table().put_item(
        Item=item,
        ConditionExpression="attribute_not_exists(ticket_id)"
    )

    return item


@app.get("/tickets")
def get_tickets():
    table = get_table()

    response = table.scan()
    items = response["Items"]

    while "LastEvaluatedKey" in response:
        response = table.scan(
            ExclusiveStartKey=response["LastEvaluatedKey"]
        )
        items.extend(response["Items"])

    return items


@app.get("/tickets/{ticket_id}")
def get_ticket(ticket_id: str):
    response = get_table().get_item(
        Key={"ticket_id": ticket_id}
    )

    if "Item" not in response:
        raise HTTPException(
            status_code=404,
            detail="Ticket not found"
        )

    return response["Item"]


@app.put("/tickets/{ticket_id}")
def update_ticket(ticket_id: str, ticket: Ticket):
    fields = ticket.model_dump()
    fields["updated_at"] = timestamp()

    names = {f"#{k}": k for k in fields}
    values = {f":{k}": v for k, v in fields.items()}

    expression = "SET " + ", ".join(
        f"#{k} = :{k}" for k in fields
    )

    try:
        response = get_table().update_item(
            Key={"ticket_id": ticket_id},
            UpdateExpression=expression,
            ExpressionAttributeNames=names,
            ExpressionAttributeValues=values,
            ConditionExpression="attribute_exists(ticket_id)",
            ReturnValues="ALL_NEW"
        )

        return response["Attributes"]

    except ClientError as exc:
        if exc.response["Error"]["Code"] == "ConditionalCheckFailedException":
            raise HTTPException(
                status_code=404,
                detail="Ticket not found"
            )
        raise


@app.delete("/tickets/{ticket_id}", status_code=204)
def delete_ticket(ticket_id: str):
    try:
        get_table().delete_item(
            Key={"ticket_id": ticket_id},
            ConditionExpression="attribute_exists(ticket_id)"
        )

    except ClientError as exc:
        if exc.response["Error"]["Code"] == "ConditionalCheckFailedException":
            raise HTTPException(
                status_code=404,
                detail="Ticket not found"
            )
        raise

    return Response(status_code=204)


# Local frontend testing
from pathlib import Path
from fastapi.staticfiles import StaticFiles

frontend_path = Path(__file__).resolve().parents[2] / "frontend"

if frontend_path.is_dir():
    app.mount(
        "/ui",
        StaticFiles(directory=str(frontend_path), html=True),
        name="frontend"
    )
