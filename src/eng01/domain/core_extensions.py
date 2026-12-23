"""v0.3 observation and scenario evaluation with explicit evidence bindings."""
from dataclasses import dataclass, replace
from datetime import datetime
from decimal import Decimal, InvalidOperation
from itertools import product
import re
from urllib.parse import urlsplit

from eng01.contracts import CaseInput, EvidenceRef
from .core_rules import _extract_target_id, _fold, _identity, _infer_role, _precedes, evaluate_core_case
from .core_fin_migration import migrate_fin_observations
from .normalization import normalize_text, original_span
from .transaction_rules import evaluate_transactions
from .public_suffix import registrable_domain, compare_official_host
from .core_extension_scope import clauses, speech_state, negated, amount, retraction_applies

RULE_IDS = tuple(
    [f"FIN_R{i:02}" for i in range(1,8)] + [f"OBS_R{i:02}" for i in range(1,11)]
    + [f"REL_R{i:02}" for i in range(1,5)] + [f"T{i:02}" for i in range(1,7)]
    + [f"URL_R{i:02}" for i in range(1,5)] + [f"CTX_R{i:02}" for i in range(1,8)]
)
SCORES = {"C01":85,"C02":95,"C03":45,"C04":60,"C05":75,"C06":70,
          "C07":55,"C08":75,"C09":90,"C10":70}
# Every expression describes an asserted action, never a risk keyword alone.
PATTERNS = {
 "FIN_R06": (r"(?:tuyen|gioi thieu) (?:nguoi|thanh vien)",r"(?:huong|nhan) (?:hoa hong|thuong)",r"(?:von|tien|goi).*cap (?:gian tiep|hai|ba|2|3)"),
 "FIN_R07": (r"(?:chuyen|nop|thanh toan)",r"(?:noi doi|khai sai|khai la .*thay vi|noi voi ngan hang .*thay vi)",r"ngan hang"),
 "OBS_R01": (r"(?:duoc|co the) rut (?:von|tien)",r"(?:bat cu luc nao|sau .*han|khong .*phi|dieu kien)"),
 "OBS_R02": (r"(?:phai|yeu cau|bat buoc) (?:nap|nop|chuyen)",r"(?:neu khong .*mat|neu cham .*huy|truoc .*neu khong|khong nop .*mat)"),
 "OBS_R03": (r"(?:hay|phai|yeu cau) cai",r"(?:ung dung|app) [a-z0-9]+",r"(?:tu|qua) (?:link|lien ket|tep|kho|website)"),
 "OBS_R04": (r"(?:toi|chung toi|ben em) (?:la|dai dien)",r"(?:cong ty|to chuc|san|quy) [a-z0-9]+"),
 "OBS_R05": (r"(?:loi nhuan|so du|lai)",r"(?:chung minh|lam bang chung|de moi|hay tham gia|hay dau tu)"),
 "OBS_R06": (r"(?:toi|ban) da nhan (?:duoc )?(?:tien|khoan) rut",),
 "OBS_R07": (r"(?:lay lai|thu hoi) (?:tien|von).*da mat",r"(?:phai|bat buoc) (?:tra|nop).*truoc"),
 "OBS_R08": (r"(?:quyen|suat) (?:mua|phan bo|uu dai)",r"(?:nho quan he|duoc .*cap quyen|co quan he voi)",r"(?:co phieu|trai phieu|token|tai san)"),
 "OBS_R09": (r"(?:cam|khong duoc|dung) (?:goi|lien he|kiem tra)",r"(?:kenh doc lap|hotline|ngan hang|cong ty).*kiem (?:tra|chung)|kiem (?:tra|chung).*kenh doc lap"),
 "INVITATION": (r"(?:moi|hay) (?:ban )?(?:tham gia )?dau tu",),
 "PAY": (r"(?:phai|hay|yeu cau|bat buoc) (?:chuyen|nop|nap|thanh toan)",),
}
NEGATIVE = re.compile(r"\b(?:canh bao|vi du|gia su|dien tap|trich dan|khong (?:can |phai )?(?:cai|tuyen|khai sai|nap|chuyen)|khong cam)\b")
HINTS = {
 "INVITATION":r"(?:moi|hay).*dau tu",
 "FIN_R06":r"(?:tuyen nguoi|gioi thieu|f1|f2|tuyen duoi)",
 "FIN_R07":r"(?:ngan hang|khai sai|muc dich)",
 "OBS_R01":r"rut (?:von|tien)","OBS_R02":r"(?:nap|nop|chuyen)",
 "OBS_R03":r"(?:ung dung|app)","OBS_R04":r"(?:dai dien|cong ty|to chuc)",
 "OBS_R05":r"(?:loi nhuan|so du)","OBS_R06":r"(?:da nhan|lenh rut)",
 "OBS_R07":r"(?:thu hoi|lay lai)","OBS_R08":r"(?:ipo|esop|suat|uu dai)",
 "OBS_R09":r"(?:kiem chung|kiem tra|hotline)","PAY":r"(?:chuyen|thanh toan|nop|nap)",
}
CONTEXT = {
 "CTX_R01":("INVITATION","party_role"),"CTX_R02":("FIN_R02","guarantee_scope"),
 "CTX_R03":("OBS_R03","installation_route"),"CTX_R04":("PAY","pressure"),
 "CTX_R05":("OBS_R04","independent_authority"),"CTX_R06":("PAY","recipient_role"),
 "CTX_R07":("FIN_R05","payment_method"),
}
GROUPS = {
 "C03":(("REL_R02",),("OBS_R02",)),
 "C04":(("FIN_R01","FIN_R02"),("FIN_R04",)),
 "C05":(("FIN_R03",),("FIN_R04",),("OBS_R09",)),
 "C06":(("OBS_R10",),("T05",),("FIN_R04",),("OBS_R02","OBS_R09")),
 "C07":(("FIN_R06",),("OBS_R02",)),
 "C08":(("FIN_R07",),("PAY",),("OBS_R09",)),
 "C09":(("PAY",),("T04",)),
 "C10":(("OBS_R04",),("REL_R03",),("FIN_R04",)),
}


