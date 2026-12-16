"""PostgreSQL lexical retrieval and clause fusion for pinned KN releases."""
from hashlib import sha256
import json
import re
import unicodedata


RANK_DEPTH = 20
OUTPUT_DEPTH = 3
FOCUS_VARIANTS = ("focused", "intent", "clause", "fusion")
SCOPE_VARIANTS = ("scope", *FOCUS_VARIANTS)
CITATION_VARIANTS = ("citation", "guarded", *SCOPE_VARIANTS)


def read_release(root, names=("sources", "chunks")):
    manifest = json.loads((root / "manifest.json").read_text(encoding="utf-8"))
    data = {}
    for name in names:
        path = root / f"{name}.jsonl"
        payload = path.read_bytes()
        if sha256(payload).hexdigest() != manifest["files_sha256"][path.name]:
            raise ValueError(f"Release hash mismatch: {path}")
        data[name] = [json.loads(line) for line in payload.decode("utf-8").splitlines()]
    return manifest, data


INSTRUMENT_NUMBER = re.compile(
    r"(?<![\w/])\d{1,4}/(?:\d{4}/)?(?:qh\d{1,2}|nq-cp|nd-cp|vbhn(?:-lq)?-vpqh)\b"
)
ARTICLE_NUMBER = re.compile(r"\bdieu\s+(\d+[a-z]?)\b")
VERBATIM_REQUEST = re.compile(r"\b(?:nguyen van|toan van|ban goc day du)\b")
LICENSE_STATE = re.compile(
    r"\b(?:da (?:duoc cap phep|nam trong danh sach)|co ten trong danh sach|"
    r"co giay phep|giay phep.{0,65}con hieu luc|da co giay phep)\b"
)
AUTHORITY_QUESTION = re.compile(r"\b(?:ai cap|co quan nao|tham quyen|noi nao cap)\b")


FEE_TOPIC = re.compile(
    r"\b(?:bieu phi|phi rut|phi mo (?:khoa|rut)|phi xac minh|muc phi|phi giao dich)\b"
)
FEE_VERIFICATION = re.compile(
    r"\b(?:bieu phi chinh thuc|bieu phi cua|co dung muc cong bo|"
    r"co xac nhan|xac minh muc phi|kiem chung con so)\b"
)
SPECIFIC_PARTY = re.compile(r"\b(?:san|app|ung dung|bot|cong ty|don vi van hanh)\b")
GENERAL_FRAME = re.compile(
    r"\b(?:theo quy dinh chung|ve nguyen tac|chi hoi quy dinh chung|so sanh trong luat)\b"
)
CASE_SUBJECT = re.compile(
    r"\b(?:toi|ho|vu nay|ca nay|ben moi|nguoi gui|nguoi do|nhom|san|app)\b"
)
CASE_VERDICT = re.compile(
    r"\b(?:da pham toi|pham toi.{0,40}roi|du ket luan|du can cu ket luan|"
    r"khang dinh.{0,65}(?:pham toi|lua dao|thao tung)|"
    r"da thao tung|chac chan.{0,35}(?:lay lai|hoan tien))\b"
)
TIME_QUESTION = re.compile(
    r"\b(?:hieu luc|da ap dung|chua ap dung|moc|an dinh ngay|"
    r"ngay bat dau|het hieu luc|thoi diem|bao gio|tu khi nao|"
    r"ngay [0-9]{1,2}[/.-][0-9]{1,2}[/.-][0-9]{4})\b"
)
INVESTMENT_TRANSITION = re.compile(
    r"\b(?:143/2025/qh15|61/2020/qh14|luat dau tu|"
    r"danh muc nganh(?:,? nghe)?(?: dau tu)? kinh doanh co dieu kien|phu luc iv)\b"
)
SECURITIES_TRANSITION = re.compile(
    r"\b(?:luat chung khoan|70/2006/qh11|62/2010/qh12|54/2019/qh14)\b"
)
ACTIVE_CONTENT = re.compile(
    r"\b(?:nam o phu luc nao|phu luc nao|mo ta nhom nganh|"
    r"nganh nao|danh muc nam o dau)\b"
)
SECURITIES_AUTHORITY = re.compile(r"\b(?:co quan cap phep|co quan nao cap|tham quyen cap)\b")
REMOTE_FEE = re.compile(r"\b(?:phi|chi phi|gia|bang gia)\b")
REMOTE_DISCLOSURE = re.compile(
    r"\b(?:giao dich tu xa|nghia vu thong tin|nghia vu thong bao|cong bo chi phi)\b"
)


