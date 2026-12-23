"""Vector candidates on existing knowledge tables; no new production wiring/schema."""
from hashlib import sha256
from datetime import datetime,timezone
import json,math
from sqlalchemy import text
from eng01.contracts import VectorIndexBundle,EmbeddingDocument,EmbeddingQuery,validate_vector

def _json(value):return json.dumps(value,sort_keys=True,ensure_ascii=False,separators=(",",":"),allow_nan=False)

class PostgresVectorIndex:
    def __init__(self,engine):self.engine=engine

    def stage(self,bundle,*,prepared_by):
        bundle=VectorIndexBundle.model_validate(bundle.model_dump(mode="json"))
        if not isinstance(prepared_by,str) or not prepared_by.strip():raise ValueError("Preparer required")
        p=bundle.profile
        with self.engine.begin() as c:
            c.execute(text("""INSERT INTO knowledge_releases
                (kb_version,prepared_by,embedding_model,embedding_dimensions,embedding_version)
                VALUES(:v,:a,:m,:d,:h)"""),dict(v=bundle.release_id,a=prepared_by,m=p.model,d=p.dimension,h=p.digest()))
            for doc,vector in zip(bundle.documents,bundle.vectors,strict=True):
                identity=sha256(_json([bundle.release_id,doc.chunk_id]).encode()).hexdigest()
                rights=doc.model_dump(mode="json",exclude={"title","text"})
                c.execute(text("""INSERT INTO knowledge_base
                    (kb_id,source_id,title,content,embedding,kb_version,source_url,source_locator,
                     rights_record,retrieved_at,content_sha256,embedding_model,embedding_dimensions,embedding_version)
                    VALUES(:id,:s,:t,:content,CAST(:e AS vector),:v,:u,:l,:r,:at,:sha,:m,:d,:h)"""),
                    dict(id=identity,s=doc.source_id,t=doc.title,content=doc.text,e=_json(vector),
                         v=bundle.release_id,u=doc.official_url,l=doc.official_locator,r=_json(rights),
                         at=doc.checked_on.isoformat()+"T00:00:00+07:00",sha=doc.text_sha256,
                         m=p.model,d=p.dimension,h=p.digest()))

    def search(self,bundle,query_vector,*,as_of,allowed_sources,preview=False,timeout_ms=5000):
        """Caller must supply current server-owned source authorization each time.
        preview is an explicit offline tool facility, never public runtime fallback.
        """
        bundle=VectorIndexBundle.model_validate(bundle.model_dump(mode="json"))
        if not isinstance(query_vector,EmbeddingQuery):raise ValueError("Profile-bound query required")
        vector=query_vector.validated_values(bundle.profile)
        if not isinstance(allowed_sources,frozenset) or any(not isinstance(x,str) for x in allowed_sources):
            raise ValueError("Explicit trusted source policy required")
        if type(timeout_ms) is not int or not 1 <= timeout_ms <= 5000:
            raise ValueError("Invalid query timeout")
        p=bundle.profile
        with self.engine.begin() as c:
            c.execute(text("SELECT set_config('statement_timeout', :ms, true)"), {"ms":str(timeout_ms)})
            release=c.execute(text("""SELECT r.*,EXISTS(SELECT 1 FROM knowledge_active_release a
                 WHERE a.kb_version=r.kb_version) AS active FROM knowledge_releases r WHERE kb_version=:v"""),
                 {"v":bundle.release_id}).mappings().first()
            if not release:raise ValueError("Unknown index release")
            if (release["embedding_model"],release["embedding_dimensions"],release["embedding_version"])!=(p.model,p.dimension,p.digest()):
                raise ValueError("Index profile changed")
            if release.get('backend_state')=='REVOKED':return ()
            if release.get('rights_until') is not None and release['rights_until']<=datetime.now(timezone.utc):return ()
            if not preview and (release["status"]!="PUBLISHED" or not release["active"]):return ()
            rows=c.execute(text("""SELECT *,embedding::text AS vector_text,
                1-(embedding <=> CAST(:q AS vector)) AS cosine
                FROM knowledge_base WHERE kb_version=:v ORDER BY kb_id"""),
                {"v":bundle.release_id,"q":_json(vector)}).mappings().all()
        expected={d.chunk_id:(d,v) for d,v in zip(bundle.documents,bundle.vectors,strict=True)}
        if len(rows)!=len(expected):raise ValueError("Index membership changed")
        found=set();hits=[]
        for row in rows:
            metadata=json.loads(row["rights_record"])
            doc=EmbeddingDocument.model_validate({**metadata,"title":row["title"],"text":row["content"]})
            if doc.chunk_id not in expected or doc.chunk_id in found:raise ValueError("Unknown index document")
            found.add(doc.chunk_id)
            original,embedding=expected[doc.chunk_id]
            actual=validate_vector(json.loads(row["vector_text"]),p)
            if (doc!=original or row["source_id"]!=doc.source_id or row["source_url"]!=doc.official_url
                or row["source_locator"]!=doc.official_locator or row["content_sha256"]!=doc.text_sha256
                or (row["embedding_model"],row["embedding_dimensions"],row["embedding_version"])!=(p.model,p.dimension,p.digest())
                or any(abs(a-b)>0.000001 for a,b in zip(actual,embedding,strict=True))):
                raise ValueError("Index content/vector/provenance changed")
            if doc.source_id not in allowed_sources or doc.effective_from>as_of or (doc.effective_until and doc.effective_until<=as_of):
                continue
            if not math.isfinite(row["cosine"]):raise ValueError("Invalid cosine result")
            hits.append(dict(chunk_id=doc.chunk_id,cosine=float(row["cosine"]),document=doc))
        return tuple(sorted(hits,key=lambda h:(-h["cosine"],h["chunk_id"])))
