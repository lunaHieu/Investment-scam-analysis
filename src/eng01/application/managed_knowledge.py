"""A managed release's permission epoch is checked around every retrieval."""
from .ports import KnowledgeUnavailableError
class ManagedKnowledgeRetriever:
    def __init__(self,retriever,ticket,release='kn-uts-vlc-v1'):self.retriever,self.ticket,self.release=retriever,ticket,release
    def ready(self):return {'ready':self.ticket(self.release) is not None}
    def search(self,question,as_of,**kw):
        before=self.ticket(self.release)
        if before is None:raise KnowledgeUnavailableError('Reference release unavailable')
        result=self.retriever.search(question,as_of,**kw)
        after=self.ticket(self.release)
        if before!=after or result.release!=self.release:raise KnowledgeUnavailableError('Reference rights changed')
        licensed={d['id']:d['text'] for d in before['documents'] or ()}
        if any(c.chunk_id not in licensed or c.summary not in licensed[c.chunk_id] for c in result.citations):raise KnowledgeUnavailableError('Unlicensed reference')
        return result
