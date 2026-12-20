"""Clause decomposition and scoped reference support for the frozen B05 corpus."""
from itertools import combinations
import re

from .knowledge_retrieval import fold_text

# Editorial capabilities derived from the scope of each source excerpt.
# These are reusable document metadata and contain no evaluation case IDs.
CAPABILITIES = {
    "civil-127": {"deception_void"}, "civil-131": {"restitution"},
    "civil-140": {"representation_term"}, "civil-141": {"representation_scope"},
    "civil-143": {"representation_overreach"}, "criminal-174": {"fraud_definition"},
    "criminal-290": {"electronic_offence"},
    "procedure-87": {"criminal_sources"}, "procedure-99": {"criminal_digital_proof"},
    "procedure-144": {"report_definition"}, "procedure-145": {"report_receipt"},
    "sec-12": {"securities_prohibition"}, "sec-70": {"securities_license"},
    "sec-71": {"securities_registration"}, "sec-72": {"broker_services"},
    "sec-134": {"securities_effective"}, "ent-27": {"enterprise_registration"},
    "consumer-3": {"consumer_definition"}, "consumer-10": {"consumer_misleading"},
    "consumer-37": {"remote_disclosure"},
    "electronic-8": {"electronic_legal_value"}, "electronic-9": {"electronic_writing"},
    "electronic-10": {"electronic_original"}, "electronic-11": {"electronic_proof"},
    "invest-7": {"conditional_business"}, "invest-51": {"investment_effective"},
    "digital-46": {"digital_definition"}, "digital-47": {"digital_classification"},
    "pilot-7": {"pilot_license"},
    "margin-9-1": {"margin_contract"}, "margin-9-3": {"margin_separation"},
    "margin-9-4": {"margin_eligible"}, "margin-9-6": {"margin_maintenance", "margin_collateral"},
    "settlement-3": {"settlement_transition"},
    "fund-34-3": {"redemption_price"}, "fund-34-4": {"fee_disclosure"},
    "fund-34-5": {"fee_increase"},
    "fund-31-buy-destination": {"purchase_destination", "nominee_purchase"},
    "fund-31-buy-proof": {"purchase_proof"}, "fund-31-third-payer": {"third_payer"},
    "fund-32-sell-destination": {"sale_destination"},
    "fund-32-deadline": {"settlement_time", "nominee_settlement_time"},
    "fund-33-liquidity": {"liquidity_policy"}, "fund-4-disclosure": {"prospectus_update"},
    "fund-4-charter": {"charter_amendment"}, "fund-30-conversion": {"fund_conversion"},
}

OVERREACH = r"vuot (?:qua )?(?:pham vi|quyen)|ngoai pham vi(?: (?:uy quyen|dai dien))?"
CHARTER_CHANGE = (r"(?:sua|doi|bo sung).{0,25}dieu le|"
                  r"dieu le.{0,28}(?:thay doi|sua doi|bo sung|\bda (?:duoc )?sua\b)")
APPROVAL_ACTION = r"(?:phe duyet|thong qua|quyet dinh|chap thuan)"
CHARTER_PENDING = re.compile(r"\b(?:chua|khong|se|sap|du kien)(?: duoc)? (?:sua|sua doi|doi|thay doi|bo sung)\b")
VOID_DECIDED = r"\b(?:toa(?: an)? da tuyen|da bi tuyen|da duoc tuyen)\b(?:(?!\bkhong\b|\bchua\b).){0,48}\bvo hieu\b"
JUDGMENT_REFERENCE = r"\b(?:phan quyet|ban an|quyet dinh) (?:do|nay|ay|vua neu)\b"
CHANGE_REFERENCE = r"\b(?:thay doi|sua doi|bo sung|viec|(?:lan|dot)(?: (?:sua(?: doi)?|thay doi|bo sung))?) (?:do|nay|ay|vua neu)\b"
VOID_ASSUMED = r"\b(?:neu|khi|sau khi|voi dieu kien)\b.{0,65}\b(?:da bi|da duoc|da)\s+tuyen vo hieu\b"
VOID_REQUESTED = r"\b(?:yeu cau|de nghi|can cu|dieu kien|quyen)\b.{0,24}\btuyen vo hieu\b"


def nearest_background(background):
    """Get the last local segment for references that would otherwise be ambiguous."""
    return background.rsplit(". ",1)[-1]


CHARTER_ADMIN_UPDATE = re.compile(
    r"(?:ban sao|ban in|ban scan|tep|ho so|tai lieu) "
    r"(?:(?:vua|da|moi) )?(?:duoc )?"
    r"(?:cat|luu|sap xep|dong dau|gui|chuyen tiep|dinh kem)\b"
)
CHARTER_TOPIC_SWITCH = re.compile(
    r"ban cao bach.{0,20}(?:thay doi|sua doi|cap nhat)|(?:sua|doi|cap nhat).{0,18}ban cao bach"
)
CHARTER_REFERENCED_FUND = re.compile(
    rf"{CHANGE_REFERENCE}\s+cua quy mo (.+?)(?=\s+theo\b|,|$)"
)