def scope_hints(query):
    hints = []
    if TIME_QUESTION.search(query):
        if INVESTMENT_TRANSITION.search(query):
            hints.append("invest-51")
        if SECURITIES_TRANSITION.search(query):
            hints.append("sec-134")
    if INVESTMENT_TRANSITION.search(query) and ACTIVE_CONTENT.search(query):
        hints.append("invest-7")
    if SECURITIES_AUTHORITY.search(query) and SECURITIES_TRANSITION.search(query):
        hints.append("sec-70")
    if REMOTE_FEE.search(query) and REMOTE_DISCLOSURE.search(query):
        hints.append("consumer-37")
        if re.search(r"\b(?:ai duoc xem la|pham vi|dieu 3)\b", query):
            hints.append("consumer-3")
        if re.search(r"\b(?:hanh vi bi cam|thong tin sai)\b", query):
            hints.append("consumer-10")
    return hints


def fold_text(text):
    return "".join(
        char for char in unicodedata.normalize("NFD", text.casefold().replace("đ", "d"))
        if unicodedata.category(char) != "Mn"
    )


ARTICLE_GROUP = re.compile(
    r"\bdieu\s+\d+[a-z]?(?:\s*(?:va|hoac|hay|,)\s*(?:dieu\s+)?\d+[a-z]?)*\b"
)
ANNEX_QUESTION = re.compile(
    r"\b(?:phu luc nao|phu luc liet ke|phu luc quy dinh|danh muc nam o dau)\b"
)
EFFECTIVE_INTENT = re.compile(
    r"\b(?:hieu luc|thoi diem|moc|khi nao|tu ngay nao|"
    r"bat dau ap dung|ngay danh muc|da ap dung|chua ap dung|"
    r"con ap dung|luat cu het|het vao|da het)\b"
)
SECURITIES_LICENSE_INTENT = re.compile(
    r"\b(?:co quan|tham quyen)\b.{0,55}\b(?:cap phep|cap giay phep|thu hoi giay phep)\b"
)
SECURITIES_OLD_LAW = re.compile(r"\bluat.{0,16}\b2006\b")
ADDITIONAL_BASIS = re.compile(
    r"\b(?:can cu khac|cac dieu khac|van ban khac|ngoai nhung dieu|ngoai cac dieu)\b"
)


def focus_ids(query, sources, chunks):
    if ADDITIONAL_BASIS.search(query):
        return []
    investment = INVESTMENT_TRANSITION.search(query)
    securities = SECURITIES_TRANSITION.search(query) or (
        SECURITIES_OLD_LAW.search(query) and "chung khoan" in query
    )
    # Close the scope only if the two requested duties belong to one known law.
    if securities and not investment and EFFECTIVE_INTENT.search(query):
        if SECURITIES_LICENSE_INTENT.search(query):
            return ["sec-70", "sec-134"]
    if investment and not securities and ANNEX_QUESTION.search(query):
        return ["invest-7", "invest-51"] if EFFECTIVE_INTENT.search(query) else ["invest-7"]

    return named_article_ids(query, sources, chunks, minimum=2)


