"""Design-catalog integrity checks. Activation requires a separately reviewed release."""
import re


def validate_rule_catalog(catalog: dict, registry: dict) -> None:
    """Reject unsafe activation, untraceable sources and broken evidence references."""
    if catalog.get('release_status') != 'DESIGN_ONLY' or catalog.get('activation_ready') is not False:
        raise ValueError('This loader supports design-only catalogs, not runtime activation')
    if catalog.get('source_registry_version') != registry.get('registry_version'):
        raise ValueError('Source registry version mismatch')
    sources = {}
    for source in registry['sources']:
        sid = source['source_id']
        if sid in sources:
            raise ValueError('Duplicate source ID')
        sources[sid] = source
    groups = {
        'detection_rules': (r'(?:FIN|URL)_R\d{2}', {'CANDIDATE_SIGNAL', 'SUPPORT_ONLY'}),
        'context_rules': (r'CTX_R\d{2}', {'GAP_FILLING_ONLY'}),
        'observation_rules': (r'OBS_R\d{2}', {'OBSERVATION_ONLY'}),
        'relation_rules': (r'REL_R\d{2}', {'RELATION_ONLY'}),
    }
    ids = set()
    for group, (pattern, roles) in groups.items():
        rules = catalog[group]
        if not isinstance(rules, list) or not rules:
            raise ValueError('A definition group cannot be empty')
        for rule in rules:
            rid = rule['rule_id']
            if re.fullmatch(pattern, rid) is None or rid in ids:
                raise ValueError('Invalid or duplicate rule ID')
            ids.add(rid)
            if (rule.get('enabled') is not False or rule.get('policy_eligible') is not False
                or rule.get('maturity') != 'DEFINITION_ONLY'):
                raise ValueError('Unevaluated definitions cannot be enabled or score-eligible')
            if rule.get('policy_role') not in roles:
                raise ValueError('Definition role does not match its group')
            if group == 'detection_rules':
                if rule.get('severity') not in {'MEDIUM', 'HIGH'}:
                    raise ValueError('Invalid design severity')
                if rule['policy_role'] == 'SUPPORT_ONLY' and rule['severity'] == 'HIGH':
                    raise ValueError('Support-only observations cannot bypass uncertainty policy')
            elif 'severity' in rule:
                raise ValueError('Observation/relation/question definitions cannot carry decision severity')
            evaluation = rule['evaluation']
            metrics = ('precision', 'recall', 'false_positive_rate', 'support', 'prevalence')
            if (evaluation.get('status') != 'NOT_EVALUATED'
                or any(k not in evaluation or evaluation[k] is not None for k in metrics)):
                raise ValueError('A design release cannot report unmeasured evaluation results')
            if not rule.get('required_slots') or not rule.get('rule_card'):
                raise ValueError('Missing evidence requirements or rule card')
            if not rule.get('source_refs'):
                raise ValueError('Definitions require traceable source references')
            for sid in rule['source_refs']:
                source = sources.get(sid)
                if (source is None or source.get('evidence_eligible') is not True
                    or source.get('read_status') not in {'READ', 'ABSTRACT_READ'}):
                    raise ValueError('Unknown or unread source cannot support a definition')
    observations = {r['rule_id'] for g in ('detection_rules', 'observation_rules') for r in catalog[g]}
    reusable = observations | {r['rule_id'] for r in catalog['relation_rules']}
    for rule in catalog['relation_rules']:
        required = rule['requires_observations']
        if not required or not set(required) <= observations:
            raise ValueError('Relations must refer to known observations, not questions or other relations')
        if type(rule['requires_temporal_order']) is not bool:
            raise ValueError('Temporal requirement must be an explicit boolean')
    for rule in catalog['context_rules']:
        if (not set(rule['reuse_fact_from']) <= reusable
            or rule.get('question_mode') != 'ASK_MISSING_SLOTS'
            or rule.get('requires_new_fact_for_delta') is not True):
            raise ValueError('Questions must reuse traceable facts and ask only missing slots')
