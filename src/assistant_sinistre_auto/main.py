"""FastAPI application entry point."""

from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(
    title="Assistant Sinistre Auto",
    version="0.1.0",
    description="Car accident claims assistant (fictitious data only).",
)


class HealthResponse(BaseModel):
    """Liveness probe payload."""

    status: str


@app.get("/health", response_model=HealthResponse, tags=["system"])
def health() -> HealthResponse:
    """Return 200 if the API process is up. Does not check dependencies."""
    return HealthResponse(status="ok")