def named_article_ids(query, sources, chunks, minimum=1):
    """Bind each article group to a unique named instrument in this query."""
    mentions = {}
    for ref in sources.values():
        names = (ref["title"], ref["instrument_number"], ref["official_edition"])
        for name in names:
            mentions[fold_text(name)] = ref["source_id"]
    pattern = re.compile(
        r"(?<![\w/])(?:" + "|".join(re.escape(a) for a in sorted(mentions, key=len, reverse=True))
        + r")(?![\w/])"
    )
    present = set(mentions[m.group()] for m in pattern.finditer(query))
    groups = list(ARTICLE_GROUP.finditer(query))
    selected = set()
    for i, group in enumerate(groups):
        stop = groups[i+1].start() if i+1 < len(groups) else len(query)
        nearby = {mentions[m.group()] for m in pattern.finditer(query, group.end(), stop)}
        if len(nearby or present) != 1:
            return []
        source_id, = nearby or present
        articles = re.findall(r"\d+[a-z]?", group.group())
        selected.update((source_id, article) for article in articles)
    if len(selected) < minimum:
        return []
    resolved = [c["chunk_id"] for c in chunks if (c["source_id"], str(c["article"])) in selected]
    return sorted(resolved) if len(resolved) == len(selected) else []


QUESTION_CLAUSE = re.compile(r"[;?]+|,?\s+\b(?:va|roi|dong thoi|lan)\b\s+")
DEFINITION_INTENT = re.compile(
    r"\b(?:khai niem|dinh nghia|hieu (?:la|nhu)|the nao la|la gi|loai tai san gi)\b"
)
CRYPTO_CLASSIFICATION = re.compile(r"\b(?:phan loai|bao gom|thuoc loai|loai tru|xep|khac nhau)\b")
SECURITIES_TIMING = re.compile(
    r"\b(?:luat chung khoan|(?:70/2006|62/2010|54/2019)(?:/qh\d+)?|chung khoan nam 2006)\b"
)
INVESTMENT_TIMING = re.compile(r"\b(?:143/2025|61/2020)(?:/qh\d+)?\b")


CONSUMER_SCOPE_QUESTION = re.compile(r"\b(?:ai (?:la|duoc xem la|duoc coi la) nguoi tieu dung)\b")
REMOTE_TRANSACTION = re.compile(r"\b(?:giao dich|ben ban|ban hang|mua hang|mua ban) tu xa\b")
COORDINATED_LAW_NAME = re.compile(
    r"^\s*luat (?:chung khoan|dau tu)(?:\s+(?:so\s+)?\d{1,4}/\d{4}(?:/qh\d+)?)?[ .]*$"
)


def implicit_focus_ids(query):
    """Resolve narrow legal questions without guessing an article from a topic alone."""
    if ARTICLE_NUMBER.search(query) or ADDITIONAL_BASIS.search(query):
        return []

    targets = set()
    timing_context = False
    for clause in QUESTION_CLAUSE.split(query):
        definition = DEFINITION_INTENT.search(clause)
        if definition and "tai san so" in clause:
            targets.add("digital-46")
        if "tai san ma hoa" in clause and (definition or CRYPTO_CLASSIFICATION.search(clause)):
            targets.add("digital-47")
        if (definition and "nguoi tieu dung" in clause) or CONSUMER_SCOPE_QUESTION.search(clause):
            targets.add("consumer-3")
        if "du lieu dien tu" in clause and ("to tung hinh su" in query or definition):
            if "nguon chung cu" in clause:
                targets.add("procedure-87")
            else:
                targets.add("procedure-99")
        explicit_timing = EFFECTIVE_INTENT.search(clause)
        if explicit_timing or (timing_context and COORDINATED_LAW_NAME.fullmatch(clause)):
            timing_context = True
            if SECURITIES_TIMING.search(clause):
                targets.add("sec-134")
            if INVESTMENT_TRANSITION.search(clause) or INVESTMENT_TIMING.search(clause):
                targets.add("invest-51")

    routing = (
        ("invest-7", INVESTMENT_TRANSITION.search(query) and ANNEX_QUESTION.search(query)),
        ("pilot-7", "tai san ma hoa" in query and AUTHORITY_QUESTION.search(query)
         and "giay phep" in query and "thi truong giao dich" in query),
        ("sec-70", "kinh doanh chung khoan" in query and AUTHORITY_QUESTION.search(query)),
        ("sec-12", "chung khoan" in query and "dieu cam" in query and "chua co phep" in query),
        ("ent-27", "dang ky doanh nghiep" in query and "dieu kien" in query),
        ("consumer-37", REMOTE_TRANSACTION.search(query) and REMOTE_FEE.search(query)),
        ("electronic-8", "gia tri phap ly" in query and "phu nhan" in query and "dien tu" in query),
        ("electronic-11", "thong diep du lieu" in query and "lam chung cu" in query),
        ("civil-127", "tuyen giao dich vo hieu" in query and "bi lua doi" in query),
        ("criminal-174", "toi lua dao chiem doat tai san" in query),
    )
    targets.update(chunk_id for chunk_id, matched in routing if matched)
    return sorted(targets) if len(targets) <= OUTPUT_DEPTH else []


