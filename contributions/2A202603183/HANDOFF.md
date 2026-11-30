# Bàn giao cho nhóm A-005

Người phụ trách: **Hoàng Nhật Anh — 2A202603183**. Phần việc theo `TEAM_PLAN.md`: Data, Licensing & Zero-Leakage Lead; trình bày slide 04.

## Các tệp ghép vào repository

| Tệp/thư mục | Nội dung |
|---|---|
| `src/prepare_data.py` | Mã đã có của nhóm, bổ sung TLS, kiểm kích thước, kiểm tham số và chặn chia tập gần trùng |
| `src/audit_data.py` | Xuất audit cho phần việc cá nhân |
| `tests/test_submission_contract.py` | 5 test, bổ sung kiểm file ảnh thực và tính lại pHash xuyên tập |
| `data_manifest.csv` | Bản 150 dòng đã kiểm; nội dung không đổi |
| `data/splits.json`, `dev_gt.json`, `hidden_eval_gt.json` | Bản snapshot 30/120 đã đối chiếu nguồn; nội dung không đổi |
| `contributions/2A202603183/` | Báo cáo cá nhân, lời nói, audit, quyền ảnh và log test |
| `README.md` | Thêm minh chứng phần dữ liệu, điều chỉnh giới hạn pHash/GT |
| `presentation/presentation_script.md` | Điều chỉnh lời nói ở slide 04 |
| `presentation/slides_day16_de_a.html` | Chỉ điều chỉnh chữ ở slide 04; bố cục và các slide khác giữ nguyên |

Gói cá nhân là bản bàn giao để ghép vào project đã có, không phải một project PoC độc lập. Không có ảnh gốc, trọng số hoặc bản annotation COCO đầy đủ trong gói này. Ảnh cục bộ trên máy đã được khôi phục ở `data/raw_subset/` và được Git bỏ qua theo cấu hình repository.

## Bằng chứng đã chuẩn bị

- `evidence/data_audit.json`: 150 SHA-256, 150 pHash, 150 kích thước; seed/thứ tự mẫu; hash các tệp dữ liệu/kết quả hiện tại.
- `evidence/image_integrity.csv`: từng ảnh và giá trị hash đã kiểm.
- `evidence/rebuild_validation.json`: tạo lại manifest, splits và hai GT ở thư mục riêng, so sánh khớp bản nhóm.
- `evidence/guard_validation.json`: từ chối tham số chia tập sai, kích thước không khớp và cặp dev–pool gần trùng trước khi xuất.
- `evidence/pytest.txt`: 5 passed.
- `evidence/license_summary.csv`: phân bố sáu giấy phép.
- `evidence/illustrative_rights.csv`: đối chiếu bốn ảnh minh họa, gồm trạng thái truy xuất nguồn hiện tại.

## Các điểm trưởng nhóm/người phụ trách liên quan cần xem

1. Hai ảnh 225670 và 252716 có giấy phép BY-NC-SA trong metadata COCO, nhưng lần kiểm hiện tại chưa truy xuất được tác giả/trang Flickr. Chưa đánh dấu hoàn tất kiểm chia sẻ hai ảnh này. Cần bổ sung nguồn/ghi công hoặc thay tư liệu khi phân phối hình minh họa.
2. Các chỗ gọi “cụm cảnh pHash độc lập” trong phần kết quả/slide khác nên đổi thành “cụm pHash ước lượng”. Phần cá nhân đã chỉnh README đoạn dữ liệu và slide 04; không tự sửa phần diễn giải của người phụ trách kết quả.
3. `src/target_model.py` có nhánh dự phòng `yolo11n.pt` khi không tìm thấy trọng số `yolo11m.pt`. Người phụ trách mô hình cần bảo đảm bản chạy mới dùng đúng mô hình đã mô tả; audit dữ liệu này không xác minh trọng số của lượt chạy gốc.
4. Kiểm AST không chứng minh lịch sử chưa xem nhãn; tên tệp hidden không phải khóa ACL. Muốn tăng khả năng truy vết cho lần thử tiếp theo, ghi hash cấu hình/đầu vào/danh sách và thời điểm trước khi mở nhãn đánh giá.
5. Chưa ghi nhận demo của người học. Phần bàn giao dùng nhánh `per/hoang-nhat-anh`; nhóm xem lại commit và xác nhận đóng góp thực tế trước khi nộp.

Giữ protocol của nhóm: **A-005; N=150; dev=30; pool=120; seed=16; K=20**. Không chép kết quả từ bộ 139 ảnh của PoC trước sang bài này.
