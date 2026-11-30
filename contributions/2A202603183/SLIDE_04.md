# Slide 04 — Hoàng Nhật Anh, 2A202603183

Vai trò được giao trong TEAM_PLAN: dữ liệu, giấy phép, kiểm soát nhãn và hợp đồng nộp bài.

## Bản nói ngắn khoảng 50–60 giây

“Phần em phụ trách là dữ liệu, giấy phép và kiểm soát nhãn. Nhóm lấy 150 ảnh COCO validation theo seed 16, chia 30 dev và 120 pool. Em đã kiểm lại đủ 150 checksum, kích thước và pHash; tái tạo manifest và hai file GT cũng khớp dữ liệu nhóm.

Trong 3.600 cặp dev–pool, không có cặp pHash gần trùng ở ngưỡng Hamming 4. Đây là kiểm gần trùng, chưa chứng minh cảnh độc lập.

Manifest có đủ 16 cột, với 39 ảnh có cờ chia sẻ yes, 70 review và 41 no theo chính sách nhóm. Nhãn pool được tách riêng; kiểm AST không tìm thấy tham chiếu nhãn pool trong mã suy luận và chọn ảnh. Bộ test đạt 5 passed. Hai ảnh minh họa còn cần xác minh thêm tác giả và nguồn trước khi chia sẻ. Em xin chuyển sang phần triển khai của bạn Cường.”

## Bản nói đầy đủ khoảng 90 giây

“Em là Hoàng Nhật Anh, mã học viên 2A202603183, phụ trách phần dữ liệu, quyền sử dụng và kiểm soát nhãn.

Dữ liệu của nhóm gồm 150 ảnh lấy ngẫu nhiên từ 5.000 ảnh COCO 2017 validation, dùng seed 16. Tập được chia thành 30 ảnh phát triển và 120 ảnh ứng viên. Nhóm dùng tập dev để tìm các ảnh lỗi mẫu; nhãn pool được tách riêng trong hidden_eval_gt.json.

Em đã khôi phục đúng 150 ảnh theo ID và kiểm lại SHA-256, kích thước cùng pHash. Cả 150 ảnh đều khớp dữ liệu nhóm. Khi tái tạo phần chuẩn bị dữ liệu trong thư mục riêng, manifest, splits và hai file GT cũng khớp. Trong 3.600 cặp ảnh giữa dev và pool, không có cặp đạt ngưỡng pHash Hamming nhỏ hơn hoặc bằng 4; khoảng cách nhỏ nhất là 16. Các cụm pHash chỉ là ước lượng gần trùng, không coi là bằng chứng những cảnh hoàn toàn độc lập.

Manifest giữ đúng 16 cột. Chính sách nhóm ghi yes cho 39 ảnh, review cho 70 ảnh có điều kiện phi thương mại và no cho 41 ảnh NoDerivs. Với bốn ảnh minh họa, metadata COCO không có ND, nhưng hiện mới xác minh trực tiếp được tác giả và giấy phép của hai ảnh; hai ảnh còn lại cần kiểm tra thêm nguồn khi chia sẻ.

Về nhãn, kiểm AST không tìm thấy tham chiếu GT pool trong hai mô-đun suy luận và chọn ảnh. Em không gọi đây là khóa quyền truy cập hệ điều hành. Bộ test hợp đồng đã chạy đạt 5 passed. Sau đây mời bạn Cường trình bày cách chọn ảnh.”

## Demo nhanh phần cá nhân

1. Mở `data_manifest.csv`: chỉ 3 cột dễ xem trước là `sample_id`, `role`, `share_allowed`; chỉ ra các trường SHA-256 và giấy phép.
2. Mở `contributions/2A202603183/evidence/data_audit.json`: `sha256_pass=150`, `phash_pass=150`, `cross_split_pairs_checked=3600`, `cross_split_near_duplicates_le4=0`.
3. Chạy `python -m pytest -q tests/test_submission_contract.py` bằng môi trường đã cài, xem `5 passed`.
4. Khi hỏi quyền ảnh, mở `evidence/illustrative_rights.csv` trong thư mục cá nhân; không nói hai nguồn chưa xác minh đã được duyệt hoàn toàn.

## Câu hỏi thường gặp

**Vì sao dùng 150 ảnh, không phải 139 ảnh của bản chuẩn bị cũ?**

Đây là protocol của nhóm A-005, seed 16, 30 dev và 120 pool. Bản 139 ảnh là một PoC khác, có quy tắc lọc quyền và cách chọn mẫu khác; không ghép số liệu hai thử nghiệm.

**0 cặp pHash gần trùng có chứng minh độc lập cảnh không?**

Không. Nó chỉ cho biết không có cặp thỏa ngưỡng kiểm này. COCO trong bản xuất đang dùng không có ID cảnh đủ tin cậy để kết luận độc lập cảnh.

**Tệp hidden_eval_gt.json có thực sự bị khóa không?**

Hiện tệp được tách riêng và mã chọn ảnh không tham chiếu nó theo kiểm AST. Chưa có khóa quyền hệ điều hành hoặc bằng chứng thời gian chống sửa. Audit hiện tại đọc GT để kiểm bản xuất, không dùng để sửa thứ hạng.

**YOLO đọc ảnh pool có phải là lộ nhãn không?**

Suy luận trên ảnh thô là đầu vào hợp lệ của phương pháp. Nhãn thật của pool là thông tin cần cách ly khỏi bước chọn ảnh. Muốn chứng minh mạnh hơn cần ghi nhận đầu vào, hash danh sách và trình tự chọn/đánh giá ngay từ đầu.

**Vì sao rights_status là allowed nhưng share_allowed vẫn review/no?**

Manifest hiện tại dùng allowed cho phạm vi lab. Việc được xử lý trong bối cảnh đó và việc phân phối ảnh gốc/bản sửa đổi là những quyền cần kiểm riêng. Không suy từ allowed ra quyền công khai hoặc thương mại.

**Những gì đã được chạy lại?**

Đã tải/kiểm đúng 150 ảnh, tái tạo dữ liệu trong thư mục kiểm chứng, kiểm bản xuất GT, kiểm 3.600 cặp pHash và chạy 5 bài test. Chưa chạy lại detector, CLIP hoặc DINOv2 trong phần bàn giao cá nhân.
