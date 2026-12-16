"""Local URL structure observations. No network, PSL or brand inference."""
from dataclasses import dataclass
from ipaddress import ip_address
from urllib.parse import unquote, urlsplit

from .normalization import NormalizedInput


@dataclass(frozen=True)
class UrlObservation:
    source_id: str
    start: int
    end: int
    matched_text: str
    scheme: str
    host: str
    ascii_host: str
    is_ip: bool
    label_count: int
    host_suffix_label: str | None
    registrable_domain: None = None
    reference_status: str = "UNAVAILABLE"
    redirect_status: str = "NOT_REQUESTED"


def observe_urls(normalized: NormalizedInput) -> tuple[UrlObservation, ...]:
    sources = {source.source_id: source for source in normalized.sources}
    observations = []
    for occurrence in normalized.urls:
        source = sources[occurrence.source_id]
        raw = source.content[occurrence.start:occurrence.end]
        if raw != occurrence.value:
            raise ValueError("URL locator does not match its source")
        parsed = urlsplit(raw)
        host = unquote(parsed.hostname or "", errors="strict").lower()
        try:
            ip_address(host)
            is_ip = True
        except ValueError:
            is_ip = False
        ascii_host = host if is_ip else host.encode("idna").decode("ascii")
        labels = ascii_host.rstrip(".").split(".")
        observations.append(UrlObservation(
            source.source_id, occurrence.start, occurrence.end, raw, parsed.scheme.lower(),
            host, ascii_host, is_ip, 0 if is_ip else len(labels),
            labels[-1] if not is_ip and len(labels) > 1 else None,
        ))
    return tuple(observations)