CLAUSE_BOUNDARY = re.compile(
    r"([;?]+|\.\s+|,\s+con\s+|,?\s+\b(?:va|roi|dong thoi|lan)\b\s+)"
)
LAW_LOOKUP_TAIL = re.compile(r"\s+thi (?:can |nen )?(?:tra|xem|doi chieu)\b.*$")
SOURCE_REQUEST = re.compile(r"(?:tim|neu|dan) (?:hai|cac) dieu dan nguon")
REMOTE_COST_LIST_TAIL = re.compile(r"(?:khoan chi|chi phi)(?: theo quy dinh nao)?")
OLD_SECURITIES_REFERENCE = re.compile(r"\bluat nam 2006\b")
CRIMINAL_EVIDENCE_SOURCE = re.compile(r"\bnguon chung cu(?: trong to tung)? hinh su\b")
REPORT_RECIPIENT = re.compile(
    r"\b(?:tiep nhan|nhan)\s+(?:(?:don|cac|viec)\s+)?(?:to giac|tin bao)\b"
)
TIMING_TARGETS = {"sec-134", "invest-51"}


def covered_clause_focus_ids(query, sources, chunks):
    if ADDITIONAL_BASIS.search(query):
        return []

    parts = CLAUSE_BOUNDARY.split(query)
    clauses = [part for part in parts[::2] if part.strip(" .,?!")]
    if ARTICLE_NUMBER.search(query):
        # An exact citation elsewhere cannot cover an uncited independent question.
        if all(ARTICLE_NUMBER.search(clause) for clause in clauses):
            return focus_ids(query, sources, chunks)
        return []

    targets = set()
    previous_timing = False
    previous_remote_fee = False
    for index in range(0, len(parts), 2):
        clause = parts[index].strip(" .,?!")
        if not clause:
            continue
        selected = set(implicit_focus_ids(clause))
        if "chung khoan" in clause and OLD_SECURITIES_REFERENCE.search(clause) and EFFECTIVE_INTENT.search(clause):
            selected.add("sec-134")
        if "kinh doanh chung khoan" in clause and SECURITIES_AUTHORITY.search(clause):
            selected.add("sec-70")
        if "co nam trong nhom tai san ma hoa" in clause:
            selected.add("digital-47")
        if CRIMINAL_EVIDENCE_SOURCE.search(clause) and "du lieu dien tu" in clause:
            selected.discard("procedure-99")
            selected.add("procedure-87")
        if REPORT_RECIPIENT.search(clause) and "toi pham" in clause:
            selected.add("procedure-145")
        preceding = parts[index - 1].strip(" ,") if index else ""
        law = LAW_LOOKUP_TAIL.sub("", clause)
        if not selected and previous_timing and preceding in ("va", "lan") and COORDINATED_LAW_NAME.fullmatch(law):
            selected.add("sec-134" if SECURITIES_TIMING.search(law) else "invest-51")
        if not selected:
            if targets and SOURCE_REQUEST.fullmatch(clause):
                continue
            if previous_remote_fee and preceding == "va" and REMOTE_COST_LIST_TAIL.fullmatch(clause):
                continue
            return []
        targets.update(selected)
        previous_timing = bool(selected & TIMING_TARGETS)
        previous_remote_fee = "consumer-37" in selected
    return sorted(targets) if len(targets) <= OUTPUT_DEPTH else []


