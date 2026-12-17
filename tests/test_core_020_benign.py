"""Locked synthetic benign assumptions, evaluated against rule-specific criteria."""
from hashlib import sha256
import json
import shutil

import pytest
from scripts.evaluate_core_020_benign import locked,assess,configuration,build_case,REFERENCES
from eng01.domain import evaluate_extensions
from eng01.infrastructure.permitted_references import load_permitted_references

ROWS,GOLD=locked("challenge")


@pytest.mark.parametrize("row",ROWS,ids=lambda row:row["id"])
def test_locked_benign_and_risk_controls(row):
    result=assess(row,GOLD["cases"][row["id"]])
    assert not result["deviations"],result["deviations"]


@pytest.mark.parametrize("rid",["B35","B36"])
def test_wildcard_and_exception_reference_is_actually_used(rid):
    row=next(x for x in ROWS if x["id"]==rid)
    signals,_=evaluate_extensions(build_case(row),config=configuration(row))
    assert next(s for s in signals if s.rule_id=="URL_R01").state=="EXCLUDED"


def test_identity_snapshot_never_grants_collection_authority():
    bundle=load_permitted_references(REFERENCES)
    assert bundle.entity["scope"]=="ENTITY_IDENTITY"
    assert not any(k in bundle.entity for k in ("authorizes_collection","denies_collection","authorized"))
    assert "MPL-2.0" in bundle.license_ids and "CC0-1.0" in bundle.license_ids


def test_reference_tampering_fails_integrity(tmp_path):
    destination=tmp_path/"refs"
    shutil.copytree(REFERENCES,destination)
    (destination/"gleif_entity.json").write_text("{}",encoding="utf8")
    with pytest.raises(ValueError,match="integrity"):
        load_permitted_references(destination)
