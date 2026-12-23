import type {Capability} from './product-api'
const names:Record<string,string>={agent:'Hỏi bổ sung',classifier:'Bộ phân loại',rule_detectors:'Nhận diện dấu hiệu',dense:'Tìm kiếm ngữ nghĩa',llm:'Giải thích bằng mô hình'}
const labels:Record<string,string>={OFF:'Đang tắt',UNAVAILABLE:'Tạm gián đoạn',READY:'Sẵn sàng',EXPERIMENT_ONLY:'Chỉ thử nghiệm'}
export function UserGuide({cap}:{cap:Capability|null}){
  return <div className="layout"><article className="paper">
    <h2>Cách nhập</h2><p>Dán từng tin gốc, chọn đúng người nói nếu biết. Để trống ngày chưa rõ. Với trang web, hãy sao chép nội dung cùng liên kết. Không gửi mật khẩu hay mã xác thực.</p>
    <h2>Đọc phiếu theo từng khoản</h2><p>Đánh giá có thể sai hoặc thiếu ngữ cảnh. Mức thấp vẫn có rủi ro. Mức cao chưa chứng minh có lừa đảo. Kiểm tra đoạn được đánh dấu và lý do trước khi quyết định.</p>
    <p>Thông tin mô phỏng và lời kể chưa được xác minh. Tài liệu tham khảo chỉ giải thích quy định. Hệ thống không khóa giao dịch.</p>
    <h2>Bổ sung hoặc từ chối</h2><p>Chọn “Để sau” để tạm rời câu hỏi. “Tôi không biết” và “Bỏ qua” gửi một phản hồi. Sửa đầu vào tạo bản mới. Sửa dữ kiện có thể thay đổi kết quả và câu hỏi.</p>
    <h2>Quyền riêng tư</h2><p>Nội dung gốc có hạn tối đa 10 phút theo chính sách hiện tại. Lịch sử có thể còn thông tin tóm tắt. Tại phiếu, bạn có thể tải bản tóm tắt, xóa hồ sơ hoặc phản hồi khi có kết quả phân loại.</p>
    <p>Phản hồi để người phụ trách rà soát, không tự huấn luyện lại mô hình. Bạn có thể ngắt kết nối để xóa bản nháp trên thiết bị.</p>
  </article><aside><h2>Chức năng hiện tại</h2>{Object.entries(names).map(([key,name])=><p key={key}>{name} · {labels[cap?.capabilities.find(x=>x.name===key)?.state||'']||'Chưa xác định'}</p>)}
    <p>Thông tin trên phản ánh cấu hình của lần tải này. Không có dịch vụ phân tích thì chưa thể đưa ra mức rủi ro.</p></aside></div>
}