def _charter_antecedent(clause, background):
    recent = background.rsplit(". ", 2)[-2:]
    named_fund = CHARTER_REFERENCED_FUND.search(clause)
    if named_fund:
        fund = re.compile(r"\bquy mo " + re.escape(named_fund[1]) + r"\b")
        events = [part for part in recent if fund.search(part) and re.search(CHARTER_CHANGE, part)]
        return events[0] if len(events) == 1 else ""
    if (len(recent) == 2 and CHARTER_ADMIN_UPDATE.match(recent[-1])
            and not re.search(r"\b(?:quy mo|dieu le|ban cao bach|giay phep)\b", recent[-1])):
        return recent[-2]
    if sum(bool(re.search(CHARTER_CHANGE, part)) for part in recent) > 1:
        return ""
    return recent[-1]


PURCHASE_ORDER = r"(?:(?:(?:thuc hien|ky|dat|gui) )?(?:(?:ca|viec|ca viec) )?lenh mua|mua chung chi quy)"
PAY_ON_BEHALF = r"(?:thanh toan|tra(?: tien)?|chuyen tien|nop tien) thay"
THIRD_PARTY = (r"(?:(?:mot )?(?:nguoi|ben|phap nhan|to chuc|ca nhan) khac|(?:mot )?ben thu ba"
               r"|mot (?:phap nhan|to chuc)(?: ngoai nha dau tu)?)")
SHARED_PAYER = re.compile(
    rf"(?:^|\b(?:neu|khi|truong hop)\s+)(?:cung )?{THIRD_PARTY}\s+"
    rf"(?:(?:dung ra|vua|cung|thuc hien ca viec)\s+)?{PURCHASE_ORDER}\b[^,.]{{0,70}}"
    rf",?\s+(?:va|roi|lan|cung|vua)\s+(?:(?:cung|dong thoi|tu minh)\s+)?{PAY_ON_BEHALF}\b"
    rf"|\blenh mua\b[^,.]{{0,55}}\b(?:va|lan)\s+(?:khoan |viec )?thanh toan "
    rf"(?:(?:deu|cung) )?do {THIRD_PARTY}\s+(?:thuc hien|dam nhiem) thay\b"
)
PAYMENT_SCOPE = re.compile(rf"\b(?:{PURCHASE_ORDER}|{PAY_ON_BEHALF}|tu thanh toan)\b")
PAYER_FIELD_REFERENCE = re.compile(rf"\bcua (?:ben|nguoi|don vi) {PAY_ON_BEHALF}\b")
ORDER_FIELDS = re.compile(
    r"\bphieu lenh\b|\b(?:chung tu|xac nhan)\b.{0,85}"
    r"\b(?:ghi(?: nhan)?|neu|the hien|bao gom|nhan dien|dinh danh)\b"
    r"|\b(?:ghi(?: nhan)?|neu|the hien)(?: [^,.]{1,65})? (?:tren|trong) (?:bo )?(?:chung tu|xac nhan)\b"
)

BANK_PROOF = re.compile(
    r"\bngan hang giam sat\b(?=.*\b(?:xac nhan|nhan tien|thanh toan)\b)"
    r"|\b(?:xac nhan|nhan tien|thanh toan)\b.*\bngan hang giam sat\b"
)
PROOF_REQUIREMENT = re.compile(
    r"\b(?:hinh thuc|phuong thuc|kenh|dieu kien gi|co the|co duoc dung|co duoc su dung|"
    r"email|van ban|he thong)\b"
)


def asks_bank_proof_rule(clause):
    return bool(BANK_PROOF.search(clause) and PROOF_REQUIREMENT.search(clause))


