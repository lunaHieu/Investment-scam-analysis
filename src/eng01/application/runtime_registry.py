"""Immutable process-local composition registry; it grants no production activation."""
from dataclasses import dataclass
from types import MappingProxyType
from eng01.contracts import ProductReleaseManifest,RuntimeDescriptor

@dataclass(frozen=True)
class RuntimeBinding:
    release: ProductReleaseManifest | RuntimeDescriptor
    components: object

class RuntimeRegistry:
    def __init__(self):self._bindings={}
    def register(self,release,components,*,approved=False):
        cls=RuntimeDescriptor if isinstance(release,RuntimeDescriptor) else ProductReleaseManifest
        release=cls.model_validate(release.model_dump(mode='json'))
        key=(release.scope,release.release_id)
        if key in self._bindings:raise ValueError('Duplicate runtime release')
        if set(components)-{p.name for p in release.components}:raise ValueError('Unpinned component')
        self._bindings[key]=(RuntimeBinding(release,MappingProxyType(dict(components))),approved is True)
    def resolve(self,profile,release_id,expected_digest=None):
        item=self._bindings.get((profile,release_id))
        if item is None or not item[1]:raise ValueError('Runtime profile not approved')
        binding=item[0]
        if expected_digest is not None and binding.release.review_digest()!=expected_digest:raise ValueError('Release digest mismatch')
        return binding
