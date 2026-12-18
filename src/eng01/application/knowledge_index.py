"""Build immutable candidates through an encoder port; no I/O or activation."""
from hashlib import sha256
import json
from eng01.contracts import EmbeddingProfile,EmbeddingDocument,VectorIndexBundle,validate_vector

def build_vector_index(release_id,profile,documents,encoder):
    profile=EmbeddingProfile.model_validate(profile.model_dump(mode="json"))
    documents=tuple(EmbeddingDocument.model_validate(d.model_dump(mode="json"))
                    if isinstance(d,EmbeddingDocument) else (_ for _ in ()).throw(ValueError("Public KN documents only"))
                    for d in documents)
    if not documents or len({d.chunk_id for d in documents})!=len(documents):
        raise ValueError("Empty/duplicate corpus")
    if encoder.profile!=profile:raise ValueError("Encoder profile mismatch")
    vectors=tuple(validate_vector(v,profile) for v in encoder.encode_documents(documents))
    raw=json.dumps([d.model_dump(mode="json") for d in documents],sort_keys=True,
                   ensure_ascii=False,separators=(",",":"),allow_nan=False)
    return VectorIndexBundle(release_id=release_id,profile=profile,profile_sha256=profile.digest(),
        documents=documents,vectors=vectors,corpus_sha256=sha256(raw.encode()).hexdigest())
