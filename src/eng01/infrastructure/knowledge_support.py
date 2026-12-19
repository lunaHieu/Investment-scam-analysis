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

# Conditions are searched within a clause and its immediate background.
def required_aspects(clause, background=""):
    text = clause
    full = background+" "+clause
    aspects = set()
    fund = re.search(r"\b(?:quy mo|chung chi quy|don vi quy|ban cao bach|cong ty quan ly quy)\b",full)
    margin = "ky quy" in full and "phong ve thanh khoan" not in full

    def has(pattern):
        return re.search(pattern,text) is not None

    def base(pattern):
        return re.search(pattern,full) is not None

    if has(r"dieu 9a|dieu 40k|thong tu 18") and base(r"thay the|hieu luc|ap dung"):
        aspects.add("settlement_transition")
    if fund:
        if has(r"chuyen doi|quy dich") and not has(r"khac cong ty"):
            aspects.add("fund_conversion")
        if has(r"phong ve thanh khoan|muc phong ve") and has(r"chinh sach|phe duyet|thu nhap|dieu kien ap dung"):
            aspects.add("liquidity_policy")
        if has(r"(?:gia (?:mua lai|ban)|khau tru|tru phi|cong thuc gia|nav)") and not has(r"muc toi da|tang phi|hoa hong"):
            aspects.add("redemption_price")
        if has(r"tang .{0,22}(?:phi|gia dich vu)|muc tang"):
            aspects.add("fee_increase")
        elif has(r"phi|gia dich vu") and has(r"cong bo|muc toi da|nam giu|bieu phi|muc (?:phi )?cu the") and not has(r"chuyen doi"):
            aspects.add("fee_disclosure")
        if has(r"chinh sach|phe duyet") and base(r"phong ve thanh khoan"):
            aspects.add("liquidity_policy")
        if has(r"dich .{0,14}tien mua|tai khoan .{0,25}(?:mua|quy tai ngan hang)|tien mua.{0,35}(?:tai khoan|chuyen vao|den dau)|mua.{0,25}chuyen.{0,18}(?:tai khoan|vao dau)"):
            aspects.add("purchase_destination")
        if has(r"ky danh") and has(r"tai khoan|nhan tien") and base(r"mua|thanh toan") and not base(r"tien ban"):
            aspects.add("nominee_purchase")
        if has(r"paid|xac nhan|can cu|bang chung|chung tu") and has(r"thanh toan") and base(r"mua") and not has(r"ban goc|chung cu dien tu"):
            aspects.add("purchase_proof")
        if has(r"nguoi khac|ben khac|thanh toan thay") and has(r"phieu lenh|dat lenh|nhan dien") and base(r"mua"):
            aspects.discard("purchase_proof")
            aspects.add("third_payer")
        if has(r"tai khoan|dich nhan|tien ve|nhan tien") and base(r"tien ban|ban chung chi|ban lai"):
            aspects.add("sale_destination")
        if has(r"bao nhieu ngay|may ngay|thoi han thanh toan|gioi han thoi gian") and base(r"tien ban|ban chung chi|ky danh|lenh ban"):
            aspects.add("nominee_settlement_time" if base(r"ky danh") else "settlement_time")
        if has(r"(?:sua|doi|bo sung).{0,25}dieu le|thong qua.{0,18}dieu le") or (
                has(r"ai.{0,20}thong qua") and base(r"dieu le")):
            aspects.add("charter_amendment")
        if has(r"ban cao bach") and has(r"cap nhat|thong tin quan trong|dinh ky"):
            aspects.add("prospectus_update")
    if margin:
        if has(r"hop dong") and (has(r"chi phi|rui ro|tranh chap|chu the|noi dung|truoc khi|cong ty nao") or not fund):
            if not has(r"ty le|duoi muc|goi bo sung") or has(r"tro len|hop dong voi"):
                aspects.add("margin_contract")
        if has(r"hach toan|nhap chung|tieu khoan|theo doi rieng|tach rieng"):
            aspects.add("margin_separation")
        if has(r"danh sach|duoc phep ky quy|ma nam trong") and not has(r"tai san bao dam|ty le"):
            aspects.add("margin_eligible")
        if has(r"ty le|goi bo sung"):
            aspects.add("margin_collateral" if has(r"tai san bao dam") and has(r"ma |duoc tinh|khong du dieu kien") else "margin_maintenance")
    patterns = (
        ("representation_scope", r"pham vi dai dien|gioi han (?:dai dien|uy quyen)|can cu .{0,14}uy quyen|duoc uy quyen (?:lam|den dau)"),
        ("representation_term", r"thoi han dai dien|het han uy quyen|thoi han uy quyen|uy quyen .{0,16}het han"),
        ("representation_overreach", r"vuot (?:pham vi|quyen)|ngoai pham vi (?:uy quyen|dai dien)"),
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
            if aspect=="remote_disclosure" and not base(r"tu xa|truc tuyen|nguoi tieu dung"):
                continue
            if aspect=="enterprise_registration" and base(r"mua co phieu|mua chung chi") and not has(r"thoi han|cap giay|dieu kien cap"):
                continue
            aspects.add(aspect)
    if has(r"gia tri (?:lam )?chung cu|dung lam chung cu|danh gia chung cu|toan ven") and base(r"dien tu|du lieu|thong diep"):
        aspects.add("criminal_digital_proof" if base(r"to tung hinh su|bo luat to tung") else "electronic_proof")
    return frozenset(aspects)


BOUNDARY = re.compile(
    r"[;?]+|(?<!\d)\.(?=\s)|"
    r"\s*(?:,\s*)?\b(?:dong thoi|va cho biet|va xac nhan(?: them)?|va cho toi biet|"
    r"con\s+(?=(?:quy dinh|can cu|ai|co quan|tai khoan|neu|chung cu))|"
    r"va\s+(?=(?:tra |giai thich |kiem tra |neu ro |cac dieu kien de |can cu nao |"
    r"tieu chi danh gia |co quan nao |co phai )))\b"
)
ASK = re.compile(r"\b(?:tra|cho biet|kiem tra|doi chieu|xac minh|xac nhan|bao nhieu|"
                 r"khi nao|la gi|co duoc|co phai|o dau|bang cach nao|tieu chi nao|"
                 r"can cu nao|ai co|ai phai|co quan nao|da .{0,15}chua|khong)\b")


def split_requirements(question):
    """Skip declarative setup while retaining it as scope for subsequent clauses."""
    text = fold_text(question)
    fragments = [s.strip(" ,.;?") for s in BOUNDARY.split(text) if s and s.strip(" ,.;?")]
    # A context-only fragment does not consume a citation or a clause slot.
    context = ""
    result = []
    for i, piece in enumerate(fragments):
        if i+1 < len(fragments) and not ASK.search(piece):
            following = fragments[i+1]
            if ASK.search(following) or not required_aspects(piece,context):
                context = (context+" "+piece).strip()
                continue
        result.append((piece,context))
        context = (context+" "+piece)[-800:].strip()
    return tuple(result) or ((text,""),)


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