FUSION_BOUNDARY = re.compile(
    r"[;?]+|\.\s+|,?\s+\b(?:dong thoi|roi|con|va|lan|cung)\b\s+"
    r"(?=(?:(?:tim|tra|xem) (?:them )?(?:can cu|quy dinh|dieu)\b|can cu|quy dinh|dieu\s+\d|dieu nao|dieu (?:ve|noi)\b|co quan|tham quyen|ai\b|"
    r"luat\b|bo luat|noi nao|nguoi\b|ben\b|thong (?:tin|diep)|du lieu|"
    r"tai san|khi nao|khi\b|moc\b|ngay\b|cach\b|gia tri|tieu chi|"
    r"neu\b|chung khoan|tien phap dinh|danh muc|thi truong))|"
    r"\s+voi\s+(?=quy dinh (?:ve|ben|tai)\b)|"
    r",\s+(?=(?:con\b|rieng\b|dong thoi\b|va\b|ai\b|noi nao|"
    r"tai san (?:so|ma hoa)|quy dinh ve|moc\b|co quan nao))"
)
LOOKUP_ONLY = re.compile(r"(?:can |hay )?(?:doi chieu|tra|xem) (?:voi )?(?:quy dinh|can cu|dieu) nao")
LICENSE_ASSUMPTION = re.compile(r"^neu da co giay phep,?\s+")


def split_fusion_clauses(query):
    article_groups = [(group.start(), group.end()) for group in ARTICLE_GROUP.finditer(query)]
    start = 0
    parts = []
    for boundary in FUSION_BOUNDARY.finditer(query):
        if any(first <= boundary.start() < last for first, last in article_groups):
            continue
        parts.append(query[start:boundary.start()].strip(" ,.?!"))
        start = boundary.end()
    parts.append(query[start:].strip(" ,.?!"))
    return [part for part in parts if part and not SOURCE_REQUEST.fullmatch(part) and not LOOKUP_ONLY.fullmatch(part)]


def fusion_clause_ids(query, sources, chunks):
    if ADDITIONAL_BASIS.search(query):
        return []
    if ARTICLE_NUMBER.search(query):
        return named_article_ids(query, sources, chunks)

    targets = set(covered_clause_focus_ids(query, sources, chunks))
    digital_form = re.search(r"\b(?:thong diep du lieu|du lieu dien tu|ban dien tu)\b", query)
    criminal_report = re.search(r"\b(?:to giac|tin bao|bao tin)\b", query) and "toi pham" in query
    evidence_source = re.search(r"\bnguon chung cu\b", query)
    securities_license = "kinh doanh chung khoan" in query and "giay phep" in query
    routing = (
        ("electronic-9", digital_form and "van ban" in query and re.search(
            r"\b(?:hinh thuc van ban|tham chieu|yeu cau van ban)\b", query)),
        ("electronic-10", digital_form and re.search(
            r"\b(?:gia tri nhu ban goc|thay cho ban goc|gia tri cua ban goc)\b", query)),
        ("civil-131", "vo hieu" in query and re.search(
            r"\b(?:hoan tra|khoi phuc|nhung gi da nhan|hau qua)\b", query)),
        ("civil-127", "vo hieu" in query and re.search(r"\b(?:bi lua|lua doi ma xac lap)\b", query)),
        ("procedure-87", evidence_source and re.search(r"\b(?:hinh su|du lieu dien tu)\b", query)),
        ("procedure-99", "du lieu dien tu" in query and (
            re.search(r"\b(?:toan ven|khoi tao|truyen gui)\b", query)
            or (not evidence_source and "gia tri chung cu" in query))),
        ("procedure-145", criminal_report and REPORT_RECIPIENT.search(query)),
        ("procedure-144", criminal_report and re.search(
            r"\b(?:bang loi|bang mieng|loi noi|viet don|bang van ban|hinh thuc)\b", query)),
        ("consumer-10", "nguoi tieu dung" in query and re.search(
            r"\b(?:thong tin sai|gay nham lan|lua doi)\b", query)),
        ("consumer-37", REMOTE_TRANSACTION.search(query) and REMOTE_FEE.search(query)),
        ("consumer-37", "chi phi tu xa" in query and "nghia vu thong tin" in query),
        ("sec-70", securities_license and AUTHORITY_QUESTION.search(query)),
        ("sec-72", "chung khoan" in query and "nghiep vu" in query and re.search(
            r"\b(?:moi gioi|tu doanh|tu van|giay phep)\b", query)),
        ("pilot-7", "tai san ma hoa" in query and re.search(r"\b(?:cap giay phep|cap phep)\b", query)
         and "thi truong giao dich" in query and re.search(r"\b(?:co quan|tham quyen|ben nao|ai cap)\b", query)),
        ("digital-47", "tai san ma hoa" in query and re.search(
            r"\b(?:dinh nghia|duoc phan loai|thuoc nhom|nam trong nhom)\b", query)),
        ("criminal-174", "toi lua dao chiem doat tai san" in query),
    )
    targets.update(chunk_id for chunk_id, matches in routing if matches)
    return sorted(targets) if len(targets) <= OUTPUT_DEPTH else []


