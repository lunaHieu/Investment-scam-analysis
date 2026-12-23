"""Behavioral checks for structured B05 demands and citation-independent alignment."""
from datetime import date
from eng01.infrastructure.knowledge_b05 import rejection
from eng01.infrastructure.knowledge_requirements import identify_requirements, attach_support
from scripts.score_b05_requirements import score_requirements, align_requirements

DAY = date(2026,4,1)


def test_offsets_preserve_original_unicode():
    text = "Tra hình thức tố giác bằng lời."
    item, = identify_requirements(text, DAY, rejection)
    assert text[item.source_start:item.source_end] == item.text
    assert item.text == "Tra hình thức tố giác bằng lời"
    assert item.evidence_kind == "LEGAL_RULE"


def test_enumeration_uses_original_spans_and_excludes_lead():
    text = "Hồ sơ cần hai ý. (1) Tra hình thức tố giác bằng lời? (2) Tra nơi tiếp nhận tố giác?"
    a,b = identify_requirements(text, DAY, rejection)
    assert a.text.startswith("Tra hình thức")
    assert b.text.startswith("Tra nơi")
    assert text[b.source_start:b.source_end] == b.text


def test_case_record_is_not_satisfied_by_a_general_statute():
    text = "Xác định ngày thực tế công ty đã gửi báo cáo trong hồ sơ này."
    item, = identify_requirements(text, DAY, rejection)
    assert item.evidence_kind == "CASE_RECORD"
    assert attach_support((item,),("fund-4-charter",),{"fund-4-charter":{"effective_from":"2026-02-12"}})[0].citation_ids == ()


def test_each_requirement_can_use_the_same_candidate_generator():
    text = "(1) Tra hình thức tố giác bằng lời? (2) Tra nơi tiếp nhận tố giác?"
    requirements = identify_requirements(text,DAY,rejection)
    docs = {key:{"effective_from":"2018-01-01"} for key in ("procedure-144","procedure-145")}
    a,b = attach_support(requirements, iter(docs), docs)
    assert a.citation_ids == ("procedure-144",)
    assert b.citation_ids == ("procedure-145",)


def test_reordering_does_not_lose_supported_demands():
    expected = [{"requirement":"hình thức tố giác bằng lời","sufficient_sets":[["p144"]]},
                {"requirement":"cơ quan tiếp nhận tố giác","sufficient_sets":[["p145"]]}]
    actual = [{"text":"cơ quan tiếp nhận tố giác","citation_ids":["p145"]},
              {"text":"hình thức tố giác bằng lời","citation_ids":["p144"]}]
    assert score_requirements(expected,actual)["supported_status"] == "FULL"


def test_extra_demand_is_reported_even_if_true_demands_are_supported():
    expected = [{"requirement":"hình thức tố giác bằng lời","sufficient_sets":[["p144"]]}]
    actual = [{"text":"hình thức tố giác bằng lời","citation_ids":["p144"]},{"text":"câu dẫn hồ sơ","citation_ids":[]}]
    result = score_requirements(expected,actual)
    assert result["supported_status"] == "PARTIAL"
    assert result["extra_requirements"] == (1,)


def test_matching_cannot_use_gold_citations_to_gain_credit():
    expected = [{"requirement":"ngày thực tế nộp báo cáo","sufficient_sets":[]}]
    actual = [{"text":"thời hạn quy định báo cáo","citation_ids":["fund-4-charter"]}]
    assert not align_requirements(expected,actual)["pairs"]


def test_declared_product_scope_must_match():
    expected = [{"requirement":"tài khoản nhận tiền","subject":"quy a","sufficient_sets":[["x"]]}]
    actual = [{"text":"tài khoản nhận tiền","subject":"quy b","citation_ids":["x"]}]
    assert not align_requirements(expected,actual)["pairs"]


def test_structured_requirements_reach_the_normal_retriever_entrypoint(monkeypatch):
    from eng01.infrastructure.knowledge_b05 import B05Retrieval, Hit
    from scripts.evaluate_b05_block_c import reviewed
    _, _, chunks, sources = reviewed()
    adapter = B05Retrieval(None, chunks=chunks, sources=sources, rights=lambda: frozenset(sources),
                          mode="R0_FTS", corpus_digest="test")
    def ranked(question, day, docs, until, requirements):
        return (Hit("procedure-144",1), Hit("procedure-145",.9)), "R0_FTS", None
    monkeypatch.setattr(adapter,"_rank",ranked)
    text = "(1) Tra hình thức tố giác bằng lời? (2) Tra nơi tiếp nhận tố giác?"
    a,b = adapter.evaluate_requirements(text,DAY)
    assert a.requirement.source_start < b.requirement.source_start
    assert a.citation_ids == ("procedure-144",)
    assert b.citation_ids == ("procedure-145",)
    assert len(adapter.search(text,DAY).citations) == 2


def test_scorer_exact_requires_real_sufficient_support():
    result = score_requirements(
        [{"requirement":"hình thức tố giác bằng lời","sufficient_sets":[["p144"]]}],
        [{"text":"hình thức tố giác bằng lời","citation_ids":[]}],
    )
    assert result["exact"] is False


def test_missing_product_document_cannot_gain_a_reference_citation():
    text = "Mức phí trong phụ lục riêng của khách bị thiếu là bao nhiêu?"
    req, = identify_requirements(text,DAY,rejection)
    assert req.evidence_kind == "PRODUCT_TERMS"
    assert not attach_support((req,),("fund-34-4",),{"fund-34-4":{"effective_from":"2026-02-12"}})[0].citation_ids
