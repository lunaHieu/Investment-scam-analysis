"""Reviewed finite claim vocabulary. No arbitrary source prose is interpolated."""
from eng01.contracts import AllowedClaim
SECTIONS=("suspected_pattern","extracted_evidences","regulatory_comparison","verification_checklist")
_PATTERNS={
"FIN_R01":("Có tín hiệu lời hứa về lợi nhuận cần xem xét.","Hệ thống ghi nhận lời hứa lợi nhuận cần được kiểm tra."),
"FIN_R02":("Có tín hiệu cam kết bảo toàn vốn hoặc bù lỗ.","Cần xem xét phạm vi lời hứa bảo toàn vốn hoặc bù lỗ."),
"FIN_R03":("Có tín hiệu giao quyền hoặc chỉ đạo đầu tư.","Cần kiểm tra phạm vi giao quyền hoặc chỉ đạo đầu tư."),
"FIN_R04":("Có tín hiệu chỉ định bên nhận thanh toán cần kiểm tra.","Cần đối chiếu vai trò của bên nhận thanh toán được chỉ định."),
"FIN_R05":("Có tín hiệu yêu cầu trả thêm tiền để rút cần xem xét.","Cần kiểm tra điều kiện nộp thêm tiền trước khi rút.")
}
def allowed_claims(rule_ids,fact_count):
    pattern=next((r for r in rule_ids if r in _PATTERNS),None)
    if pattern is None:raise ValueError("No reviewed pattern wording")
    supports=tuple(f"E{i+1}" for i in range(fact_count))
    texts=(
        ("pattern",SECTIONS[0],_PATTERNS[pattern],supports),
        ("evidence",SECTIONS[1],("Nhận định dựa trên dữ kiện được cung cấp, không phải xác minh độc lập.",
            "Dữ kiện đầu vào được dùng để xem xét; chúng chưa tự trở thành xác minh độc lập."),supports),
        ("limit",SECTIONS[2],("Phần diễn giải này không xác nhận điều luật áp dụng cho vụ việc.",
            "Không suy kết luận pháp lý chỉ từ phần diễn giải này."),("P_REFERENCE_BOUNDARY",)),
        ("check",SECTIONS[3],("Hãy kiểm tra qua kênh độc lập trước khi thực hiện yêu cầu thanh toán.",
            "Cần đối chiếu thông tin qua kênh độc lập trước khi thanh toán."),("P_PROTECTIVE_CHECK",)))
    return tuple(AllowedClaim(claim_id=cid,section=section,support_ids=ids,
        variants=tuple((f"v{i+1}",text) for i,text in enumerate(variants))) for cid,section,variants,ids in texts)
