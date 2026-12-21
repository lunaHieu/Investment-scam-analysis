"""A managed release's permission epoch is checked around every retrieval."""
from .ports import KnowledgeUnavailableError
class ManagedKnowledgeRetriever:
    def __init__(self,retriever,ticket,release='kn-uts-vlc-v1',*,allow_unmanaged=False):
        self.retriever,self.ticket,self.release,self.allow_unmanaged=retriever,ticket,release,allow_unmanaged
    def ready(self):
        ticket=self.ticket(self.release)
        return {'ready':ticket is not None and (ticket.get('policy')!='UNMANAGED' or self.allow_unmanaged)}
    def search(self,question,as_of,**kw):
        try:before=self.ticket(self.release)
        except Exception:raise KnowledgeUnavailableError('Reference permission unavailable') from None
        if before is None or (before.get('policy')=='UNMANAGED' and not self.allow_unmanaged):raise KnowledgeUnavailableError('Reference release unavailable')
        result=self.retriever.search(question,as_of,**kw)
        try:after=self.ticket(self.release)
        except Exception:raise KnowledgeUnavailableError('Reference permission unavailable') from None
        if before!=after or result.release!=self.release:raise KnowledgeUnavailableError('Reference rights changed')
        if before.get('policy')=='UNMANAGED':return result
        licensed={d['id']:d['text'] for d in before['documents'] or ()}
        if any(c.chunk_id not in licensed or c.summary not in licensed[c.chunk_id] for c in result.citations):raise KnowledgeUnavailableError('Unlicensed reference')
        return result
