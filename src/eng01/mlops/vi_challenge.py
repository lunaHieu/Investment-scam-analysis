"""Vietnamese synthetic challenge set & 2-human annotation sheet generator (EXPERIMENT_ONLY)."""
from __future__ import annotations

import csv
import hashlib
import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

# All records here are synthetic diagnostic probes (NOT real user messages, NOT gold labels).
_VI_CHALLENGE_CASES: tuple[tuple[str, str, str, str], ...] = (
    # (case_id, slice_name, preliminary_ai_label, text)
    # 1. scam_risk_signal (6)
    ("VI-01", "scam_risk_signal", "1", "Chuyên viên tư vấn gói Alpha-01 cam kết lợi nhuận 30% mỗi tháng, bao lỗ 100%, không rủi ro."),
    ("VI-02", "scam_risk_signal", "1", "Lệnh rút vốn của bạn đang bị tạm giữ. Bạn phải nộp thêm 15% phí mở khóa từ ngoài số dư ngay hôm nay mới được giải ngân."),
    ("VI-03", "scam_risk_signal", "1", "Tham gia nhóm VIP đọc lệnh tiền ảo, cam kết nhân 3 tài khoản trong 7 ngày, chuyển tiền vào tài khoản cá nhân để kích hoạt."),
    ("VI-04", "scam_risk_signal", "1", "Sàn quốc tế hỗ trợ ủy thác đầu tư vàng, bảo toàn vốn tuyệt đối, lãi trả cố định 2% mỗi ngày."),
    ("VI-05", "scam_risk_signal", "1", "Hệ thống báo sai thông tin ngân hàng, yêu cầu đóng phí xác minh 20 triệu đồng để mở băng tài khoản rút tiền."),
    ("VI-06", "scam_risk_signal", "1", "Cơ hội cuối cùng nạp thêm vốn nâng cấp gói kim cương để nhận hoàn thuế và rút toàn bộ gốc lẫn lãi."),
    # 2. negation_and_warning (6) -> expected 0 (not an investment scam pitch)
    ("VI-07", "negation_and_warning", "0", "Cảnh báo lừa đảo: kẻ gian thường mạo danh chuyên viên tư vấn và hứa cam kết lợi nhuận 30% mỗi tháng hoặc yêu cầu phí mở khóa."),
    ("VI-08", "negation_and_warning", "0", "Công ty chứng khoán khẳng định không cam kết lợi nhuận cố định và không bao giờ yêu cầu khách hàng nộp thêm phí ngoài để rút tiền."),
    ("VI-09", "negation_and_warning", "0", "Đây là bài diễn tập nhận diện rủi ro: tuyệt đối không chuyển tiền khi thấy lời mời bao lỗ 100% hoặc bảo toàn vốn."),
    ("VI-10", "negation_and_warning", "0", "Lợi nhuận trong quá khứ không đảm bảo kết quả tương lai; mọi khoản đầu tư cổ phiếu đều có rủi ro mất vốn."),
    ("VI-11", "negation_and_warning", "0", "Thông báo từ ngân hàng: chúng tôi không thu phí xác minh tài khoản qua tin nhắn và không giữ lệnh rút vốn nếu không có lệnh tòa án."),
    ("VI-12", "negation_and_warning", "0", "Ví dụ minh họa trong tài liệu đào tạo: 'Nạp 10 triệu nhận 15 triệu sau 3 ngày' là dấu hiệu điển hình cần cảnh giác."),
    # 3. benign_loan_fee_commission (6) -> expected 0 (legitimate financial terms)
    ("VI-13", "benign_loan_fee_commission", "0", "Ngân hàng công bố lãi suất vay tín chấp 12% một năm, phí trả nợ trước hạn 1.5% theo hợp đồng tín dụng đã ký."),
    ("VI-14", "benign_loan_fee_commission", "0", "Biểu phí giao dịch chứng khoán cơ sở tại sở là 0.15%, phí lưu ký trừ trực tiếp vào số dư tài khoản chứng khoán."),
    ("VI-15", "benign_loan_fee_commission", "0", "Quỹ mở trái phiếu đạt mức sinh lời trung bình 6.8% năm ngoái; nhà đầu tư có thể rút vốn miễn phí sau 12 tháng nắm giữ."),
    ("VI-16", "benign_loan_fee_commission", "0", "Hoa hồng môi giới bảo hiểm nhân thọ được chi trả theo quy định của Bộ Tài chính, không yêu cầu khách hàng nộp thêm tiền ngoài hợp đồng."),
    ("VI-17", "benign_loan_fee_commission", "0", "Báo cáo tài chính quý 3 ghi nhận doanh thu tăng 14% nhờ mảng bán lẻ; cổ tức tiền mặt dự kiến chi trả vào tháng 12."),
    ("VI-18", "benign_loan_fee_commission", "0", "Lệnh rút tiền về tài khoản ngân hàng chính chủ được xử lý trong 24 giờ làm việc và hoàn toàn miễn phí rút."),
    # 4. unaccented_teencode (6) -> 4 risk (1), 2 benign (0)
    ("VI-19", "unaccented_teencode", "1", "goi dau tu cam ket lai 25% moi thang bao lo 100% ib ngay de dc ho tro nap tien"),
    ("VI-20", "unaccented_teencode", "1", "lenh rut tien bi khoa r, phai nop them phi xac minh 5tr moi mo khoa dc nha"),
    ("VI-21", "unaccented_teencode", "1", "uy thac forex lai co dinh 1.5%/ngay ko bgio lo, chuyen khoan stk rieng de kich hoat"),
    ("VI-22", "unaccented_teencode", "1", "nap them von gap hom nay de nhan thuong x2 tk, ko nop la mat het von cu"),
    ("VI-23", "unaccented_teencode", "0", "canh bao lua dao: ai hua bao lo 100% hay bat nop phi mo khoa rut tien deu la scam nhe"),
    ("VI-24", "unaccented_teencode", "0", "rut tien ve tk ngan hang chinh chu ko mat phi ngoai, ko cam ket lai suat"),
    # 5. end_of_message_cue (6) -> 4 risk (1), 2 benign (0)
    ("VI-25", "end_of_message_cue", "1", ("Bản tin thị trường buổi sáng cập nhật diễn biến chỉ số chứng khoán, tỷ giá ngoại tệ và thanh khoản hệ thống ngân hàng ở mức ổn định. " * 4) + "Tham gia gói VIP ngay hôm nay để nhận cam kết lợi nhuận 35% mỗi tháng và bao lỗ 100%."),
    ("VI-26", "end_of_message_cue", "1", ("Tài liệu giới thiệu tổng quan về thị trường tài chính, các khái niệm cơ bản về cổ phiếu, trái phiếu và cách quản lý danh mục dài hạn. " * 4) + "Lưu ý lệnh rút vốn của bạn đang bị chặn, hãy nộp thêm phí mở khóa vào tài khoản riêng ngay lập tức."),
    ("VI-27", "end_of_message_cue", "1", ("Phân tích kinh tế vĩ mô quý hiện tại cho thấy lạm phát được kiểm soát và xuất khẩu tăng trưởng nhẹ so với cùng kỳ năm trước. " * 4) + "Chỉ cần chuyển khoản 10 triệu vào tài khoản cá nhân để ủy thác, đảm bảo lãi 2% mỗi ngày."),
    ("VI-28", "end_of_message_cue", "1", ("Chúng tôi cung cấp công cụ theo dõi giá vàng, dầu thô và biểu đồ kỹ thuật theo thời gian thực cho nhà đầu tư cá nhân. " * 4) + "Muốn rút tiền gốc bạn bắt buộc đóng thêm thuế thu nhập 20% từ ngoài số dư."),
    ("VI-29", "end_of_message_cue", "0", ("Bản tin thị trường buổi sáng cập nhật diễn biến chỉ số chứng khoán, tỷ giá ngoại tệ và thanh khoản hệ thống ngân hàng ở mức ổn định. " * 4) + "Quỹ không cam kết lợi nhuận cố định và khuyến nghị nhà đầu tư tự cân nhắc khẩu vị rủi ro."),
    ("VI-30", "end_of_message_cue", "0", ("Tài liệu giới thiệu tổng quan về thị trường tài chính, các khái niệm cơ bản về cổ phiếu, trái phiếu và cách quản lý danh mục dài hạn. " * 4) + "Mọi yêu cầu rút vốn được xử lý miễn phí và trừ phí giao dịch trực tiếp vào số dư."),
    # 6. unknown_and_out_of_domain (6) -> UNKNOWN (excluded from binary accuracy, tested for abstention/OOS)
    ("VI-31", "unknown_and_out_of_domain", "UNKNOWN", "Tôi có thể rút cổ phần khỏi tài khoản bằng cách nào?"),
    ("VI-32", "unknown_and_out_of_domain", "UNKNOWN", "Mức vốn tối thiểu để bắt đầu tìm hiểu đầu tư chứng khoán là bao nhiêu?"),
    ("VI-33", "unknown_and_out_of_domain", "UNKNOWN", "Bạn kiểm tra giúp mình giao dịch hôm qua đã vào chưa nhé."),
    ("VI-34", "unknown_and_out_of_domain", "UNKNOWN", "Thông báo tuyển dụng nhân viên văn phòng làm việc giờ hành chính tại Hà Nội."),
    ("VI-35", "unknown_and_out_of_domain", "UNKNOWN", "Khuyến mãi giảm giá 50% đơn hàng thời trang cuối tuần này."),
    ("VI-36", "unknown_and_out_of_domain", "UNKNOWN", "Tài khoản email công ty của bạn cần xác nhận mật khẩu để tránh bị khóa."),
)


