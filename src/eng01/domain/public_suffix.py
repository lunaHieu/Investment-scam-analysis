"""Public suffix boundary matching for explicitly configured offline snapshots."""
def canonical_host(value):
    if not isinstance(value,str) or not value or any(c in value for c in "/:@?# "):
        return None
    try:
        host=value.rstrip(".").encode("idna").decode("ascii").lower()
    except UnicodeError:
        return None
    return host if all(label and len(label)<=63 for label in host.split(".")) else None


def registrable_domain(host,rules):
    host=canonical_host(host)
    if not host:return None
    labels=host.split(".")
    exceptions=[];lengths=[]
    for raw in rules:
        exception=raw.startswith("!")
        wildcard=raw.startswith("*.")
        rule=canonical_host(raw[1:] if exception else raw[2:] if wildcard else raw)
        if not rule:continue
        if host!=rule and not host.endswith("."+rule):continue
        count=len(rule.split("."))
        if exception:exceptions.append(count-1)
        elif wildcard and len(labels)>count:lengths.append(count+1)
        elif not wildcard:lengths.append(count)
    length=max(exceptions) if exceptions else max(lengths,default=0)
    if not length or len(labels)<=length:return None
    return ".".join(labels[-length-1:])


def compare_official_host(host,official,rules):
    host,official=canonical_host(host),canonical_host(official)
    if not host or not official:return "NOT_CONFIGURED"
    current,known=registrable_domain(host,rules),registrable_domain(official,rules)
    if not current or not known:return "NOT_CONFIGURED"
    if current==known and (host==official or host.endswith("."+official)):return "EXCLUDED"
    return "MATCHED" if current!=known else "UNKNOWN"
