"""Reject unsafe or untraceable catalogs before future detectors can use them."""
import json
from importlib.resources import files

import pytest

import eng01.rulebase as rulebase


def data():
    package = files('eng01.rulebase')
    catalog = json.loads(package.joinpath('catalog.json').read_text(encoding='utf-8'))
    sources = json.loads(package.joinpath('sources.json').read_text(encoding='utf-8'))
    return catalog, sources


def test_design_catalog_can_be_loaded_without_sharing_mutable_state():
    first = rulebase.load_rule_catalog()
    first['detection_rules'].clear()
    assert rulebase.load_rule_catalog()['detection_rules']


@pytest.mark.parametrize('mutation', ['enable', 'eligible', 'maturity', 'release'])
def test_configuration_cannot_activate_unevaluated_rules(mutation):
    catalog, sources = data()
    if mutation == 'release':
        catalog['release_status'] = 'ACTIVE'
    else:
        field, value = {'enable': ('enabled', True), 'eligible': ('policy_eligible', True),
                        'maturity': ('maturity', 'VALIDATED')}[mutation]
        catalog['detection_rules'][0][field] = value
    with pytest.raises(ValueError):
        rulebase.validate_rule_catalog(catalog, sources)


@pytest.mark.parametrize('group', ['detection_rules', 'context_rules', 'observation_rules', 'relation_rules'])
def test_duplicate_ids_are_rejected_in_every_definition_group(group):
    catalog, sources = data()
    catalog[group].append(dict(catalog[group][0]))
    with pytest.raises(ValueError):
        rulebase.validate_rule_catalog(catalog, sources)


@pytest.mark.parametrize('mutation', ['missing', 'unread', 'duplicate_source'])
def test_sources_must_be_known_read_and_unambiguous(mutation):
    catalog, sources = data()
    if mutation == 'missing':
        catalog['detection_rules'][0]['source_refs'] = ['DOES_NOT_EXIST']
    elif mutation == 'unread':
        catalog['detection_rules'][0]['source_refs'] = ['RB-S14']
    else:
        sources['sources'].append(dict(sources['sources'][0]))
    with pytest.raises(ValueError):
        rulebase.validate_rule_catalog(catalog, sources)


def test_support_only_url_feature_cannot_be_promoted_to_high_by_config():
    catalog, sources = data()
    next(r for r in catalog['detection_rules'] if r['rule_id'] == 'URL_R03')['severity'] = 'HIGH'
    with pytest.raises(ValueError):
        rulebase.validate_rule_catalog(catalog, sources)


@pytest.mark.parametrize('mutation', ['missing_observation', 'context_dependency', 'unknown_temporal_flag', 'missing_reuse'])
def test_relation_and_question_references_cannot_invent_evidence(mutation):
    catalog, sources = data()
    if mutation == 'missing_observation':
        catalog['relation_rules'][0]['requires_observations'].append('OBS_R99')
    elif mutation == 'context_dependency':
        catalog['relation_rules'][0]['requires_observations'].append('CTX_R01')
    elif mutation == 'unknown_temporal_flag':
        catalog['relation_rules'][0]['requires_temporal_order'] = 'true'
    else:
        catalog['context_rules'][0]['reuse_fact_from'] = ['FIN_R99']
    with pytest.raises(ValueError):
        rulebase.validate_rule_catalog(catalog, sources)


def test_design_release_cannot_report_unmeasured_precision():
    catalog, sources = data()
    catalog['detection_rules'][0]['evaluation']['precision'] = 1.0
    with pytest.raises(ValueError):
        rulebase.validate_rule_catalog(catalog, sources)
