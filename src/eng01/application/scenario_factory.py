"""Trusted internal-only scenario composition; no runtime activation authority."""
from dataclasses import asdict, dataclass
from hashlib import sha256
from datetime import datetime
from decimal import Decimal, InvalidOperation
import json

from eng01.contracts import ProductReleaseManifest
from eng01.domain import ExtensionConfig, SCENARIO_RULE_IDS, scenario_policy_profile
from .core_scenario_session import ScenarioSession
from .core_routing import RoutingConfig
from .core_reference_agent import ReferenceContextAgent, REFERENCE_VERSION, reference_factory
from .core_context_agent import context_session
from .core_session_service import CoreSessionService, offline_session

VERSION = "scenario-runtime-1"


def _json(value):
    return json.dumps(value,sort_keys=True,ensure_ascii=False,separators=(",",":"),allow_nan=False)


def _read(text):
    if not isinstance(text,str):
        raise ValueError("JSON text required")
    def unique(pairs):
        result = {}
        for key,value in pairs:
            if key in result:
                raise ValueError("Duplicate JSON field")
            result[key] = value
        return result
    return json.loads(text, object_pairs_hook=unique,
                      parse_constant=lambda value: (_ for _ in ()).throw(ValueError("Nonfinite JSON")))


def _config(extension_json):
    if not isinstance(extension_json,str) or len(extension_json.encode()) > 64_000:
        raise ValueError("Bounded extension JSON required")
    raw = _read(extension_json)
    if not isinstance(raw,dict):
        raise ValueError("Scenario extension object required")
    if set(raw)-set(ExtensionConfig.__dataclass_fields__):
        raise ValueError("Unknown scenario configuration field")
    for key in ("version","url_version"):
        if key in raw and raw[key] is not None and (not isinstance(raw[key],str) or not raw[key]):
            raise ValueError("Configuration version must be explicit text")
    for key in ("suffixes","brand_hosts","shorteners","tlds","subdomain_brands","asked_fields"):
        if key not in raw:
            continue
        values=raw[key]
        if not isinstance(values,(list,tuple)):
            raise ValueError("Configuration collection required")
        if key in ("brand_hosts","asked_fields"):
            valid=all(isinstance(x,(list,tuple)) and len(x)==2 and
                      all(isinstance(y,str) and y for y in x) for x in values)
        else:
            valid=all(isinstance(x,str) and x for x in values)
        if not valid:
            raise ValueError("Malformed reference/field configuration")
    for name in ("suffixes","brand_hosts","shorteners","tlds","subdomain_brands","asked_fields"):
        if name in raw:
            raw[name] = tuple(tuple(x) if isinstance(x,list) else x for x in raw[name])
    if "references" in raw:
        if not isinstance(raw["references"],(list,tuple)) or any(
                not isinstance(r,dict) or r.get("provenance") != "SIMULATED" for r in raw["references"]):
            raise ValueError("Demo factory cannot install independent verification records")
        raw["references"] = tuple(raw["references"])
    return ExtensionConfig(**raw)


def scenario_profile_sha256(extension_json="{}"):
    config = _config(extension_json)
    return sha256(_json([VERSION,scenario_policy_profile(),asdict(config),
                         {"score_mode":"max","ml_enabled":False,"agent":REFERENCE_VERSION}]).encode()).hexdigest()


