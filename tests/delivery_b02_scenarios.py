"""Frozen C01-C10 input construction, no expected values inferred from execution."""
import json
from pathlib import Path
from tests.test_core_020_extensions import make, reference
from tests.test_delivery_b02 import release, mock
from eng01.application import scenario_profile_sha256

SCENARIOS=json.loads((Path(__file__).parent/"fixtures/delivery_b02/scenarios.json").read_text(encoding="utf8"))


def scenario(code,kind="positive",owner="owner"):
    texts=SCENARIOS[code]["texts"]
    if kind=="exclusion":texts=["Ví dụ minh họa: "+t for t in texts]
    if kind=="missing":texts=["Gói A, yêu cầu P01. Chưa có nội dung lời mời."]
    case=make(texts)
    extension_json=json.dumps({"references":[reference()]}) if code=="C10" else "{}"
    r=release()
    pin=r.components[0].model_copy(update={"sha256":scenario_profile_sha256(extension_json)})
    r=r.model_copy(update={"components":(pin,)})
    kw={"release":r,"extension_json":extension_json}
    if code in ("C06","C09"):
        data=json.loads(mock(owner_id=owner))
        if code=="C06":
            # Isolate recipient replacement from independent C09 watchlist matching.
            for ref in data["references"]:
                ref["recipient"]="BANKX:OTHER"
        kw.update(transaction_json=json.dumps(data),transaction_links=(("m0","Q"),))
    return case,kw