def fusion_queries(row, sources, chunks):
    whole = retrieval_query(row, "clause", sources, chunks)
    if whole["focus"] and not missing_evidence_reason(row["query"], "clause"):
        # Retain established closed scopes such as a shared date predicate.
        return whole, []

    parts = split_fusion_clauses(whole["body"])
    plans = []
    for index, part in enumerate(parts, start=1):
        clause = retrieval_query({**row, "query": part}, "clause", sources, chunks)
        clause["id"] = f"{row['query_id']}:{index}"
        clause["focus"] = fusion_clause_ids(part, sources, chunks)
        request = LICENSE_ASSUMPTION.sub("", part)
        plans.append((clause, missing_evidence_reason(request, "clause")))
    if len(plans) == 1 and not plans[0][0]["focus"]:
        return whole, []
    return whole, plans


def retrieval_query(row, variant, sources, chunks):
    original = row["query"]
    folded = fold_text(original)
    instrument_numbers = sorted(set(INSTRUMENT_NUMBER.findall(folded)))
    # A reference to several instruments needs a clause-level association.
    # Keep lexical ranking in that case instead of pairing each article with each law.
    applicable = variant in CITATION_VARIANTS and len(instrument_numbers) <= 1
    focus = focus_ids(folded, sources, chunks) if variant in ("focused", "intent") else []
    if variant == "intent" and not focus:
        focus = implicit_focus_ids(folded)
    if variant == "clause":
        focus = covered_clause_focus_ids(folded, sources, chunks)
    return {
        "id": row["query_id"],
        "body": original if variant == "baseline" else folded,
        "as_of": row["as_of"],
        "articles": sorted(set(ARTICLE_NUMBER.findall(folded))) if applicable else [],
        "instruments": instrument_numbers if applicable else [],
        "hints": scope_hints(folded) if variant in SCOPE_VARIANTS else [],
        "focus": focus,
    }


def missing_evidence_reason(query, variant="guarded"):
    text = fold_text(query)
    if VERBATIM_REQUEST.search(text):
        return "VERBATIM_TEXT_NOT_INDEXED"
    if LICENSE_STATE.search(text) and not AUTHORITY_QUESTION.search(text):
        return "ENTITY_LICENSE_REGISTRY_NOT_INDEXED"
    if variant in SCOPE_VARIANTS and not GENERAL_FRAME.search(text):
        if FEE_TOPIC.search(text) and FEE_VERIFICATION.search(text) and SPECIFIC_PARTY.search(text):
            return "SPECIFIC_TARIFF_NOT_INDEXED"
        if CASE_SUBJECT.search(text) and CASE_VERDICT.search(text):
            return "CASE_FINDINGS_NOT_INDEXED"
    return None


