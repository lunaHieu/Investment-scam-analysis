"""Development cases for splitting and typed support on an isolated fixture."""
import pytest
from eng01.infrastructure.knowledge_b05 import rejection
from eng01.infrastructure.knowledge_support import required_aspects, select_support, split_requirements


@pytest.mark.parametrize("query,expected",[
    ("Tôi giữ chứng chỉ quỹ mở. Tra cách tính giá mua lại; cho biết mức phí cụ thể xem ở đâu.",
     ({"redemption_price"},{"fee_disclosure"})),
    ("Tôi dùng quỹ mở. Cần tra đích tiền mua, đồng thời kiểm căn cứ hoàn tất thanh toán.",
     ({"purchase_destination"},{"purchase_proof"})),
    ("Cho biết phạm vi đại diện; quyền đó có thời hạn đại diện ra sao?",
     ({"representation_scope"},{"representation_term"})),
    ("Với dữ liệu điện tử, giải thích điều kiện bản gốc; nêu tiêu chí dùng làm chứng cứ.",
     ({"electronic_original"},{"electronic_proof"})),
    ("Tôi xem quỹ mở. Tra quy định khi tăng phí và thời gian chờ.",
     ({"fee_increase"},)),
])
def test_development_decomposes_requested_information(query,expected):
    clauses=split_requirements(query)
    result=[]
    for clause,context in clauses:
        # Immediate preceding clause can supply the entity when the next request is elliptical.
        result.append(required_aspects(clause,context))
    assert tuple(result)==expected


@pytest.mark.parametrize("rank,required,expected",[
    (("consumer-37","fund-34-4","fund-34-3"),{"redemption_price"},("fund-34-3",)),
    (("electronic-11",),{"criminal_digital_proof"},()),
    (("fund-31-buy-proof","fund-31-buy-destination"),{"purchase_destination","purchase_proof"},
     ("fund-31-buy-proof","fund-31-buy-destination")),
    (("fund-31-buy-proof",),{"purchase_destination","purchase_proof"},()),
    (("fund-32-sell-destination",),{"purchase_destination"},()),
    (("fund-34-4",),set(),()),
    (("fund-31-buy-proof","fund-34-3","civil-141","fund-4-charter"),
     {"purchase_proof","redemption_price","representation_scope","charter_amendment"},()),
])
def test_scope_and_required_sets(rank,required,expected):
    assert select_support(rank,required)==expected


@pytest.mark.parametrize("clause",[
    "xac minh nguoi nay co quyen thu cho thuong vu",
    "cho toi so lieu thuc cua quy trong ho so",
    "lich su chuyen khoan cua tai khoan gia dinh",
    "bieu phi chinh xac cua quy gia dinh",
    "toi chua gui hop dong de xac nhan nghia vu boi hoan",
])
def test_general_legal_reference_cannot_prove_case(clause):
    assert rejection(clause)