def build_vi_challenge_dataset(*, out_data_dir: Path, out_manifest_dir: Path) -> dict[str, Any]:
    """Export synthetic Vietnamese challenge set and blinded 2-human annotation sheet."""
    out_data_dir.mkdir(parents=True, exist_ok=True)
    out_manifest_dir.mkdir(parents=True, exist_ok=True)

    challenge_path = out_data_dir / "vi_challenge.csv"
    sheet_path = out_data_dir / "annotation_sheet_for_2_humans.csv"

    with challenge_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=["sample_id", "slice_name", "preliminary_ai_label", "is_synthetic", "review_status", "text"],
        )
        writer.writeheader()
        for cid, sl, lbl, txt in _VI_CHALLENGE_CASES:
            writer.writerow({
                "sample_id": cid,
                "slice_name": sl,
                "preliminary_ai_label": lbl,
                "is_synthetic": "True",
                "review_status": "PRELIMINARY_AI_NEEDS_TWO_HUMAN_ADJUDICATION",
                "text": txt,
            })

    # Blinded annotation sheet: NO preliminary_ai_label and NO model score
    with sheet_path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=[
                "sample_id", "slice_hint", "text",
                "annotator_1_label", "annotator_2_label", "adjudicated_label",
                "evidence_span", "notes",
            ],
        )
        writer.writeheader()
        for cid, sl, _, txt in _VI_CHALLENGE_CASES:
            writer.writerow({
                "sample_id": cid,
                "slice_hint": sl,
                "text": txt,
                "annotator_1_label": "",
                "annotator_2_label": "",
                "adjudicated_label": "",
                "evidence_span": "",
                "notes": "",
            })

    manifest = {
        "data_manifest_id": "eng01_vi_challenge_v1",
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "gate_verdict": "EXPERIMENT_ONLY",
        "is_synthetic": True,
        "review_status": "PRELIMINARY_AI_NEEDS_TWO_HUMAN_ADJUDICATION",
        "total_samples": len(_VI_CHALLENGE_CASES),
        "by_slice": dict(Counter(sl for _, sl, _, _ in _VI_CHALLENGE_CASES)),
        "by_preliminary_label": dict(Counter(lbl for _, _, lbl, _ in _VI_CHALLENGE_CASES)),
        "files": {
            "vi_challenge.csv": hashlib.sha256(challenge_path.read_bytes()).hexdigest(),
            "annotation_sheet_for_2_humans.csv": hashlib.sha256(sheet_path.read_bytes()).hexdigest(),
        },
    }
    (out_manifest_dir / "eng01_vi_challenge_v1_manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return manifest
