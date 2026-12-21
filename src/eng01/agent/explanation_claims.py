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

_REVIEWED_TOPICS={'FIN_R06': 'cơ chế tuyển người và hoa hồng', 'FIN_R07': 'yêu cầu khai sai mục đích thanh toán', 'OBS_R01': 'điều kiện rút tiền được nêu', 'OBS_R02': 'điều kiện gây áp lực thanh toán', 'OBS_R03': 'đường cài đặt ứng dụng', 'OBS_R04': 'lời tự nhận đại diện tổ chức', 'OBS_R05': 'cách dùng số dư hoặc lợi nhuận làm căn cứ chào mời', 'OBS_R06': 'lời kể về một lần rút tiền thành công', 'OBS_R07': 'điều kiện trả trước để thu hồi tiền', 'OBS_R08': 'quyền phân bổ tài sản được chào mời', 'OBS_R09': 'yêu cầu hạn chế kiểm chứng qua kênh độc lập', 'OBS_R10': 'thay đổi bên nhận trong chỉ dẫn thanh toán', 'REL_R01': 'quan hệ giữa lời hứa và điều kiện phát sinh sau đó', 'REL_R02': 'trình tự tạo tin tưởng trước yêu cầu thanh toán', 'REL_R03': 'quan hệ đại diện của bên nhận được chỉ định', 'REL_R04': 'các nghĩa vụ nộp tiền lặp theo cùng khoản', 'T01': 'lịch sử từng chuyển cho bên nhận', 'T02': 'số tiền yêu cầu so với lịch sử', 'T03': 'độ phủ lịch sử và bên nhận chưa từng chuyển', 'T04': 'tham chiếu cảnh báo có hiệu lực', 'T05': 'bên nhận mới so với giao dịch trước', 'T06': 'giao dịch gần đây cùng khoản', 'URL_R01': 'quan hệ thương hiệu tự nhận và tên miền', 'URL_R02': 'thuộc tính tên miền cấp cao', 'URL_R03': 'cấu trúc tên miền con', 'URL_R04': 'liên kết rút gọn', 'CTX_R01': 'nguồn tiếp cận và vai trò người liên hệ', 'CTX_R02': 'phạm vi lời hứa bảo toàn vốn', 'CTX_R03': 'nguồn cài đặt ứng dụng', 'CTX_R04': 'thời điểm và áp lực thanh toán', 'CTX_R05': 'căn cứ xác nhận thẩm quyền độc lập', 'CTX_R06': 'vai trò bên nhận tiền', 'CTX_R07': 'nguồn tiền trả thêm hoặc khấu trừ khi rút'}
for _code,_topic in _REVIEWED_TOPICS.items():
    _prefix='Trong dữ liệu mô phỏng, cần kiểm tra ' if _code.startswith('T') else 'Cần kiểm tra '
    _PATTERNS[_code]=(_prefix+_topic+'.',_prefix+_topic+' qua nguồn phù hợp.')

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