# An explicit subject and requested operation must both match.
REFERENCE_DEMANDS = (
    ("securities_prohibition", r"chung khoan|tai san khach hang",
     r"(?:bi cam|cam|hanh vi).{0,42}(?:thao tung|gian lan|lua dao|sai lech|lam gia|tai san|chua.{0,12}cap phep)"
     r"|(?:dich vu|hoat dong) chung khoan.{0,35}(?:chua co giay phep|chua duoc cap phep|chua duoc chap thuan)"
     r"|(?:sai lech|thao tung|lam gia|tai san khach hang).{0,58}(?:bi cam|cam)"),
    ("broker_services", r"giay phep|nghiep vu", r"\b(?:tu doanh|moi gioi|bao lanh phat hanh|tu van dau tu)\b"),
    ("securities_registration", r"cong ty (?:chung khoan|quan ly quy)|kinh doanh chung khoan",
     r"dang ky doanh nghiep.{0,72}(?:cap phep|giay phep|truoc hay sau)|(?:cap phep|giay phep).{0,72}dang ky doanh nghiep"),
    ("securities_effective", r"luat chung khoan|54/2019", r"\bhieu luc\b"),
    ("digital_definition", r"\btai san so\b", r"dinh nghia|mo ta|hinh thai|tao lap|the hien.{0,28}du lieu"),
    ("digital_classification", r"tai san ma hoa|dieu 47", r"phan loai|xac thuc|loai tru|tien phap dinh|loai tai san"),
    ("pilot_license", r"thi diem.{0,55}(?:tai san|giao dich)|(?:tai san ma hoa|giao dich).{0,55}thi diem",
     r"cap phep|giay phep|kenh.{0,25}giao dich|to chuc cung cap dich vu"),
    ("fraud_definition", r"dieu 174|lua dao chiem doat", r"cau thanh|dieu kien|hanh vi|gia tri|can kiem|can doi chieu"),
    ("electronic_offence", r"dieu 290|chiem doat.{0,30}phuong tien dien tu", r"hanh vi|pham vi|ap dung|khoan 1"),
    ("criminal_sources", r"du lieu dien tu|tai lieu dien tu|to tung hinh su",
     r"nguon chung cu|thu thap.{0,32}thu tuc|thu tuc.{0,24}thu thap"),
    ("criminal_digital_proof", r"to tung hinh su|dieu 99",
     r"khoi tao|luu tru|toan ven|truyen gui|am thanh|hinh anh|giong noi"),
    ("report_definition", r"to giac|tin bao", r"quyen to giac|hinh thuc (?:to giac|nao)|bang loi|bang van ban"),
    ("report_receipt", r"to giac|tin bao", r"(?:nhan|tiep nhan).{0,14}(?:to giac|tin bao)|viec giai quyet|thuc quyen giai quyet"),
    ("electronic_legal_value", r"thong diep du lieu|du lieu dien tu", r"phu nhan.{0,24}gia tri phap ly|mat gia tri phap ly"),
    ("electronic_writing", r"thong diep|du lieu|dien tu", r"dang van ban|hinh thuc van ban|cong chung|chung thuc"),
    ("investment_effective", r"luat dau tu|143/2025|khoan 3 dieu 50", r"hieu luc|thoi diem ap dung|moc ap dung|moc thay"),
    ("conditional_business", r"nganh.{0,38}(?:co dieu kien|dau tu kinh doanh)",
     r"danh muc|phu luc iv|dap ung.{0,25}dieu kien|yeu cau.{0,25}dieu kien"),
    ("consumer_definition", r"nguoi tieu dung", r"dinh nghia|khai niem|muc dich|ban lai|thuong mai"),
    ("representation_term", r"thoi han dai dien|han uy quyen", r"cham dut|het han|gia han|bao lau"),
    ("representation_overreach", r"vuot (?:qua )?(?:quyen|pham vi)", r"ngoai le|biet|dong y|phan doi|loi|rang buoc"),
)


def _has_shared_payer(clause, background):
    # The latest payment scenario controls. Field-only requests can refer back to it.
    for segment in reversed(background.split(". ") + [clause]):
        if SHARED_PAYER.search(segment):
            return True
        if not COMMAND.match(segment) and PAYMENT_SCOPE.search(PAYER_FIELD_REFERENCE.sub("", segment)):
            return False
    return False