@dataclass(frozen=True)
class Signal:
    signal_id: str
    rule_id: str
    state: str
    target: str | None
    party: str | None
    action: str | None
    turn: int
    evidence: tuple[EvidenceRef, ...]
    reason: str
    provenance: str
    recipient: str | None = None
    amount: Decimal | None = None
    currency: str | None = None
    obligation: str | None = None
    dependencies: tuple[str, ...] = ()


@dataclass(frozen=True)
class Scenario:
    code: str
    target: str
    party: str
    action: str
    score: int
    signal_ids: tuple[str, ...]
    evidence: tuple[EvidenceRef, ...]
    demo_only: bool


@dataclass(frozen=True)
class ExtensionConfig:
    version: str = "rb03-offline-ce-1"
    # Only a trusted offline harness supplies these references.
    url_version: str | None = None
    suffixes: tuple[str, ...] = ()
    brand_hosts: tuple[tuple[str,str], ...] = ()
    shorteners: tuple[str, ...] = ()
    tlds: tuple[str, ...] = ()
    subdomain_brands: tuple[str, ...] = ()
    references: tuple[dict, ...] = ()
    asked_fields: tuple[tuple[str,str], ...] = ()


def _binding(text):
    target, explicit = _extract_target_id(text,_fold(text))
    action=re.search(r"\b(?:yeu cau|ma thanh toan)\s+([a-z][a-z0-9_-]*[0-9][a-z0-9_-]*)\b",_fold(text))
    recipients=re.findall(r"\b(?:tai khoan|nguoi nhan)\s+(?:(?:ca nhan|cong ty|ben thu ba)\s+)?([a-z0-9_-]+:[a-z0-9_-]+)(?![\w:-])",_fold(text))
    recipient=recipients[0] if len(set(recipients))==1 else None
    replacement=re.search(r"doi tai khoan [a-z0-9]+:[a-z0-9]+ sang ([a-z0-9]+:[a-z0-9]+)",_fold(text))
    return target if explicit else None,action[1] if action else None,replacement[1] if replacement else recipient


