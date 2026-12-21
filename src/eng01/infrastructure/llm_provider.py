"""Pinned paid REST providers. No SDK retries, tools, redirects or payload logging."""
from dataclasses import dataclass,field
import json
from urllib.request import Request,build_opener,HTTPRedirectHandler
from urllib.error import HTTPError
from eng01.contracts import GenerationResponse,GroundedExplanationDraft
from eng01.agent import build_llm_prompt,draft_schema
class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,req,fp,code,msg,headers,newurl):
        return None

class LlmTransportFailure(RuntimeError):
    def __init__(self,code):
        self.public_code=code
        super().__init__(code)
def post_json(url,headers,body,timeout):
    if not 0<timeout<=3:raise ValueError("Bounded timeout required")
    request=Request(url,data=json.dumps(body,ensure_ascii=False).encode(),headers=headers,method="POST")
    try:
        with build_opener(NoRedirect()).open(request,timeout=timeout) as response:
            raw=response.read(131073)
            if len(raw)>131072:raise ValueError("Response too large")
            return json.loads(raw),dict(response.headers)
    except HTTPError as exc:
        code=f"HTTP_{exc.code}" if 400<=exc.code<=599 else "TRANSPORT_FAILURE"
        try:
            error=json.loads(exc.read(8192)).get('error',{})
            message=str(error.get('message','')).lower()
            for marker,label in (("responsejsonschema","SCHEMA"),("response_schema","SCHEMA"),
                ("json schema","SCHEMA"),("thinkinglevel","THINKING"),("thinking level","THINKING"),
                ("api key","KEY"),("billing","BILLING"),("quota","QUOTA")):
                if marker in message:
                    code+="_"+label;break
        except Exception:pass
        raise LlmTransportFailure(code) from None
    except Exception:
        raise LlmTransportFailure("TRANSPORT_FAILURE") from None
_MODELS={"GEMINI":("gemini-3.5-flash-lite",3300),"OPENAI":("gpt-5.4-mini-2026-03-17",7200)}

def _gemini_wire_schema(request):
    """Only wording choices go on the wire; the server owns claim/support IDs."""
    return {'type':'object','properties':{
        c.claim_id:{'type':'string','enum':[v for v,_ in c.variants]} for c in request.claims},
        'required':[c.claim_id for c in request.claims],'additionalProperties':False}

def _unique_object(pairs):
    value=dict(pairs)
    if len(value)!=len(pairs):raise ValueError('Duplicate selection key')
    return value

def _gemini_draft(text,request):
    selection=json.loads(text,object_pairs_hook=_unique_object)
    if not isinstance(selection,dict) or set(selection)!={c.claim_id for c in request.claims}:
        raise ValueError('All required choices must be explicitly returned')
    sections={}
    for c in request.claims:
        variant=selection[c.claim_id]
        if not isinstance(variant,str) or variant not in dict(c.variants):raise ValueError('Unapproved choice')
        sections.setdefault(c.section,[]).append({'claim_id':c.claim_id,'variant_id':variant,'support_ids':c.support_ids})
    return GroundedExplanationDraft.model_validate({'sections':[
        {'section':section,'claims':claims} for section,claims in sections.items()]})