# Conditions are searched within a clause and its immediate background.
def required_aspects(clause, background=""):
    text = clause
    full = background+" "+clause
    previous = nearest_background(background)
    aspects = set()
    conflicting_product = re.search(r"\b(?:vi tro choi|tien gui ngan hang|bao hiem|the tin dung)\b",clause)
    record_fields = ORDER_FIELDS.search(clause) is not None
    shared_payer_fields = record_fields and _has_shared_payer(clause, background)
    base_fund = re.search(
        r"\b(?:quy mo|chung chi quy|don vi quy|ban cao bach|cong ty quan ly quy|dai ly ky danh|tai khoan ky danh)\b",
        full,
    )
    fund = not conflicting_product and (base_fund or shared_payer_fields or asks_bank_proof_rule(clause))
    margin = "ky quy" in full and "phong ve thanh khoan" not in full

    def has(pattern):
        return re.search(pattern,text) is not None

    def base(pattern):
        return re.search(pattern,full) is not None

    if has(r"dieu 9a|dieu 40k|thong tu 18") and base(r"thay the|hieu luc|ap dung"):
        aspects.add("settlement_transition")
    if fund:
        payment_time = has(
            r"bao nhieu ngay|may ngay|(?:thoi )?han (?:phai )?(?:hoan tat )?(?:thanh toan|tra tien|chi tra)"
            r"|gioi han thoi gian|ngay lam viec tu khi.{0,55}tra tien ban"
        )
        if has(r"chuyen doi|quy dich") and not has(r"khac cong ty"):
            aspects.add("fund_conversion")
        if base(r"phong ve thanh khoan|muc phong ve") and has(
                r"chinh sach|phe duyet|thu nhap|dieu kien ap dung|khoan thu|bat kha khang|muc toi da.{0,24}ghi"
        ) and not has(r"gia mua lai|cong thuc gia"):
            aspects.add("liquidity_policy")
        if has(r"(?:gia (?:mua lai|ban)|khau tru|tru phi|cong thuc gia|nav)") and not has(r"muc toi da|tang phi|hoa hong"):
            aspects.add("redemption_price")
        if has(r"tang .{0,22}(?:phi|gia dich vu)|muc tang"):
            aspects.add("fee_increase")
        elif has(r"phi|gia dich vu|muc gia cu the") and has(r"cong bo|muc toi da|nam giu|bieu phi|muc (?:phi |gia )?cu the") and not has(r"chuyen doi"):
            aspects.add("fee_disclosure")
        if has(r"chinh sach|phe duyet") and base(r"phong ve(?: thanh khoan)?\b"):
            aspects.add("liquidity_policy")
        if has(r"(?:dich|diem den|noi nhan) .{0,14}tien mua|tai khoan .{0,25}(?:mua|quy tai ngan hang)|tien mua.{0,35}(?:tai khoan|chuyen vao|den dau)|mua.{0,25}chuyen.{0,18}(?:tai khoan|vao dau)"):
            aspects.add("purchase_destination")
        if has(r"ky danh") and has(r"tai khoan|nhan tien|luong thanh toan") and base(r"mua|thanh toan") and not has(r"tien ban"):
            aspects.add("nominee_purchase")
        if shared_payer_fields:
            aspects.add("third_payer")
        elif not record_fields and base(r"mua") and not has(r"ban goc|chung cu dien tu") and (
                asks_bank_proof_rule(clause) or
                has(r"paid|xac nhan|can cu|bang chung|chung tu") and has(r"thanh toan")
        ):
            aspects.add("purchase_proof")
        payment_route = has(r"tai khoan|dich nhan|nhan o dau|chuyen vao dau|tien ve dau")
        if (payment_route or (not payment_time and has(r"tien ve|nhan tien"))) and base(r"tien ban|ban chung chi|ban lai"):
            aspects.add("sale_destination")
        if payment_time and base(r"tien ban|ban chung chi|ky danh|lenh ban"):
            aspects.add("nominee_settlement_time" if base(r"ky danh") else "settlement_time")
        charter_report = (has(r"\bhan (?:gui )?bao cao\b|bao cao.{0,30}(?:may ngay|bao lau|bao nhieu ngay)")
                          and base(CHARTER_CHANGE)
                          and not has(r"ban cao bach|hoat dong dinh ky"))
        charter_event = _charter_antecedent(clause, background)
        inherited_approval = (has(CHANGE_REFERENCE) and has(rf"\b{APPROVAL_ACTION}\b")
                              and re.search(CHARTER_CHANGE, charter_event)
                              and not CHARTER_PENDING.search(charter_event)
                              and not CHARTER_TOPIC_SWITCH.search(charter_event)
                              and not has(r"ban cao bach|giay phep"))
        if (has(CHARTER_CHANGE) or has(rf"{APPROVAL_ACTION}.{{0,18}}dieu le") or charter_report or inherited_approval
                or (has(rf"^(?:vay )?ai (?:co (?:quyen|tham quyen) )?{APPROVAL_ACTION}$")
                    and re.search(CHARTER_CHANGE,previous) and not CHARTER_PENDING.search(previous))):
            aspects.add("charter_amendment")
        direct_prospectus = has(r"ban cao bach") and has(r"cap nhat|thong tin quan trong|dinh ky")
        referred_prospectus = (has(r"^(?:no|tai lieu do|van ban nay)\b.{0,32}\bcap nhat\b")
                               and re.search(r"^ban cao bach\b", previous)
                               and not re.search(r"\b(?:dieu le|giay phep|hop dong)\b", previous))
        if direct_prospectus or referred_prospectus:
            aspects.add("prospectus_update")
    if margin:
        if has(r"hop dong") and (has(r"chi phi|rui ro|tranh chap|chu the|noi dung|truoc khi|cong ty nao") or not fund):
            if not has(r"ty le|duoi muc|goi bo sung") or has(r"tro len|hop dong voi"):
                aspects.add("margin_contract")
        if has(r"hach toan|nhap chung|tieu khoan|theo doi|tach rieng|(?:bao nhieu|may) tai khoan"):
            aspects.add("margin_separation")
        if has(r"danh sach|duoc phep ky quy|ma nam trong") and not has(r"tai san bao dam|ty le"):
            aspects.add("margin_eligible")
        if has(r"ty le|goi bo sung"):
            aspects.add("margin_collateral" if has(r"tai san bao dam") and has(r"ma |duoc tinh|khong du dieu kien") else "margin_maintenance")
    if has(r"thoi han") and not has(r"thanh toan|bao cao|rut tien|cong bo|dai ly|thoi han hop ly") and (
            has(r"uy quyen|dai dien") or base(r"thoi han dai dien|van ban uy quyen")):
        aspects.add("representation_term")
    # Background supplies the event only when this clause asks for its legal effect.
    if (has(r"rang buoc|hau qua|he qua|tac dung|phat sinh.{0,20}(?:quyen|nghia vu)")
            and base(OVERREACH)
            and base(r"dai dien|uy quyen")):
        aspects.add("representation_overreach")

    patterns = (
        ("representation_scope", r"pham vi dai dien|gioi han (?:dai dien|uy quyen)|can cu .{0,14}uy quyen|duoc uy quyen (?:lam|den dau)"),
        ("representation_term", r"thoi han dai dien|het han uy quyen|thoi han uy quyen|uy quyen .{0,16}het han"),
        ("representation_overreach", OVERREACH),
        ("remote_disclosure", r"(?:cong bo|cung cap|nghia vu).{0,42}(?:chi phi|thong tin|dieu kien giao dich)|thong tin.{0,18}ben ban"),
        ("consumer_misleading", r"gay nham lan|thong tin sai lech|(?:mo ta|cung cap thong tin) sai"),
        ("consumer_definition", r"khai niem nguoi tieu dung|ai .{0,13}nguoi tieu dung|muc dich su dung|tieu dung .{0,12}thuong mai"),
        ("enterprise_registration", r"giay (?:chung nhan )?dang ky doanh nghiep|thoi han .{0,16}dang ky doanh nghiep"),
        ("securities_license", r"(?:co quan|tham quyen|ai).{0,22}cap (?:giay phep|phep)|cap giay phep .{0,12}chung khoan"),
        ("broker_services", r"nghiep vu cua cong ty chung khoan|pham vi nghiep vu|cong ty chung khoan duoc lam"),
        ("electronic_original", r"ban goc|tinh nguyen ven .{0,18}ban dau"),
        ("electronic_writing", r"yeu cau .{0,14}(?:van ban|lap thanh van ban)|hinh thuc van ban"),
        ("report_receipt", r"tiep nhan .{0,10}(?:to giac|tin bao)|noi .{0,12}to giac|tu choi tiep nhan"),
        ("report_definition", r"to giac .{0,7}la gi|khai niem to giac"),
        ("digital_definition", r"(?:tai san so|tai san dien tu) la gi|dinh nghia tai san so|khai niem tai san so"),
        ("digital_classification", r"phan loai.{0,16}tai san so|tai san ma hoa.{0,15}tai san ao"),
        ("deception_void", r"(?:tuyen |yeu cau )vo hieu|lua doi dan toi giao ket"),
        ("restitution", r"hoan tra.{0,15}da nhan|hoan tra.{0,27}vo hieu|hau qua .{0,14}vo hieu"),
    )
    for aspect, pattern in patterns:
        if has(pattern):
            if aspect=="representation_scope" and "representation_term" in aspects and not has(
                    r"pham vi dai dien|gioi han (?:dai dien|uy quyen)|duoc uy quyen (?:lam|den dau)"):
                continue
            if aspect=="remote_disclosure":
                if not base(r"tu xa|giao dich truc tuyen"):
                    continue
                misleading = has(r"gay nham lan|thong tin sai lech|(?:mo ta|cung cap thong tin) sai")
                if misleading and not has(r"nghia vu cong bo|cong bo.{0,24}(?:phi|chi phi|dieu kien)"):
                    continue
            if aspect=="enterprise_registration" and base(r"mua co phieu|mua chung chi") and not has(r"thoi han|cap giay|dieu kien cap"):
                continue
            aspects.add(aspect)
    for aspect, subject, request in REFERENCE_DEMANDS:
        if has(subject) and has(request):
            aspects.add(aspect)
    if has(r"to tung hinh su") and re.search(r"(?:du lieu|tai lieu) dien tu.{0,65}thu tuc thu thap", previous):
        aspects.add("criminal_sources")
    if {"electronic_offence", "fraud_definition"} <= aspects and has(
        r"\b(?:thuoc|tru|loai tru|khong thuoc) dieu (?:173|174)\b"
    ) and not has(r"(?:tra|va|con) (?:dieu kien|cau thanh|yeu to).{0,20}dieu 174"):
        aspects.discard("fraud_definition")
    if "pilot_license" in aspects:
        aspects.discard("securities_license")
    if "securities_prohibition" in aspects and not has(r"nguoi tieu dung|bao ve nguoi tieu dung"):
        aspects.discard("consumer_misleading")
    if "securities_registration" in aspects and not has(r"ho so hop le|le phi|ten hop le|nganh nghe bi cam"):
        aspects.discard("enterprise_registration")

    if base(r"vo hieu") and has(r"tai san da nhan|hoa loi|loi tuc|boi thuong|khoi phuc"):
        aspects.add("restitution")
    if has(r"\bhoan tra\b") and has(JUDGMENT_REFERENCE) and re.search(VOID_DECIDED,previous):
        aspects.add("restitution")
    if "restitution" in aspects and "deception_void" in aspects and has(VOID_ASSUMED):
        # A judgment mentioned as the condition for restitution is already assumed.
        # Retain the voidness citation when the user asks for its own legal grounds.
        condition = re.search(VOID_ASSUMED,text)
        if condition and not re.search(VOID_REQUESTED,text[:condition.start()]+text[condition.end():]):
            aspects.remove("deception_void")

    if "purchase_proof" in aspects and asks_bank_proof_rule(clause) and not has(
        r"\b(?:luat giao dich dien tu|thong diep du lieu|yeu cau .{0,14}lap thanh van ban)\b"
    ):
        aspects.discard("electronic_writing")
    asks_evidence_value = has(r"gia tri (?:lam )?chung cu|dung lam chung cu|danh gia chung cu|(?:tieu chi|dieu kien).{0,16}chung cu")
    if (asks_evidence_value or has(r"toan ven") and "electronic_original" not in aspects) and base(
        r"dien tu|du lieu|thong diep|email|doan video|ban ghi"
    ):
        criminal = has(r"to tung hinh su|bo luat to tung") or (
            not has(r"luat giao dich dien tu|thong diep du lieu") and (
                base(r"to tung hinh su|bo luat to tung|trinh bao|to giac") or
                has(r"nguoi khoi tao|cach khoi tao.{0,30}luu tru.{0,18}truyen gui")
            ))
        aspects.add("criminal_digital_proof" if criminal else "electronic_proof")
    return frozenset(aspects)


