from pydantic import BaseModel, HttpUrl, ConfigDict, Field
from pydantic.alias_generators import to_camel
from datetime import datetime, date
from geojson_pydantic import Point, Polygon, LineString, Feature, FeatureCollection
from typing import Union, Optional
from enum import StrEnum

type Geometry = Union[Point, Polygon, LineString]


class Category(BaseModel):
    id: str
    title: str


class Source(BaseModel):
    id: str
    url: HttpUrl


class EventProperties(BaseModel):
    model_config = ConfigDict(alias_generator=to_camel, validate_by_name=True)

    id: str
    title: str
    description: Optional[str] = None
    link: HttpUrl
    closed: Optional[datetime] = None
    date: datetime
    geometry_dates: Optional[list[datetime]] = None
    magnitude_value: Optional[float] = None
    magnitude_unit: Optional[str] = None
    categories: list[Category]
    sources: list[Source]

    @property
    def is_open(self) -> bool:
        return self.closed is None


type EventFeature = Feature[Geometry, EventProperties]


class EventCollection(FeatureCollection[EventFeature]):
    model_config = ConfigDict(extra="allow")


class Status(StrEnum):
    OPEN = "open"
    CLOSED = "closed"
    ALL = "all"


class EventQuery(BaseModel):
    model_config = ConfigDict(extra="forbid")

    source: Optional[list[str]] = None
    category: Optional[list[str]] = None
    status: Optional[Status] = None
    limit: Optional[int] = None
    days: Optional[int] = None
    start: Optional[date] = None
    end: Optional[date] = None
    mag_id: Optional[str] = None
    mag_min: Optional[float] = None
    mag_max: Optional[float] = None
    bbox: Optional[list[float]] = Field(
        default=None,
        min_length=4,
        max_length=4,
        description="""Bounding box coordinates in EONET order:
            [min_longitude, max_latitude,
            max_longitude, min_latitude]""",
    )

    @property
    def params(self) -> dict[str, str]:
        p: dict[str, str] = {}

        if self.source:
            p["source"] = ",".join(self.source)
        if self.category:
            p["category"] = ",".join(self.category)
        if self.status:
            p["status"] = self.status.value
        if self.limit is not None:
            p["limit"] = str(self.limit)
        if self.days is not None:
            p["days"] = str(self.days)
        if self.start:
            p["start"] = self.start.isoformat()
        if self.end:
            p["end"] = self.end.isoformat()
        if self.mag_id:
            p["magID"] = self.mag_id
        if self.mag_min is not None:
            p["magMin"] = str(self.mag_min)
        if self.mag_max is not None:
            p["magMax"] = str(self.mag_max)
        if self.bbox:
            p["bbox"] = ",".join(str(v) for v in self.bbox)

        return p
