from typing import Any
from langchain_core.tools import StructuredTool
from geoagent.api.client import AsyncClient
from geoagent.api.schemas.eonet import EventQuery, EventCollection


async def fetch_events(**kwargs: dict[str, Any]) -> dict[str, Any]:
    query = EventQuery.model_validate(kwargs)

    async with AsyncClient() as client:
        events: EventCollection = await client.events(query)

    return events.model_dump(mode="json")


get_eonet_events = StructuredTool.from_function(
    name="get_eonet_events",
    description="""
    Retrieve natural events from NASA EONET.
    Use this tool to search events by category, status,
    time period, and other supported EONET filters.
    """,
    coroutine=fetch_events,
    args_schema=EventQuery,
)