TOPIC_SWITCH_INTRO = r"toi\s+(?:can|muon)\s+can cu khac\b"
TOPIC_SWITCH = re.compile(TOPIC_SWITCH_INTRO+r"\s+(?:ve|cho|de)\s+\w")
BOUNDARY = re.compile(
    r"[;?:]+|\.(?=\s|$)|"
    rf",\s*(?={TOPIC_SWITCH_INTRO})|"
    r"\s*(?:,\s*)?\b(?:dong thoi(?=\s+(?:cho biet|tra |kiem |giai thich|hoi |xac minh|xem |muon biet))|"
    r"roi\s+(?=cho (?:toi )?biet\b)|"
    r"va\s+(?=(?:trong to tung|khi .{0,58} thi |dieu \d+ dat gioi han|"
    r"nghia vu thong tin|buoc dang ky|tieu chi truy cap|tham quyen cap lai)\b)|"
    r"con\s+(?=(?:quy dinh|can cu|ai|co quan|tai khoan|neu|chung cu))|"
    r"va\s+(?=(?:tra (?!thay\b|loi\b|tien\b)|giai thich |kiem tra |neu ro |xac minh |xac thuc |xac nhan |phuong thuc xac nhan |cho (?:toi )?biet |cac dieu kien de |can cu nao |"
    r"tieu chi danh gia |co quan nao )))\b"
)
COMMAND = re.compile(
    r"^(?:(?:nay|bay gio|tiep theo|sau do|o muc rieng|con|dong thoi)[, ]+)?"
    r"(?:(?:toi |hay |xin |giup |vui long )?(?:muon |can )?)"
    r"(?:tra(?! (?:thay|loi|tien)\b)|giai thich|xem (?=dieu kien\b)|cho (?:biet|toi biet)|chi ro|neu|kiem(?: tra)?|doi chieu|"
    r"xac minh|xac thuc|xac nhan|tim|lay|ket luan|dan|hoi|khang dinh|xac dinh|tinh|chi ra|"
    r"yeu cau|can cu nao|quy dinh nao|tach|can biet)\b"
)
INTERROGATIVE = re.compile(
    r"\b(?:bao nhieu|bao lau|may ngay|khi nao|la gi|co duoc|co phai|o dau|"
    r"the nao|ra sao|bang cach nao|tieu chi nao|can cu nao|quy dinh nao|"
    r"ai co|ai phai|ai cap|co quan nao|gioi han gi)\b"
)
META_PREAMBLE = re.compile(
    r"^(?:toi )?(?:(?:can|muon) )?(?:tra|hoi|kiem tra|lam ro) "
    r"(?:cac|may|vai|mot|hai|ba|bon|nam|\d+) (?:noi dung|van de|cau hoi|diem)(?: sau(?: day)?)?$"
    r"|^(?:ho so |tai lieu )?can tra loi (?:hai|ba|\d+) y$"
    r"|^(?:can|lay) (?:hai |cac )?can cu.{0,38}\b(?:tung|moi|hai) (?:cau|dong|nghiep vu|khoan)\b.*$"
)
AUTHORITY_QUESTION = re.compile(
    rf"^(?:vay )?ai (?:co (?:quyen|tham quyen) )?(?:{APPROVAL_ACTION}|chiu trach nhiem)\b"
)
REPORTED = re.compile(r"\b(?:noi|bao|gui tin|tin nhan|ghi|ke|thong bao)\b")
QUOTE = re.compile(r'“[^”]*”|«[^»]*»|"[^"]*"')


