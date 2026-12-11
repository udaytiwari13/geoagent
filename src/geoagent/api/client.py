import httpx
from typing import Optional, Final
from .schemas.eonet import EventCollection, EventQuery

BASE_URL: Final[str] = "https://eonet.gsfc.nasa.gov/api/v3"


class AsyncClient:
    def __init__(
        self, client: Optional[httpx.AsyncClient] = None, timout: float = 30.0
    ) -> None:
        self._client = client or httpx.AsyncClient(base_url=BASE_URL, timeout=timout)

    async def events(self, query: Optional[EventQuery] = None) -> EventCollection:
        params: dict[str, str] = query.params if query else {}
        response = await self._client.get("/events/geojson", params=params)
        response.raise_for_status()

        return EventCollection.model_validate(response.json())

    async def close(self):
        await self._client.aclose()

    async def __aenter__(self) -> AsyncClient:
        return self

    async def __aexit__(self, *_: object) -> None:
        await self.close()