@dataclass(frozen=True)
class RestLanguageModelProvider:
    provider:str
    api_key:str=field(repr=False)
    paid_confirmed:bool=False
    transport:object=field(default=post_json,repr=False,compare=False)
    def __post_init__(self):
        if self.provider not in _MODELS or not self.api_key or not self.paid_confirmed:
            raise ValueError("Approved model, key and paid account confirmation required")
    @property
    def model(self):return _MODELS[self.provider][0]
    @property
    def reserve_microusd(self):return _MODELS[self.provider][1]
    def payload(self,request):
        prompt=build_llm_prompt(request);schema=draft_schema()
        if self.provider=="GEMINI":
            return {"contents":[{"role":"user","parts":[{"text":prompt}]}],
                "generationConfig":{"responseMimeType":"application/json","responseJsonSchema":_gemini_wire_schema(request),
                "maxOutputTokens":600,"thinkingConfig":{"thinkingLevel":"MINIMAL"}}}
        return {"model":self.model,"input":prompt,"store":False,"max_output_tokens":600,
            "reasoning":{"effort":"none"},"text":{"format":{"type":"json_schema","name":"grounded_explanation",
            "strict":True,"schema":schema}}}
    def _post(self,path,body,seconds,attempt=None):
        headers={"Content-Type":"application/json"}
        if self.provider=="GEMINI":
            url="https://generativelanguage.googleapis.com/v1beta/models/"+self.model+path
            headers["x-goog-api-key"]=self.api_key
        else:
            url="https://api.openai.com/v1/"+path
            headers["Authorization"]="Bearer "+self.api_key
        if attempt:headers["X-Client-Request-Id"]=attempt
        return self.transport(url,headers,body,seconds)
    def count_tokens(self,request,*,timeout_s):
        payload=self.payload(request)
        if self.provider=="GEMINI":
            value,_=self._post(":countTokens",{"generateContentRequest":{"model":"models/"+self.model,**payload}},timeout_s)
            count=value.get("totalTokens")
        else:
            count_payload={k:v for k,v in payload.items() if k not in ("store","max_output_tokens")}
            value,_=self._post("responses/input_tokens",count_payload,timeout_s)
            count=value.get("input_tokens")
        if type(count) is not int or not 0<count<=6000:raise ValueError("Counter failed/input cap")
        return count
    def generate(self,request,*,idempotency_key,timeout_s):
        meta={}
        try:
            value,headers=self._post(":generateContent" if self.provider=="GEMINI" else "responses",
                self.payload(request),timeout_s,idempotency_key)
            if self.provider=="GEMINI":
                usage=value.get("usageMetadata",{})
                output=usage.get("candidatesTokenCount")
                thoughts=usage.get("thoughtsTokenCount")
                if type(output) is int and type(thoughts) is int:output+=thoughts
                elif thoughts is not None and output is None:output=None
                meta={"request_id":value.get("responseId") or headers.get("x-request-id"),
                      "model_version":value.get("modelVersion"),"input_tokens":usage.get("promptTokenCount"),
                      "output_tokens":output}
                candidates=value.get("candidates") or ()
                if value.get("promptFeedback",{}).get("blockReason") or not candidates:
                    return GenerationResponse(status="REFUSED",**meta)
                if candidates[0].get("finishReason")!="STOP":return GenerationResponse(status="ERROR",**meta)
                text="".join(p.get("text","") for p in candidates[0].get("content",{}).get("parts",()) if not p.get("thought"))
            else:
                usage=value.get("usage") or {}
                meta={"request_id":value.get("id") or headers.get("x-request-id"),"model_version":value.get("model"),
                      "input_tokens":usage.get("input_tokens"),"output_tokens":usage.get("output_tokens")}
                content=[c for o in value.get("output",()) if o.get("type")=="message" for c in o.get("content",())]
                if any(c.get("type")=="refusal" for c in content):return GenerationResponse(status="REFUSED",**meta)
                if value.get("status")!="completed":return GenerationResponse(status="ERROR",**meta)
                text="".join(c.get("text","") for c in content if c.get("type")=="output_text")
            if any(type(v) is not int or v<0 for k,v in meta.items() if k.endswith("_tokens") and v is not None):
                raise ValueError("Invalid usage")
            if meta.get("input_tokens") is not None and meta["input_tokens"]>6000:
                return GenerationResponse(status="ERROR",**meta)
            if meta.get("output_tokens") is not None and meta["output_tokens"]>600:
                return GenerationResponse(status="ERROR",**meta)
            draft=_gemini_draft(text,request) if self.provider=='GEMINI' else GroundedExplanationDraft.model_validate_json(text)
            return GenerationResponse(status="OK",draft=draft,**meta)
        except LlmTransportFailure as exc:
            return GenerationResponse(status="ERROR",error_code=exc.public_code)
        except Exception:
            try:return GenerationResponse(status="ERROR",**meta)
            except Exception:return GenerationResponse(status="ERROR")
