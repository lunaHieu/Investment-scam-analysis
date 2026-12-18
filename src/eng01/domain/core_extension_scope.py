"""Shared original-span clause and speech scope for the offline extension evaluator."""
import re
from decimal import Decimal
from .core_rules import _fold


def clauses(text):
    """A punctuation mark inside a number, host or token is not a sentence boundary."""
    for m in re.finditer(r".+?(?:(?:[.!?;]+)(?=\s|$)|$)",text,re.DOTALL):
        start=m.start()+len(m.group())-len(m.group().lstrip())
        if start<m.end():
            yield start,m.end(),text[start:m.end()]


def speech_state(text,start,end):
    # Explicit whole-message qualification retracts earlier assertions; a later
    # unrelated example does not. Inline speaker labels retain their own scope.
    folded=_fold(text)
    if re.search(r"\b(?:toan bo|tat ca) noi dung (?:o )?tren (?:chi )?la (?:vi du|dien tap|trich dan)",folded):
        return "EXCLUDED"
    labels=list(re.finditer(r"\b(khach hang|nguoi dung|nha dau tu|dai dien|tu van vien)\s*:",_fold(text[:end])))
    if labels and labels[-1][1] in ("khach hang","nguoi dung","nha dau tu"):
        return "EXCLUDED"
    prefix=text[:end]
    marker=re.search(r"\b(?:canh bao|vi du|gia su|dien tap|trich dan|tai lieu huong dan nhan dien lua dao)\b",_fold(prefix))
    if marker:
        return "EXCLUDED"
    for quoted in re.finditer(r'“[^”]*”|"[^"]*"',text):
        if quoted.start()<end and start<quoted.end():
            return "EXCLUDED"
    if text[start:end].rstrip().endswith("?"):
        return "UNKNOWN"
    return None


def negated(rule,text):
    f=_fold(text)
    groups={
        "FIN_R06":(r"(?:huong|nhan)",r"(?:tuyen|gioi thieu)"),
        "FIN_R07":(r"(?:noi doi|khai sai)",),
        "PAY":(r"(?:nap|nop|chuyen|thanh toan)",),
        "OBS_R02":(r"(?:nap|nop|chuyen)",),
        "OBS_R03":(r"cai",),
        "OBS_R09":(r"cam",),
        "RECIPIENT_OPTION":(r"(?:tu chon|chon)",),
    }.get(rule,())
    operator=re.compile(r"\b(?:khong|dung|cam|tranh|phan doi)"
        r"(?:\s+(?:he|duoc|phep|nen|can|phai|bao|gio|viec|yeu|cau|ban|co|the|cho)){0,5}\s*$")

    def denied(start):
        prefix=f[:start]
        depth=0
        while (match:=operator.search(prefix)) is not None:
            depth+=1
            prefix=prefix[:match.start()]
        return depth%2==1

    # Negation governs a particular predicate. A different affirmative predicate survives.
    for verbs in groups:
        occurrences=list(re.finditer(r"\b"+verbs+r"\b",f))
        if occurrences and all(denied(m.start()) for m in occurrences):
            return True
    return False


def amount(text):
    m=re.search(r"(?<![\w.,])(\d+(?:[.,]\d+)*)\s*(vnd|usd)\b",_fold(text))
    if not m:return None,None
    token=m[1]
    # Three trailing digits may denote a grouping separator. Do not reinterpret 1.000 as 1.
    if token.count(".")+token.count(",")>1 or re.search(r"[.,]\d{3}$",token):
        return None,m[2]
    return Decimal(token.replace(",",".")),m[2]

def retraction_applies(rule,cancellation,evidence):
    f=_fold(cancellation)
    payment_rules={"PAY","OBS_R02","FIN_R04","FIN_R05","OBS_R10"}
    charge=re.search(r"\b(?:phi|thue|dat coc)(?: [a-z]+){0,2}",f)
    if charge:
        label=re.split(r"\s+(?:cho|cua|goi|quy)\b",charge[0],maxsplit=1)[0]
        return rule in payment_rules and bool(re.search(r"\b"+re.escape(label)+r"\b",_fold(evidence)))
    if re.search(r"\b(?:nap|nop|chuyen|thanh toan)\b",f):
        return rule in payment_rules
    return True
