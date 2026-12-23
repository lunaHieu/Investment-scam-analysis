"""Load purpose-limited, hash-locked open-reference projections for offline review."""
from dataclasses import dataclass
from hashlib import sha256
import json
from pathlib import Path


@dataclass(frozen=True)
class PermittedReferences:
    version: str
    suffixes: tuple[str, ...]
    entity_json: str
    license_ids: tuple[str, ...]

    @property
    def entity(self):
        return json.loads(self.entity_json)


def load_permitted_references(folder: Path) -> PermittedReferences:
    folder=folder.resolve()
    manifest_raw=(folder/"manifest.json").read_bytes()
    manifest=json.loads(manifest_raw)
    expected={"public_suffix_subset.dat":("PUBLIC_SUFFIX","MPL-2.0"),
              "gleif_entity.json":("ENTITY_IDENTITY","CC0-1.0")}
    rows={r["path"]:r for r in manifest["files"]}
    if len(rows)!=len(manifest["files"]) or set(rows)!=set(expected):
        raise ValueError("Unexpected reference projection")
    content={}
    for name,(scope,rights) in expected.items():
        row=rows[name]
        path=(folder/name).resolve()
        if path.parent!=folder or (row["scope"],row["rights"])!=(scope,rights):
            raise ValueError("Reference purpose or rights mismatch")
        raw=path.read_bytes()
        if sha256(raw).hexdigest()!=row["sha256"]:
            raise ValueError("Reference integrity mismatch")
        content[name]=raw
    entity=json.loads(content["gleif_entity.json"])
    if entity.get("scope")!="ENTITY_IDENTITY" or entity.get("rights")!="CC0-1.0":
        raise ValueError("Entity projection cannot become a financial authorization")
    if any(k in entity for k in ("authorized","denies_collection","authorizes_collection","recipient")):
        raise ValueError("Unexpected financial assertion in identity data")
    suffixes=tuple(line for line in content["public_suffix_subset.dat"].decode("utf8").splitlines()
                   if line and not line.startswith("//"))
    return PermittedReferences(sha256(manifest_raw).hexdigest(),suffixes,json.dumps(entity),tuple(r[1] for r in expected.values()))
