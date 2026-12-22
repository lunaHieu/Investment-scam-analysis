"""Validate an inert ML handoff envelope without loading executable model data."""
import hashlib


def validate_handoff(metadata, artifact):
    if not isinstance(metadata,dict) or not isinstance(artifact,bytes):raise ValueError('Missing bundle')
    expected={'input_profile':'case-input-0.1.0','preprocessing':'vi-text-v1',
              'labels':{'0':'BENIGN','1':'SCAM'},'calibrator':'temperature-v1'}
    if any(metadata.get(k)!=v for k,v in expected.items()):raise ValueError('Incompatible handoff')
    if metadata.get('sha256')!=hashlib.sha256(artifact).hexdigest():raise ValueError('Artifact checksum mismatch')
    return {'status':'CONTRACT_ONLY','runtime_eligible':False,'quality':'NOT_EVALUATED'}