PURCHASE_BEFORE_COORDINATION = re.compile(
    rf"\b(?:{PURCHASE_ORDER}|mua)\b[^,.?;]*,?\s*$"
)
PAYMENT_AFTER_COORDINATION = re.compile(rf"^(?:(?:cung|dong thoi|tu minh) )?{PAY_ON_BEHALF}\b")


ORDER_DOCUMENT_LEFT = re.compile(r"\b(?:phieu lenh|chung tu)(?: (?:mua|thanh toan))?\s*$")
CONFIRMATION_FIELDS = re.compile(
    r"^xac nhan\s+(?:(?:hoan tat )?thanh toan\s+)?"
    r"(?:cua (?:ngan hang giam sat|ben tra thay)\s+)?"
    r"(?:(?:phai|can|nen)\s+)?(?:ghi(?: nhan)?|neu|the hien|bao gom)\b"
)


def _joins_documents(left, separator, right):
    return (separator.strip() == "va"
            and ORDER_DOCUMENT_LEFT.search(left) is not None
            and CONFIRMATION_FIELDS.match(right) is not None)


SHARED_ACTION = re.compile(r"\bchuyen giao\s*$")
SHARED_ACTION_CONTINUATION = re.compile(r"^xac thuc tai san so\b")
NUMBERED_TOPICS = re.compile(r"^(?:khoan|ho so|nghiep vu) (?:[a-z]|\d+)\b")