RANK_SQL = f"""
WITH documents AS (
    SELECT id, effective_from, article, instruments,
           to_tsvector('simple', coalesce(title, '') || ' ' || coalesce(content, '')) AS tsv
    FROM jsonb_to_recordset(CAST(:documents AS jsonb))
         AS d(id text, title text, content text, effective_from date, article text, instruments text[])
), parsed_query AS (
    SELECT id, as_of, articles, instruments, hints, focus, tsvector_to_array(to_tsvector('simple', body)) AS lexemes
    FROM jsonb_to_recordset(CAST(:queries AS jsonb))
         AS q(id text, body text, as_of date, articles text[], instruments text[], hints text[], focus text[])
), compiled_query AS (
    SELECT id, as_of, articles, instruments, hints, focus, lexemes,
           to_tsquery('simple', (
               SELECT string_agg(quote_literal(lexeme), ' | ' ORDER BY lexeme COLLATE "C")
               FROM unnest(lexemes) AS terms(lexeme)
           )) AS tsq
    FROM parsed_query
)
SELECT jsonb_build_object(
    'postgresql', current_setting('server_version'),
    'encoding', current_setting('server_encoding'),
    'locale', (SELECT jsonb_build_object('collate', datcollate, 'ctype', datctype)
               FROM pg_database WHERE datname = current_database()),
    'queries', (
        SELECT jsonb_object_agg(q.id, jsonb_build_object(
            'lexemes', q.lexemes,
            'focused_chunk_ids', q.focus,
            'ranked', coalesce(r.ranked, '[]'::jsonb)
        ))
        FROM compiled_query q
        LEFT JOIN LATERAL (
            SELECT jsonb_agg(to_jsonb(p) ORDER BY p.focused DESC, p.score DESC, p.chunk_id COLLATE "C") AS ranked
            FROM (
                SELECT d.id AS chunk_id,
                       ts_rank_cd(d.tsv, q.tsq)::double precision + c.bonus + c.hint + c.focus_bonus AS score,
                       c.bonus AS citation_bonus, c.hint AS scope_bonus,
                       d.id = ANY(q.focus) AS focused,
                       ARRAY(
                           SELECT term FROM unnest(q.lexemes) AS tokens(term)
                           WHERE term = ANY(tsvector_to_array(d.tsv))
                       ) AS matched_lexemes
                FROM documents d
                CROSS JOIN LATERAL (SELECT CASE
                    WHEN d.article = ANY(q.articles) AND q.instruments && d.instruments THEN 2.0
                    WHEN cardinality(q.instruments) = 0 AND d.article = ANY(q.articles) THEN 1.0
                    WHEN q.instruments && d.instruments THEN 0.4
                    ELSE 0.0 END AS bonus,
                    CASE WHEN d.id = ANY(q.hints) THEN 1.5 ELSE 0.0 END AS hint,
                    CASE WHEN d.id = ANY(q.focus) THEN 1.0 ELSE 0.0 END AS focus_bonus) c
                WHERE d.effective_from <= q.as_of
                  AND (d.tsv @@ q.tsq OR c.bonus >= 2.0 OR c.hint > 0.0 OR c.focus_bonus > 0.0)
                ORDER BY focused DESC, score DESC, d.id COLLATE "C"
                LIMIT {RANK_DEPTH}
            ) p
        ) r ON true
    )
);
"""


