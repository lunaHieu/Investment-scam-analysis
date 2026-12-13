# ADR-004 — Calibration và fusion có kiểm chứng

Ngày: 13/12/2026. Trạng thái: **Decided cho quy trình; calibrator/fusion winner PENDING_EVALUATION**. Liên quan: [ADR-001](001-classification.md), [protocol](README.md).

## Bối cảnh

Tên Dynamic Meta-Fusion trong nguồn chưa định nghĩa được cách học trọng số động. Cộng tay điểm rules, đổi trọng số khi HIGH rồi gọi kết quả là calibrated probability có thể phá calibration và đếm trùng tín hiệu. ADD-01 cấm rules nâng trực tiếp số P1 và tách rule severity khỏi xác suất.

## Quyết định

- Với M1: đối chứng raw LR probability, **Platt/sigmoid**, **Isotonic** trên cùng split. Sigmoid là calibrator thử đầu khi dữ liệu calibration hạn chế, không mặc định phát hành nó nếu chưa đo.
- Với encoder: thử temperature scaling trên logits như một đối chứng có tên rõ nếu framework được duyệt hỗ trợ; không thêm dependency chỉ vì có trong shortlist. Không lẫn probability đầu ra với logit khi fit.
- Không mặc định Isotonic tốt nhất. Hướng dẫn scikit-learn lưu ý tính dễ overfit của Isotonic ở mẫu nhỏ và yêu cầu dữ liệu calibration độc lập với classifier. [Probability calibration](https://scikit-learn.org/stable/modules/calibration.html).
- Fusion mốc là mô hình tốt nhất chạy riêng, **F0**. Challenger **F1** là logistic meta-model từ predictions out-of-fold hoặc tập fusion riêng của STAT/ENC; rule features chỉ là biến học có định nghĩa/version và ablation riêng. Không sử dụng predictions in-sample, test labels, KN similarity hoặc CTX/user answers hậu nghiệm làm feature P1.
- Metadata split phải chứng minh meta-model và calibrator không học trên prediction leakage. Mô hình cuối sau refit phải có calibration protocol tương ứng; không giữ calibrator từ một mô hình khác rồi đổi version cho khớp tên.
- Thiếu nhánh: dùng release/profile riêng đã đánh giá hoặc trả unavailable, không đặt prediction=0 và tự phân phối lại trọng số. M4 thiếu ENC phải đặt tên biến thể đúng ADD-01.

## Chọn và triển khai

Đánh giá Brier/log-loss, reliability curve và ECE có binning cố định; ECE đơn lẻ không quyết định thắng. Báo cả ranking/classification và risk–coverage sau abstention; đo FPR/recall ở operating point đã khóa. Chấp nhận F1 chỉ khi cải thiện có căn cứ so F0 và đáp ứng latency/tài nguyên; không cần fusion chỉ để đủ tên kiến trúc.

Giữ policy hiện hành 0,42/0,58/0,80 và semantics HIGH/WARNING trong runtime. Rà threshold trên validation là bước đánh giá riêng, đổi threshold/severity/logic phải có policy version và tests mới. Không dùng việc viết ADR để tuyên bố các ngưỡng hiện tại tối ưu hoặc phát hành policy khác.

Artifact phát hành phải pin model/calibration/preprocessing/policy/data/split versions và hash. ABSTAINED vẫn không có P2 số; P2 delta CTX là heuristic riêng, không đi qua calibrator để hợp thức hóa thành xác suất. Không train hoặc thay runtime trong lần review này.