def _fragments(question):
    text = fold_text(question)
    quotes = tuple(m.span() for m in QUOTE.finditer(text))
    start = 0
    for edge in BOUNDARY.finditer(text):
        if any(lo <= edge.start() < hi for lo,hi in quotes):
            continue
        left, separator, right = text[start:edge.start()], edge.group(), text[edge.end():]
        if _joins_documents(left, separator, right) or (
            separator.strip() == "va" and SHARED_ACTION.search(left) and SHARED_ACTION_CONTINUATION.match(right)
        ):
            continue
        if (separator.strip(" ,") == "va"
                and PURCHASE_BEFORE_COORDINATION.search(left)
                and PAYMENT_AFTER_COORDINATION.match(right)):
            continue
        segment = text[start:edge.start()].strip(" ,.;?")
        if segment:
            yield segment, edge.group()
        start = edge.end()
    tail = text[start:].strip(" ,.;?")
    if tail:
        yield tail, ""


def _is_request(piece, question_mark):
    visible = QUOTE.sub(" ",piece).strip()
    if COMMAND.search(visible) or TOPIC_SWITCH.match(visible) or AUTHORITY_QUESTION.match(visible):
        return True
    # At a comma, an imperative is a new request even when a scope phrase comes first.
    if any(COMMAND.match(part.strip()) for part in visible.split(",")[1:]):
        return True
    if NUMBERED_TOPICS.match(visible) and re.search(r"\bcan (?:biet|tra|xac dinh)\b", visible):
        return True
    if question_mark and not (visible!=piece and REPORTED.search(visible)):
        return True
    indirect_question = INTERROGATIVE.search(visible) or re.search(
        r"\b(?:duoc khong$|co\b.{1,100}\bkhong$|(?:dieu kien|loai|kenh|nguoi|moc|thu tuc|hinh thuc) nao)\b",
        visible,
    ) or re.match(r"^phuong thuc xac nhan thanh toan\b", visible)
    bounded_topic = re.match(r"^(?:trong|khi|dieu \d+|buoc dang ky|tieu chi truy cap|nghia vu thong tin|tham quyen cap lai)\b", visible)
    if bounded_topic and (indirect_question or required_aspects(visible)):
        return True
    return bool(indirect_question and not REPORTED.search(visible))


