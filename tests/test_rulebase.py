import json
from importlib.resources import files


def test_catalog_is_complete_but_does_not_claim_ready_detectors():
    data=json.loads(files('eng01.rulebase').joinpath('catalog.json').read_text(encoding='utf-8'))
    rules=data['detection_rules']
    expected={f'FIN_R{i:02}' for i in range(1,6)} | {f'URL_R{i:02}' for i in range(1,5)}
    assert {r['rule_id'] for r in rules}==expected
    assert len(rules)==len(expected)
    assert all(r['maturity']=='DEFINITION_ONLY' and not r['enabled'] for r in rules)
    assert all(r['required_context'] and r['false_positive_guards'] and r['source_refs'] for r in rules)
    assert {r['rule_id'] for r in data['context_rules']}=={f'CTX_R{i:02}' for i in range(1,8)}
    assert data['context_rules'][4]['delta_without_official_verification']==0
