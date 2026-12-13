"""Case input DTOs: declared evidence, never verified facts or risk scores."""
import re
from datetime import date, datetime
from decimal import Decimal
from typing import Annotated, Literal, Self

from pydantic import AwareDatetime, Field, field_validator, model_validator

from .schemas import Contract
from .source import Source

_ID_PATTERN = r"^[A-Za-z0-9][A-Za-z0-9_.:-]*$"
CaseId = Annotated[str, Field(min_length=1, max_length=160, pattern=_ID_PATTERN)]


class CaseTime(Contract):
    precision: Literal["UNKNOWN", "DATE", "INSTANT"] = "UNKNOWN"
    on_date: date | None = None
    at: AwareDatetime | None = None

    @field_validator("on_date", "at", mode="before")
    @classmethod
    def explicit_time_input(cls, value, info):
        if value is None:
            return value
        if info.field_name == "on_date":
            if isinstance(value, str) and re.fullmatch(r"\d{4}-\d{2}-\d{2}", value) is None:
                raise ValueError("A DATE value must contain only YYYY-MM-DD")
            valid = isinstance(value, str) or type(value) is date
        else:
            if isinstance(value, str):
                if re.search(r"(?:Z|[+-]\d{2}:\d{2})\Z", value) is None:
                    raise ValueError("Use Z or a whole-minute +/-HH:MM timezone offset")
                return datetime.fromisoformat(value)
            valid = isinstance(value, (str, datetime))
        if not valid:
            raise ValueError("Use an explicit date or timezone-aware datetime, not an epoch")
        return value

    @field_validator("at")
    @classmethod
    def serializable_offset(cls, value: datetime | None) -> datetime | None:
        if value is not None:
            offset = value.utcoffset()
            if offset is not None and offset.total_seconds() % 60 != 0:
                raise ValueError("Timezone offsets must use whole minutes to preserve JSON instants")
        return value

    @model_validator(mode="after")
    def consistent_precision(self) -> Self:
        if self.precision == "UNKNOWN":
            valid = self.on_date is None and self.at is None
        elif self.precision == "DATE":
            valid = self.on_date is not None and self.at is None
        else:
            valid = self.at is not None and self.on_date is None
        if not valid:
            raise ValueError("Time value must agree with its declared precision")
        return self


class CaseSource(Contract):
    source: Source
    provenance: Literal["USER_PROVIDED", "USER_REPORTED", "REFERENCE", "SIMULATED"]

    @model_validator(mode="after")
    def valid_case_source_id(self) -> Self:
        if len(self.source.source_id) > 160 or re.fullmatch(_ID_PATTERN, self.source.source_id) is None:
            raise ValueError("Invalid analysis-local source ID")
        return self


class CaseMessage(Contract):
    message_id: CaseId
    source_id: CaseId
    speaker: Annotated[str, Field(min_length=1, max_length=160)] | None = None
    occurred: CaseTime = Field(default_factory=CaseTime)

    @field_validator("speaker")
    @classmethod
    def nonblank_speaker(cls, value: str | None) -> str | None:
        if value is not None and not value.strip():
            raise ValueError("Speaker must be nonblank when supplied")
        return value


class CaseEvent(Contract):
    event_id: CaseId
    kind: Literal[
        "INVESTMENT_CLAIM", "DEPOSIT_REQUESTED", "DEPOSIT_REPORTED",
        "WITHDRAWAL_REQUESTED", "WITHDRAWAL_BLOCKED_REPORTED", "ADDITIONAL_FEE_REQUIRED",
    ]
    source_ids: Annotated[tuple[CaseId, ...], Field(min_length=1, max_length=16)]
    provenance: Literal["USER_REPORTED", "SIMULATED"] = "USER_REPORTED"
    occurred: CaseTime = Field(default_factory=CaseTime)
    amount: Annotated[Decimal, Field(gt=0, max_digits=24, decimal_places=8, allow_inf_nan=False)] | None = None
    currency: Annotated[str, Field(pattern=r"^[A-Z][A-Z0-9]{2,9}$")] | None = None

    @model_validator(mode="after")
    def consistent_event(self) -> Self:
        if len(set(self.source_ids)) != len(self.source_ids):
            raise ValueError("Event source IDs must be distinct")
        if (self.amount is None) != (self.currency is None):
            raise ValueError("Amount and currency must both be supplied or absent")
        return self


class CaseWebSnapshot(Contract):
    snapshot_id: CaseId
    text_source_id: CaseId
    url_source_id: CaseId | None = None


class CaseInput(Contract):
    schema_version: Literal["case-input-0.1.0"] = "case-input-0.1.0"
    case_id: CaseId
    revision: Annotated[int, Field(ge=1, strict=True)] = 1
    sources: Annotated[tuple[CaseSource, ...], Field(min_length=1, max_length=64)]
    messages: Annotated[tuple[CaseMessage, ...], Field(max_length=50)] = ()
    events: Annotated[tuple[CaseEvent, ...], Field(max_length=50)] = ()
    web_snapshots: Annotated[tuple[CaseWebSnapshot, ...], Field(max_length=10)] = ()

    @property
    def has_simulated_data(self) -> bool:
        return any(s.provenance == "SIMULATED" for s in self.sources) or any(
            event.provenance == "SIMULATED" for event in self.events
        )

    @model_validator(mode="after")
    def consistent_graph(self) -> Self:
        sources = {item.source.source_id: item for item in self.sources}
        if len(sources) != len(self.sources):
            raise ValueError("Source IDs must be unique within the case snapshot")
        if any(item.provenance == "REFERENCE" for item in self.sources):
            raise ValueError("Reference evidence must come from the knowledge service, not case input")
        if sum(len(item.source.content) for item in self.sources if item.source.kind == "TEXT") > 10000:
            raise ValueError("Total original TEXT exceeds 10000 code points")
        if sum(item.source.kind == "URL" for item in self.sources) > 16:
            raise ValueError("Case input supports at most 16 URL sources")
        node_ids = ([m.message_id for m in self.messages] + [e.event_id for e in self.events]
                    + [s.snapshot_id for s in self.web_snapshots])
        if len(set(node_ids)) != len(node_ids):
            raise ValueError("Message, event and snapshot node IDs must be distinct")

        def require_source(source_id: str, kind: str | None = None) -> CaseSource:
            item = sources.get(source_id)
            if item is None:
                raise ValueError("A node references a missing source")
            if kind is not None and item.source.kind != kind:
                raise ValueError("Referenced source kind does not match the node")
            return item

        for message in self.messages:
            require_source(message.source_id, "TEXT")
        for event in self.events:
            evidence = [require_source(source_id) for source_id in event.source_ids]
            if event.provenance != "SIMULATED" and any(s.provenance == "SIMULATED" for s in evidence):
                raise ValueError("An event based on simulated evidence must remain SIMULATED")
        for snapshot in self.web_snapshots:
            require_source(snapshot.text_source_id, "TEXT")
            if snapshot.url_source_id is not None:
                require_source(snapshot.url_source_id, "URL")
        return self