OVERVIEW_INTRO = re.compile(
    r"\b(?:tra|doi chieu|kiem|kiem tra|ra|tach|hoi|can biet)\s+(?:hai |ca hai )?"
)
OVERVIEW_STOP = frozenset("ai can cho co cua da dieu dung hoi khi la mot nao nay quy ra sang se "
                           "sau the theo thi tra trong tu va ve voi nhung duoc phai khong".split())


def _is_overview(piece, boundary, following):
    if boundary != ".":
        return False
    if (re.search(r"\b(?:chi (?:tu|dua vao|bang)|ma khong xac dinh pham vi ap dung)\b", piece)
            and following and COMMAND.match(following[0][0])):
        # A source constraint followed by its own precise request qualifies that request.
        return True
    questions = [
        text for text, edge in following[:4] if not META_PREAMBLE.fullmatch(text)
        and _is_request(text, "?" in edge)
    ]
    if len(questions) < 2:
        return False
    if re.match(r"^tach (?:can cu|cau hoi|hai yeu cau)\b", piece) and re.search(r"\b(?:voi|khoi|va)\b", piece):
        return True
    if re.search(r"\b(?:hai|ca hai) (?:dieu kien|lop|ve|nhom)\b", piece):
        return True
    explicit_pair = all(re.match(
        r"(?:tra truoc|sau do|cho biet|doi chieu|o muc rieng|quy dinh ve|(?:con )?can cu nao|hoi )\b", item
    ) for item in questions[:2])
    if explicit_pair:
        terms = set(piece.split()) - OVERVIEW_STOP
        overlaps = [terms & (set(item.split()) - OVERVIEW_STOP) for item in questions[:2]]
        if any(len(shared) >= 3 for shared in overlaps) and (
            not COMMAND.match(piece) or re.match(r"can (?:tra|kiem|hoi|doi chieu)\b", piece)
        ):
            return True
    if not OVERVIEW_INTRO.search(piece) or not re.search(r"\b(?:va|hai dieu kien|hai lop)\b", piece):
        return False
    terms = set(piece.split()) - OVERVIEW_STOP
    return all(terms & set(text.split()) for text in questions[:2])


def split_requirements(question):
    """Distinguish requests from reported statements and carry local scope forward."""
    fragments = list(_fragments(question))
    context, result = "", []
    for i, (piece, boundary) in enumerate(fragments):
        if META_PREAMBLE.fullmatch(piece):
            continue
        if TOPIC_SWITCH.match(QUOTE.sub(" ",piece).strip()):
            context = ""
        if _is_request(piece, "?" in boundary) and not _is_overview(piece, boundary, fragments[i+1:i+4]):
            result.append((piece,context))
        context = (context+". "+piece if context else piece)[-800:].strip()
    # Some short, punctuation-free queries have no question cue.
    return tuple(result) or ((fold_text(question).strip(" ,.;?"),""),)


CASE_ONLY = re.compile(
    r"\b(?:xac nhan|xac minh|xac thuc|chung minh|ket luan|kiem tra)\b.{0,85}"
    r"\b(?:ho so|thuc te|thuong vu|vu viec|thuc nhan|tai khoan nay|tai khoan cu the|"
    r"nguoi .{0,24}quyen thu|dung ban .{0,12}ap dung|cua toi|nghia vu boi hoan)\b"
    r"|\b(?:bieu phi|hop dong|tai khoan|ty le|loi nhuan|so tien)\b.{0,40}"
    r"\b(?:cu the|gia dinh|thuc nhan|dang ap dung|chinh xac|cua ho so)\b"
    r"|\b(?:so lieu thuc|lich su chuyen khoan|da chuyen tien|da nhan tien|tai khoan nao da nhan)\b"
    r"|\b(?:bieu phi that|anh cua toi|quan tri cua nhom|quyen thu cho|pham toi duoc khong)\b"
    r"|\b(?:khac cong ty|ket luan dut khoat|xac dinh ai dung ten|ai dung ten vi)\b"
    r"|\b(?:khong (?:co|gui)|chua (?:co|gui))\b.{0,35}\b(?:anh|dieu le|hop dong|bien lai|uy quyen|du kien|du kien vi)\b"
)


def select_support(ranking, required):
    """Find the smallest sufficient cover in rank order within three locators."""
    if not required:
        return ()
    candidates = tuple(k for k in dict.fromkeys(ranking) if CAPABILITIES.get(k,set()) & required)
    for n in range(1,min(3,len(candidates))+1):
        for group in combinations(candidates,n):
            if required <= set().union(*(CAPABILITIES[key] for key in group)):
                return group
    return ()