def _evidence(ctx,start,end):
    span=original_span(ctx,start,end)
    return EvidenceRef(evidence_id=f"ext_{ctx.source.source_id}:{span.start}:{span.end}",
                       source_id=ctx.source.source_id,start=span.start,end=span.end)


def _ordered(a,b,messages):
    return _precedes(a.turn-1,b.turn-1,[m.occurred for m in messages]) if messages else a.turn<b.turn


def _unique_evidence(signals):
    return tuple({(e.source_id,e.start,e.end):e for s in signals for e in s.evidence}.values())


def evaluate_extensions(case: CaseInput, *, prefix_count=None, speaker_roles=None,
                        config=ExtensionConfig(), transactions=None, transaction_links=None,
                        disabled_groups=()):
    """Evaluate the pilot without changing any runtime catalog or decision policy."""
    count=len(case.messages or case.sources) if prefix_count is None else prefix_count
    if type(count) is not int or not 1<=count<=len(case.messages or case.sources):
        raise ValueError("Invalid observed prefix")
    bysource={s.source.source_id:s for s in case.sources}
    items=([(m.message_id,bysource[m.source_id],m.speaker) for m in case.messages[:count]]
           if case.messages else [(f"msg_{s.source.source_id}",s,None) for s in case.sources[:count]])
    signals=[]
    names={}
    cancellations=[]
    def add(rule,state,target,party,action,turn,refs,reason,prov,**kw):
        target=names.setdefault(_identity(target),target) if target else None
        if any(rule.startswith(g) for g in disabled_groups):
            state="SKIPPED_BY_EXPERIMENT"
        item=Signal(f"x{len(signals)+1}",rule,state,target,party,action,turn,refs,reason,prov,**kw)
        signals.append(item)
        return item
    migrated=migrate_fin_observations(case,prefix_count=count,speaker_roles=speaker_roles)
    for turn,(mid,cs,speaker) in enumerate(items,1):
        if cs.source.kind!="TEXT":continue
        ctx=normalize_text(cs.source)
        text=ctx.normalized_text
        target,action,recipient=_binding(text)
        role=_infer_role(speaker,mid,speaker_roles)
        party=_identity(speaker) if speaker and role=="PROMOTER" else None
        source_actions=set(re.findall(r"(?:yeu cau|ma thanh toan) ([a-z][a-z0-9_-]*[0-9][a-z0-9_-]*)",_fold(text)))
        ambiguous_actions=len(source_actions)>1
        source_clauses=list(clauses(text))
        source_targets={_identity(t) for _,_,part in source_clauses if (t:=_binding(part)[0])}
        # A recipient may be forward-declared only by an asserted clause in the
        # same unambiguous product/request scope, never by a warning or quotation.
        eligible_recipients={_binding(part)[2] for start,end,part in source_clauses
            if _binding(part)[2] and not speech_state(text,start,end)
            and not negated("PAY",part)
            and not re.search(r"\b(?:khong|dung)\s+(?:dung\s+)?tai khoan\b",_fold(part))}
        recipient=next(iter(eligible_recipients)) if len(eligible_recipients)==1 else None
        if ambiguous_actions or len(source_targets)>1:recipient=None
        contexts=[]
        active_target,active_action=target,action
        active_recipient=recipient
        recipient_evidence=tuple(_evidence(ctx,a,b).model_copy(update={"role":role,"provenance":cs.provenance})
            for a,b,part in source_clauses if recipient and _binding(part)[2]==recipient
            and not speech_state(text,a,b) and not negated("PAY",part))
        # Clauses advance scope only on explicit target/request markers.
        for start,end,part in source_clauses:
            f=_fold(part)
            local_target,local_action,local_recipient=_binding(part)
            if (local_target and active_target and _identity(local_target)!=_identity(active_target)) or (local_action and active_action and local_action!=active_action):
                active_action=None
                active_recipient=None
                recipient_evidence=()
            active_target=local_target or active_target
            active_action=local_action or active_action
            bound=active_target
            action=active_action
            if (local_recipient and not speech_state(text,start,end) and not negated("PAY",part)):
                active_recipient=local_recipient
                recipient_evidence=(_evidence(ctx,start,end).model_copy(update={"role":role,"provenance":cs.provenance}),)
            recv=active_recipient
            contexts.append((start,end,bound,action,recv))
            ref=_evidence(ctx,start,end)
            refs=(ref.model_copy(update={"role":role,"provenance":cs.provenance}),)
            scope=speech_state(text,start,end)
            excluded=scope=="EXCLUDED"
            if re.search(r"\bhuy yeu cau\b",f) and not re.search(r"\b(?:khong|chua|se|neu|de nghi)\b",f) and not scope:
                cancellations.append((bound,party,action,turn,refs,cs.provenance,part))
                excluded=True
            for rule,patterns in PATTERNS.items():
                if not re.search(HINTS[rule],f):continue
                complete=all(re.search(p,f) for p in patterns)
                state=scope or ("EXCLUDED" if excluded or negated(rule,part) else "MATCHED" if complete else "UNKNOWN")
                if state=="MATCHED" and (not bound or not party or cs.provenance!="USER_PROVIDED"):
                    state="UNKNOWN"
                value,currency=amount(part)
                proof=tuple({(e.source_id,e.start,e.end):e for e in (*refs,*recipient_evidence)}.values()) if rule=="PAY" and recv else refs
                add(rule,state,bound,party,action,turn,proof,
                    "SCOPE_EXCLUDED" if excluded else "EXPLICIT_ACTION" if complete else "MISSING_ACTION_CONTEXT",
                    cs.provenance,recipient=recv,amount=value,currency=currency)
        if ambiguous_actions:action=None
        for m in migrated:
            if m.message_id!=mid:continue
            bound_contexts=[c for c in contexts if any(c[0]<e.end and e.start<c[1] for e in m.evidence)]
            actions={c[3] for c in bound_contexts}
            migrated_action=next(iter(actions)) if len(actions)==1 else None
            recipients={c[4] for c in bound_contexts if c[4]}
            migrated_recipient=next(iter(recipients)) if len(recipients)==1 else None
            optional_context=" ".join(text[a:b] for a,b,_,act,_ in contexts if act==migrated_action)
            optional=(m.rule_id=="FIN_R04" and re.search(r"(?:tu chon|co the chon|cho phep chon)",_fold(optional_context))
                      and re.search(r"tai khoan (?:cua )?(?:cong ty|doanh nghiep|to chuc)",_fold(optional_context))
                      and not negated("RECIPIENT_OPTION",optional_context))
            claimed_self=(m.rule_id=="FIN_R04" and m.state=="MATCHED" and party and not migrated_recipient
                          and "tai khoan ca nhan cua toi" in _fold(" ".join(cs.source.content[e.start:e.end] for e in m.evidence)))
            if claimed_self:
                migrated_recipient="CLAIMED_PARTY:"+party
            add(m.rule_id,"EXCLUDED" if optional else m.state,m.target_id,party,migrated_action,turn,m.evidence,
                "OPTIONAL_RECIPIENT" if optional else "CLAIMED_RECIPIENT_PARTY" if claimed_self else "MIGRATED_"+m.state,m.provenance,recipient=migrated_recipient)
        # Explicit payment replacement must describe old AND new instructions.
        folded=_fold(text)
        repl=re.search(r"doi tai khoan ([a-z0-9]+:[a-z0-9]+) sang ([a-z0-9]+:[a-z0-9]+)",folded)
        if repl:
            refs=(_evidence(ctx,0,len(text)),)
            add("OBS_R10","MATCHED" if party and target and action and repl[1]!=repl[2] and not speech_state(text,repl.start(),repl.end()) and cs.provenance=="USER_PROVIDED" else "UNKNOWN",
                target,party,action,turn,refs,"EXPLICIT_REPLACEMENT",cs.provenance,recipient=repl[2],obligation=repl[1])
        # Local URL evaluation is only configured by a versioned reference snapshot.
        for url in re.finditer(r"https?://[^\s<>]+",text):
            raw=url[0].rstrip(".,);")
            try:
                host=(urlsplit(raw).hostname or "").encode("idna").decode("ascii").lower().rstrip(".")
                valid_host=bool(host) and all(part and len(part)<=63 for part in host.split("."))
            except (ValueError,UnicodeError):
                host=""
                valid_host=False
            refs=(_evidence(ctx,url.start(),url.start()+len(raw)),)
            labels=host.split(".")
            registrable=registrable_domain(host,config.suffixes)
            for rule in ("URL_R01","URL_R02","URL_R03","URL_R04"):
                configured=bool(config.url_version and target and party and valid_host)
                state="NOT_CONFIGURED"
                if rule=="URL_R01":
                    brand=next(((b,h) for b,h in config.brand_hosts if re.search(r"\bdai dien\s+"+re.escape(_fold(b))+r"\b",folded)),None)
                    if configured and brand and registrable:state=compare_official_host(host,brand[1],config.suffixes)
                elif rule=="URL_R02" and configured and config.tlds:
                    state="MATCHED" if labels[-1] in config.tlds else "EXCLUDED"
                elif rule=="URL_R03" and configured and registrable and config.subdomain_brands:
                    sub=host[:-len(registrable)].strip(".").split(".")
                    candidates=[b for b in config.subdomain_brands if b in sub]
                    official={b.casefold():h for b,h in config.brand_hosts}
                    if all(b in official for b in candidates):
                        comparisons=[compare_official_host(host,official[b],config.suffixes) for b in candidates]
                        state="MATCHED" if "MATCHED" in comparisons else "UNKNOWN" if "UNKNOWN" in comparisons else "EXCLUDED"
                elif rule=="URL_R04" and configured and config.shorteners:
                    state="MATCHED" if host in config.shorteners else "EXCLUDED"
                scoped=speech_state(text,url.start(),url.start()+len(raw))
                if scoped:state=scoped
                if not valid_host:
                    state="UNKNOWN"
                add(rule,state,target,party,action,turn,refs,"MALFORMED_URL" if not valid_host else "VERSIONED_URL_REFERENCE" if state!="NOT_CONFIGURED" else "URL_REFERENCE_MISSING",cs.provenance,recipient=recipient)
    for target,party,action,turn,refs,provenance,cancellation_text in cancellations:
        if not all((target,party,action)) or provenance!="USER_PROVIDED":continue
        signals=[replace(s,state="EXCLUDED",reason="AUTHORIZED_ACTION_RETRACTION",evidence=(*s.evidence,*refs))
                 if ((s.turn<turn and (not case.messages or _precedes(s.turn-1,turn-1,[m.occurred for m in case.messages])))
                     or (s.turn==turn and all(e.source_id==refs[0].source_id and e.end<=refs[0].start for e in s.evidence)))
                 and s.target and _identity(s.target)==_identity(target)
                 and s.party==party and s.action==action
                 and retraction_applies(s.rule_id,cancellation_text," ".join(bysource[e.source_id].source.content[e.start:e.end] for e in s.evidence))
                 else s for s in signals]
    # Domain T outputs must bind to an observed, explicit payment request with the same target/recipient.
    if transactions is not None and "T" not in disabled_groups:
        for mid,qid in (transaction_links or {}).items():
            if mid not in [i[0] for i in items]:continue
            turn=[i[0] for i in items].index(mid)+1
            q=next((q for q in transactions["requests"] if q["id"]==qid),None)
            if q is None:raise ValueError("Missing transaction request")
            observed_at=case.messages[turn-1].occurred.at if case.messages else None
            if observed_at is None or datetime.fromisoformat(q["as_of"])!=observed_at:
                continue
            if not all(isinstance(q.get(k),str) and q[k] for k in ("target","recipient")):
                continue
            payments=[s for s in signals if s.turn==turn and s.rule_id=="PAY" and s.state=="MATCHED"
                      and s.target and _fold(s.target)==_fold(q["target"]) and s.recipient==q["recipient"].lower()]
            if not payments:continue
            if len({(p.target,p.party,p.action,p.recipient) for p in payments})!=1:continue
            p=payments[0]
            if q.get("action_id") and _fold(q["action_id"])!=p.action:continue
            if p.currency is not None:
                # Currency is known even when punctuation makes the amount ambiguous.
                if p.currency!=str(q.get("currency","")).lower() or p.amount is None:
                    continue
                try:
                    requested=Decimal(str(q.get("amount")))
                    if not requested.is_finite() or requested<=0 or p.amount!=requested:
                        continue
                except InvalidOperation:
                    continue
            for t in evaluate_transactions(transactions,qid):
                add(t.rule_id,t.state,p.target,p.party,p.action,turn,p.evidence,t.reason,"SIMULATED",
                    recipient=p.recipient,dependencies=t.locators)
    # Independent authority is bound to party, product, recipient, scope and valid knowledge time.
    for p in tuple(signals):
        if p.rule_id!="FIN_R04" or p.state!="MATCHED" or not p.recipient:continue
        msg=case.messages[p.turn-1] if case.messages else None
        at=msg.occurred.at if msg else None
        valid_refs=[]
        for ref in config.references:
            if (at is None or ref.get("scope")!="BENEFICIARY_AUTHORITY" or ref.get("provenance") not in ("REFERENCE","SIMULATED")
                    or not ref.get("source_id") or not ref.get("version") or ref.get("authorized") is not True):continue
            if tuple(_identity(str(ref.get(k,""))) for k in ("party","target","recipient"))!=tuple(_identity(x) for x in (p.party,p.target,p.recipient)):continue
            valid=lambda k:datetime.fromisoformat(ref[k])
            if not valid("published_at")<=at or not valid("valid_from")<=at<valid("valid_until"):continue
            if ref.get("revoked_at") and valid("revoked_at")<=at:continue
            valid_refs.append(ref)
        allow=any(r.get("authorizes_collection") is True and r["provenance"]=="REFERENCE" for r in valid_refs)
        deny=any(r.get("denies_collection") is True for r in valid_refs)
        if allow and deny:
            add("REL_R03","UNKNOWN",p.target,p.party,p.action,p.turn,p.evidence,
                "CONFLICTING_AUTHORITY_REFERENCES","REFERENCE",recipient=p.recipient,
                dependencies=tuple(r["source_id"] for r in valid_refs))
            continue
        for ref in valid_refs:
            if ref.get("authorizes_collection") is True and ref["provenance"]=="REFERENCE":
                signals=[replace(s,state="EXCLUDED",reason="VERIFIED_COLLECTION_AUTHORITY")
                         if s.signal_id==p.signal_id else s for s in signals]
            if ref.get("denies_collection") is True:
                add("REL_R03","MATCHED",p.target,p.party,p.action,p.turn,p.evidence,
                    "INDEPENDENT_BENEFICIARY_DENIAL",ref["provenance"],recipient=p.recipient,
                    dependencies=(ref["source_id"],ref["version"]))
    if "REL" not in disabled_groups:
        receipts=[s for s in signals if s.rule_id=="OBS_R06" and s.state=="MATCHED"]
        for before in receipts:
            for after in tuple(signals):
                if (after.rule_id=="OBS_R02" and after.state=="MATCHED"
                        and before.target==after.target and before.party==after.party
                        and before.action and before.action==after.action and _ordered(before,after,case.messages)):
                    state="UNKNOWN"
                    if before.currency and before.currency==after.currency and before.amount and after.amount:
                        state="MATCHED" if after.amount>before.amount else "EXCLUDED"
                    add("REL_R02",state,after.target,after.party,after.action,after.turn,
                        _unique_evidence((before,after)),"RECEIPT_TO_LARGER_TOPUP",after.provenance,
                        recipient=after.recipient,dependencies=(before.signal_id,after.signal_id))
    # Include the accepted withdrawal observations for a complete catalog view.
    core=evaluate_core_case(case,prefix_count=count,speaker_roles=speaker_roles)
    for t in core.targets:
        for rid in t.matched_rules:
            if rid not in ("FIN_R05","REL_R01","REL_R04","CTX_R07"):continue
            provenance = ("USER_PROVIDED" if t.evidence and all(
                bysource[e.source_id].provenance=="USER_PROVIDED" for e in t.evidence
                if e.source_id in bysource) and all(e.source_id in bysource for e in t.evidence)
                else "USER_REPORTED")
            add(rid,"MATCHED",t.target_id,None,None,count,t.evidence,"ACCEPTED_AB_PATH",
                provenance,dependencies=tuple(t.obligations))
    # Ask only a missing field that could resolve a relevant observation.
    for code,(trigger,field_name) in CONTEXT.items():
        for s in tuple(signals):
            if s.rule_id!=trigger or s.state=="EXCLUDED":continue
            related=[x for x in signals if (x.target,x.party,x.action)==(s.target,s.party,s.action)]
            known={"party_role":bool(s.party),"guarantee_scope":False,
                   "installation_route":s.state=="MATCHED","pressure":any(x.rule_id=="OBS_R02" and x.state=="MATCHED" for x in related),
                   "independent_authority":any(x.rule_id=="REL_R03" and x.state=="MATCHED" for x in related),
                   "recipient_role":any(x.rule_id=="FIN_R04" and x.state=="MATCHED" for x in related),
                   "payment_method":s.state=="MATCHED"}[field_name]
            state="EXCLUDED" if known or (s.target,field_name) in config.asked_fields else "MATCHED"
            add(code,state,s.target,s.party,s.action,s.turn,s.evidence,"QUESTION_"+field_name,s.provenance,dependencies=(s.signal_id,))
    # The C01/C02 path remains the accepted domain evaluator.
    scenarios=[]
    for target in core.targets:
        for code in target.matched_combinations:
            scenarios.append(Scenario(code,target.target_id,"ACCEPTED_AB_PATH","withdrawal",SCORES[code],(),target.evidence,False))
    candidates=[s for s in signals if s.state=="MATCHED"
                and not any(s.rule_id.startswith(g) for g in disabled_groups)]
    for key in sorted({(s.target,s.party,s.action) for s in candidates if s.target and s.party and s.action}):
        group=[s for s in candidates if (s.target,s.party,s.action)==key]
        for code,requirements in GROUPS.items():
            options=[[s for s in group if s.rule_id in alternative] for alternative in requirements]
            if not all(options):continue
            for selected in product(*options):
                # Extra predicates must come from distinct actions and bound recipients.
                recipients={s.recipient for s in selected if s.recipient}
                if len(recipients)>1:continue
                if code=="C08" and set((e.source_id,e.start,e.end) for e in selected[0].evidence)&set((e.source_id,e.start,e.end) for e in selected[-1].evidence):continue
                if code in ("C04","C05","C06","C09","C10") and not recipients:continue
                if code=="C06" and not any(s.rule_id=="OBS_R10" and s.recipient in recipients for s in selected):continue
                scenarios.append(Scenario(code,key[0],key[1],key[2],SCORES[code],
                    tuple(s.signal_id for s in selected),_unique_evidence(selected),
                    any(s.provenance=="SIMULATED" for s in selected)))
                break
    return tuple(signals),tuple(scenarios)


def scenario_policy_profile():
    """Copy the same score tables consumed by the scenario session for pinning."""
    return {
        "rules": RULE_IDS, "combinations": dict(SCORES),
        "standalone": {"FIN_R01":15,"FIN_R02":25,"FIN_R03":20,"FIN_R04":30,
                       "FIN_R05":60,"FIN_R06":35,"FIN_R07":50},
        "medium_min":20, "high_min":80,
    }