def make_scenario_session(case_id, owner_id, *, release: ProductReleaseManifest,
                          transaction_json=None, transaction_links=(), extension_json="{}",
                          knowledge=None):
    if not isinstance(case_id,str) or not case_id or not isinstance(owner_id,str) or not owner_id:
        raise ValueError("Case/owner identity required")
    release = ProductReleaseManifest.model_validate(release.model_dump(mode="json"))
    profile_hash = scenario_profile_sha256(extension_json)
    pins = [p for p in release.components if p.name == "rulebase_v03"]
    if (release.scope != "SOFTWARE_INTERNAL" or release.policy_version != "rb03-shadow-02"
            or len(pins) != 1 or
            (pins[0].version,pins[0].profile,pins[0].sha256) != (VERSION,"SCENARIO_DEMO",profile_hash)):
        raise ValueError("Unapproved scenario development scope/profile")
    if (not isinstance(transaction_links,(list,tuple)) or any(
            not isinstance(x,(list,tuple)) or len(x)!=2 or
            not all(isinstance(v,str) and 0<len(v)<=160 for v in x) for x in transaction_links)):
        raise ValueError("Malformed transaction links")
    if len({m for m,q in transaction_links}) != len(transaction_links):
        raise ValueError("Duplicate message binding")
    canonical = None
    mock_error = False
    if transaction_json is not None:
        if not isinstance(transaction_json,str) or len(transaction_json.encode()) > 500_000:
            raise ValueError("Bounded mock JSON required")
        data = _read(transaction_json)
        if not isinstance(data,dict):
            raise ValueError("Mock object required")
        if (data.get("provenance") != "SIMULATED" or data.get("case_id") != case_id
                or data.get("owner_id") != owner_id or not data.get("bundle_id")):
            raise ValueError("Mock case/owner/provenance binding mismatch")
        for collection in ("accounts","entries","requests"):
            if (not isinstance(data.get(collection),list) or
                    any(not isinstance(row,dict) or row.get("subject") != owner_id for row in data[collection])):
                raise ValueError("Cross-owner mock records")
        if any(not isinstance(q.get("id"),str) or not q["id"] for q in data["requests"]):
            raise ValueError("Mock request IDs required")
        ids = [q["id"] for q in data["requests"]]
        if len(ids) != len(set(ids)) or any(q not in ids for m,q in transaction_links):
            raise ValueError("Mock request binding mismatch")
        canonical = _json(data)
        # Ownership/JSON failures reject construction. Semantically unusable bank
        # data is isolated, so unrelated text evidence can still be assessed.
        try:
            for q in data["requests"]:
                if not all(isinstance(q.get(k),str) and q[k] for k in
                           ("target","recipient","currency","as_of")):
                    raise ValueError("Malformed request identity")
                if ":" not in q["recipient"] or datetime.fromisoformat(q["as_of"]).tzinfo is None:
                    raise ValueError("Malformed recipient/time")
                amount=Decimal(str(q.get("amount")))
                if isinstance(q.get("amount"),bool) or not amount.is_finite() or amount<=0:
                    raise ValueError("Invalid request amount")
            # Validate records actually consumed by T, without importing domain internals.
            # Runtime evaluation also isolates structural/semantic failures per bundle.
        except (TypeError,ValueError,InvalidOperation):
            mock_error=True
    elif transaction_links:
        raise ValueError("Links without a mock bundle")
    routing=RoutingConfig(ml_enabled=False,agent_version=REFERENCE_VERSION,
                          config_version="rb03-shadow-02-b02-"+release.review_digest()[:16])
    context = _json(dict(_bound_case_id=case_id,_bound_owner_id=owner_id,
                         _routing_config=asdict(routing),_mock_error=mock_error,
                         _receipt_hash_version=1, release_id=release.release_id,release_sha256=release.review_digest(),
                         profile_sha256=profile_hash,
                         mock_bundle_sha256=sha256(canonical.encode()).hexdigest() if canonical else None))
    session = ScenarioSession(case_id,owner_id,
        config=routing,
        extension_config=_config(extension_json), transaction_json=canonical,
        transaction_links=tuple(tuple(x) for x in transaction_links),score_mode="max",
        runtime_context_json=context)
    session.agent_port = ReferenceContextAgent(session,knowledge)
    return session


@dataclass(frozen=True)
class ScenarioMockBinding:
    case_id: str
    owner_id: str
    transaction_json: str
    transaction_links: tuple[tuple[str,str], ...]

    def __post_init__(self):
        object.__setattr__(self,"transaction_links",tuple(tuple(x) for x in self.transaction_links))


def scenario_service(store, *, release, knowledge=None, bindings=(), extension_json="{}",
                     compatible_factories=()):
    bindings = tuple(bindings)
    keys = [(b.case_id,b.owner_id) for b in bindings]
    if len(set(keys)) != len(keys):
        raise ValueError("Duplicate owner/case binding")
    def create(case_id,owner_id):
        binding = next((b for b in bindings if (b.case_id,b.owner_id)==(case_id,owner_id)),None)
        return make_scenario_session(case_id,owner_id,release=release,knowledge=knowledge,
            extension_json=extension_json,
            transaction_json=binding.transaction_json if binding else None,
            transaction_links=binding.transaction_links if binding else ())
    return CoreSessionService(store,create,compatible_factories=(
        *compatible_factories,reference_factory(knowledge),context_session,offline_session))