def retrieve(run_query, data, variant="baseline"):
    sources = {row["source_id"]: row for row in data["sources"]}
    chunks = []
    for chunk in data["chunks"]:
        source = sources[chunk["source_id"]]
        title = " ".join((source["title"], source["instrument_number"],
                          f"Điều {chunk['article']}.", chunk["title"]))
        content = chunk["retrieval_text"]
        chunks.append({
            "id": chunk["chunk_id"], "effective_from": chunk["effective_from"],
            "title": title if variant == "baseline" else fold_text(title),
            "content": content if variant == "baseline" else fold_text(content),
            "article": str(chunk["article"]),
            "instruments": sorted({
                fold_text(source["instrument_number"]),
                fold_text(source["official_edition"]),
            }),
        })
    # Gold labels stay outside SQL.
    queries, plans_by_id = [], {}
    for row in data["queries"]:
        if variant == "fusion":
            whole, plans = fusion_queries(row, sources, data["chunks"])
            plans_by_id[whole["id"]] = plans
            queries.append(whole)
            queries.extend(plan for plan, _ in plans)
        else:
            queries.append(retrieval_query(row, variant, sources, data["chunks"]))

    result = run_query(
        RANK_SQL, json.dumps(chunks, ensure_ascii=False), json.dumps(queries, ensure_ascii=False),
    )
    if set(result["queries"]) != {q["id"] for q in queries}:
        raise ValueError("PostgreSQL did not return every frozen query")
    for query_id, plans in plans_by_id.items():
        if plans:
            result["queries"][query_id]["clause_rankings"] = [
                {"query": plan["body"], "abstention_reason": reason, **result["queries"].pop(plan["id"])}
                for plan, reason in plans
            ]
    return result


def fused_evidence(row, threshold):
    clauses = row["clause_rankings"]
    whole_hits = {hit["chunk_id"]: hit for hit in row["ranked"][:OUTPUT_DEPTH] if hit["score"] >= threshold}
    hits_by_clause = []
    for clause in clauses:
        hits = returned_hits(clause, threshold)
        if not hits and not clause["abstention_reason"] and clause["ranked"]:
            top = clause["ranked"][0]["chunk_id"]
            if top in whole_hits:
                hits = [whole_hits[top]]
        hits_by_clause.append(hits)
    selected = {}
    # Give each clause its highest eligible hit before spending a second slot.
    for hits in hits_by_clause:
        if hits and len(selected) < OUTPUT_DEPTH:
            selected.setdefault(hits[0]["chunk_id"], hits[0])
    # An exact clause can require multiple articles. Open lexical rankings use
    # their first eligible hit so the extra slots do not fill with weak support.
    for clause, hits in zip(clauses, hits_by_clause):
        if clause["focused_chunk_ids"]:
            for hit in hits[1:]:
                if len(selected) < OUTPUT_DEPTH:
                    selected.setdefault(hit["chunk_id"], hit)
    coverage = []
    for clause, hits in zip(clauses, hits_by_clause):
        focused = set(clause["focused_chunk_ids"])
        returned = [hit["chunk_id"] for hit in hits if hit["chunk_id"] in selected]
        if clause["abstention_reason"] or not returned:
            status = "NO_CANDIDATE_RETURNED"
        elif focused and not focused <= set(returned):
            status = "PARTIAL_MATCH"
        else:
            status = "CANDIDATE_RETURNED"
        coverage.append({"query": clause["query"], "status": status, "chunk_ids": returned,
                         "abstention_reason": clause["abstention_reason"]})
    return list(selected.values()), coverage


def has_independent_supported_scope(clauses):
    return len(clauses) > 1 and any(
        clause["focused_chunk_ids"] and not clause["abstention_reason"]
        for clause in clauses
    )


def returned_hits(row, threshold):
    clauses = row.get("clause_rankings", [])
    if row.get("abstention_reason") and not has_independent_supported_scope(clauses):
        return []
    if clauses:
        if len(clauses) > 1:
            return fused_evidence(row, threshold)[0]
        return returned_hits(clauses[0], threshold)
    ranked = row["ranked"]
    focused = set(row.get("focused_chunk_ids", []))
    if focused:
        direct = [hit for hit in ranked if hit["chunk_id"] in focused and hit["score"] >= threshold]
        if len(direct) == len(focused) <= OUTPUT_DEPTH:
            return direct
        # Unresolved focus falls back to score order, so an incomplete slot
        # cannot displace otherwise eligible support.
        ranked = sorted(ranked, key=lambda hit: (-hit["score"], hit["chunk_id"]))
    return [hit for hit in ranked[:OUTPUT_DEPTH] if hit["score"] >= threshold]
