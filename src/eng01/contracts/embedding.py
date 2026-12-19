"""Internal embedding/index lineage. No release activation authority."""
from datetime import date
from hashlib import sha256
import json,math
from typing import Annotated,Literal
from pydantic import Field,StrictFloat,model_validator
from .schemas import Contract

Text=Annotated[str,Field(min_length=1,max_length=20000)]
Hash=Annotated[str,Field(pattern=r"^[a-f0-9]{64}$")]

def canonical(value):
    return json.dumps(value,sort_keys=True,ensure_ascii=False,separators=(",",":"),allow_nan=False)

def digest(value):
    return sha256(canonical(value).encode()).hexdigest()

class EmbeddingProfile(Contract):
    schema_version:Literal["embedding.1"]="embedding.1"
    provider:Literal["LOCAL","GEMINI"]
    model:Text
    revision:Text
    tokenizer_revision:Text
    dimension:Annotated[int,Field(strict=True,ge=1,le=4096)]
    pooling:Text
    dtype:Literal["float32"]="float32"
    normalization:Literal["L2"]="L2"
    document_prefix:str=""
    query_prefix:str=""
    max_document_tokens:Annotated[int,Field(strict=True,ge=1,le=8192)]=512
    max_query_tokens:Annotated[int,Field(strict=True,ge=1,le=8192)]=256
    preprocessing:Literal["NFC_NO_TRUNCATION_V1"]="NFC_NO_TRUNCATION_V1"
    run_namespace:Annotated[str,Field(pattern=r"^[a-z0-9_-]{0,100}$")]=""
    artifact_inventory_sha256:Hash|None=None

    def digest(self):return digest(self.model_dump(mode="json"))

class EmbeddingDocument(Contract):
    chunk_id:Text
    source_id:Text
    title:Text
    text:Text
    official_url:Annotated[str,Field(pattern=r"^https://",max_length=2048)]
    official_locator:Text
    rights_basis:Text
    checked_on:date
    effective_from:date
    effective_until:date|None=None
    corpus_release:Text
    text_kind:Literal["EDITORIAL_SUMMARY","OFFICIAL_EXCERPT"]
    origin:Literal["PUBLIC_KN"]="PUBLIC_KN"
    text_sha256:Hash|None=None

    @model_validator(mode="after")
    def valid_source(self):
        if any(not x.strip() for x in (self.rights_basis,self.official_locator,self.text,self.title)):
            raise ValueError("Empty source/rights/content")
        if self.effective_until and self.effective_until<=self.effective_from:
            raise ValueError("Invalid effect interval")
        actual=sha256(self.text.encode()).hexdigest()
        if self.text_sha256 is not None and self.text_sha256!=actual:
            raise ValueError("Content changed")
        object.__setattr__(self,"text_sha256",actual)
        return self

def validate_vector(values,profile):
    # Reject bool/string values before JSON/Pydantic coercion.
    if len(values)!=profile.dimension or any(type(v) not in (float,int) or not math.isfinite(v) for v in values):
        raise ValueError("Invalid vector dimension/value")
    norm=math.sqrt(math.fsum(v*v for v in values))
    if abs(norm-1)>0.0001:raise ValueError("Vector is not L2 normalized")
    return tuple(float(v) for v in values)

class EmbeddingQuery(Contract):
    schema_version:Literal["embedding-query.1"]="embedding-query.1"
    profile_sha256:Hash
    values:Annotated[tuple[StrictFloat,...],Field(min_length=1,max_length=4096)]

    @model_validator(mode="after")
    def unit_vector(self):
        if any(not math.isfinite(v) for v in self.values) or abs(math.sqrt(math.fsum(v*v for v in self.values))-1)>0.0001:
            raise ValueError("Invalid query vector")
        return self

    @classmethod
    def from_vector(cls,profile,values):
        return cls(profile_sha256=profile.digest(),values=validate_vector(values,profile))

    def validated_values(self,profile):
        # Validate raw values before serialization can coerce a forged model_copy.
        validate_vector(self.values,profile)
        query=type(self).model_validate(self.model_dump(mode="json"))
        if query.profile_sha256!=profile.digest():raise ValueError("Query embedding profile mismatch")
        return validate_vector(query.values,profile)


class VectorIndexBundle(Contract):
    schema_version:Literal["vector-index.1"]="vector-index.1"
    release_id:Annotated[str,Field(pattern=r"^[a-zA-Z0-9_-]{1,100}$")]
    profile:EmbeddingProfile
    profile_sha256:Hash
    documents:tuple[EmbeddingDocument,...]
    vectors:tuple[tuple[StrictFloat,...],...]
    corpus_sha256:Hash

    @model_validator(mode="after")
    def integrity(self):
        if (not self.documents or len(self.documents)!=len(self.vectors)
            or len({d.chunk_id for d in self.documents})!=len(self.documents)
            or len({d.corpus_release for d in self.documents})!=1):
            raise ValueError("Invalid index membership")
        if self.profile_sha256!=self.profile.digest():raise ValueError("Mixed profile")
        if self.corpus_sha256!=digest([d.model_dump(mode="json") for d in self.documents]):
            raise ValueError("Corpus changed")
        for vector in self.vectors:validate_vector(vector,self.profile)
        return self

    def digest(self):return digest(self.model_dump(mode="json"))
