# Phần bàn giao của Hoàng Nhật Anh — 2A202603183

Nhóm **A-005**, Day 16, đề A. Bản chuẩn bị ngày **30/11/2026**, dựa trên `TEAM_PLAN.md` của project `K5-L2-DAY16-NguyenBaDuy-2A202603192`, commit gốc `371349b`. Vai trò: **Data, Licensing & Zero-Leakage Lead**. Đây là phần việc trong thử nghiệm **150 ảnh, dev=30, pool=120** của nhóm; không dùng số liệu từ PoC 139 ảnh đã chuẩn bị trước đó.

## Nhiệm vụ được giao

| Đầu việc theo kế hoạch | Tệp bàn giao | Trạng thái đã kiểm |
|---|---|---|
| Chuẩn bị 150 ảnh COCO 2017 validation, seed 16 | `src/prepare_data.py` | Đã khôi phục đúng 150 ảnh, tái tạo dữ liệu trong thư mục kiểm chứng |
| Manifest chuẩn `day16-codex-v1`, đủ 16 cột | `data_manifest.csv` | 150 dòng; 150 SHA-256 thực tế khớp |
| Tách dev/pool, kiểm gần trùng và nhãn | `data/splits.json`, `data/dev_gt.json`, `data/hidden_eval_gt.json` | 30/120, không giao ID, GT khớp nhãn COCO nguồn |
| Kiểm hợp đồng bài nộp và tham chiếu GT | `tests/test_submission_contract.py` | 5 passed; đã bổ sung kiểm checksum/pHash/kích thước |
| Kiểm quyền các ảnh minh họa | `evidence/illustrative_rights.csv` trong thư mục cá nhân | Đã đối chiếu 4 giấy phép trong COCO; 2 nguồn Flickr xác minh được, 2 nguồn cần xem xét tiếp |
| Trình bày slide 04 | `SLIDE_04.md`, slide 04 trong bộ trình chiếu nhóm | Đã chuẩn bị lời nói và Q&A; chưa ghi nhận đã thuyết trình trước lớp |

## Các tệp đã có và phần đã bổ sung

Project nhóm đã có mã chuẩn bị dữ liệu, manifest, splits, GT và kết quả mô hình. Phần bàn giao này **kiểm chứng và bổ sung trên các tệp đó**, không khẳng định một cá nhân đã tự viết toàn bộ mã gốc.

`src/prepare_data.py` được bổ sung đường tải HTTPS từ đúng bucket COCO, giữ xác minh chứng chỉ TLS; kiểm kích thước ảnh so với metadata; kiểm tham số chia tập; dừng trước khi xuất dữ liệu nếu phát hiện cặp dev–pool gần trùng. Các ID, seed, thứ tự mẫu, ngưỡng và nội dung manifest/GT của thử nghiệm hiện tại được giữ nguyên. Tên cụm `scene-*` được giữ để tương thích; docstring đã nói rõ đó là cụm pHash ước lượng.

`tests/test_submission_contract.py` vẫn có 5 bài kiểm theo kế hoạch, nhưng kiểm sâu hơn: SHA-256 đúng định dạng và khớp tệp khi có ảnh cục bộ; pHash/kích thước khớp metadata; manifest/splits/GT cùng tập ID; tính lại 3.600 khoảng cách pHash xuyên tập; selected.csv đúng 40 dòng với hai phương pháp hợp lệ. Kiểm tham chiếu GT vẫn là phân tích mã nguồn AST, không mô phỏng khóa quyền truy cập.

Tệp mới `src/audit_data.py` xuất báo cáo và bảng minh chứng của phần dữ liệu. Các sửa diễn giải trong README và slide 04 giới hạn ở dữ liệu/quyền/chống rò rỉ, phù hợp vai trò được giao.

## Kết quả kiểm chứng thực tế

| Phép kiểm | Kết quả |
|---|---:|
| Ảnh nguồn COCO trong bản annotations | 5.000 |
| Mẫu lấy theo seed 16 | 150, đúng ID và thứ tự của nhóm |
| Dev / pool | 30 / 120 |
| Manifest | 16 cột, 150 sample_id duy nhất |
| SHA-256 khớp ảnh thực | 150/150 |
| Kích thước ảnh khớp nguồn | 150/150 |
| pHash khớp metadata nhóm | 150/150 |
| Cặp dev–pool đã kiểm | 3.600 |
| Cặp có pHash Hamming ≤4 | 0 |
| Khoảng cách pHash xuyên tập nhỏ nhất | 16 |
| GT dev/pool tái tạo từ annotations COCO | Khớp cả hai tệp |
| Tái tạo manifest và splits trong thư mục riêng | Khớp dữ liệu gốc của nhóm |
| Bộ test hợp đồng | 5 passed |

Nguồn máy đọc được: `evidence/data_audit.json`, `evidence/image_integrity.csv`, `evidence/rebuild_validation.json`, `evidence/pytest.txt`. Môi trường kiểm trên máy này: Python **3.13.0**, pytest **9.0.2**; không dùng phiên bản Python 3.14 ghi trong môi trường chạy gốc của nhóm làm phiên bản kiểm hiện tại.

SHA-256 file annotations nguồn: `e8c7f7908f1d7278341fae127d0da654f102f11bd7b21d8aeefa635b8c810b6f`. Ảnh được tải từ cùng bucket COCO qua HTTPS. Việc chạy lại phần chuẩn bị được chuyển đầu ra sang thư mục kiểm chứng, không ghi đè dữ liệu hoặc danh sách đã chọn trong project.

## Quyền sử dụng

| Giấy phép trong metadata COCO | Số ảnh | Cờ share_allowed theo chính sách nhóm |
|---|---:|---|
| CC BY 2.0 | 28 | yes |
| CC BY-SA 2.0 | 11 | yes |
| CC BY-NC 2.0 | 22 | review |
| CC BY-NC-SA 2.0 | 48 | review |
| CC BY-NC-ND 2.0 | 33 | no |
| CC BY-ND 2.0 | 8 | no |
| **Tổng** | **150** | **39 yes /70 review /41 no** |

`rights_status=allowed` trong manifest hiện có được nhóm dùng cho mục đích `lab`; không suy ra tất cả ảnh được chia sẻ công khai, sửa đổi hoặc sử dụng thương mại. Cờ `share_allowed` là chính sách phân loại của nhóm, không phải xác nhận pháp lý cho mọi bối cảnh.

Theo [COCO Terms of Use](https://github.com/cocodataset/cocodataset.github.io/blob/master/dataset/termsofuse.htm), nhãn thuộc COCO Consortium, CC BY 4.0; bản quyền ảnh thuộc nguồn ảnh riêng. Khi chia sẻ bản biến đổi, cần ghi tác giả, nguồn, giấy phép và thao tác đã thực hiện; NC giới hạn mục đích thương mại, SA yêu cầu chia sẻ theo điều khoản tương ứng. Nguồn chính thức: [CC BY-NC 2.0](https://creativecommons.org/licenses/by-nc/2.0/), [CC BY-NC-SA 2.0](https://creativecommons.org/licenses/by-nc-sa/2.0/).

Bốn ảnh minh họa đang dùng trong bài nhóm:

| COCO ID | Giấy phép trong COCO | Kiểm Flickr hiện tại |
|---|---|---|
| 374545 | BY 2.0 | Cùng giấy phép, tác giả IrisDragon |
| 411754 | BY-NC 2.0 | Cùng giấy phép, tác giả PDQuesnell |
| 225670 | BY-NC-SA 2.0 | Chưa truy xuất được tác giả/trang gốc; giữ trạng thái cần xem xét |
| 252716 | BY-NC-SA 2.0 | Chưa truy xuất được tác giả/trang gốc; giữ trạng thái cần xem xét |

Không có ND trong metadata bốn ảnh; điều đó chưa đủ để kết luận đã hoàn tất mọi điều kiện chia sẻ. Bảng đầy đủ có URL nguồn, tên tác giả đã truy xuất được và trạng thái tại `evidence/illustrative_rights.csv`. Việc nguồn không truy cập được không tự chứng minh giấy phép lịch sử đã mất hiệu lực. Phần việc còn lại khi nhóm phân phối hình minh họa là xác minh/ghi công nguồn hai ảnh trên hoặc nhờ người phụ trách hình thay tư liệu phù hợp.

## Chống rò rỉ nhãn: điều đã và chưa chứng minh

`dev_gt.json` chỉ chứa 30 ID dev; `hidden_eval_gt.json` chỉ chứa 120 ID pool. `target_model.py` và `methods.py` không có tham chiếu trực tiếp tới nhãn pool theo phép kiểm AST hiện tại. Audit này đọc nhãn pool để **đối chiếu cấu trúc và bản xuất từ nguồn**, không dùng để chọn lại ảnh.

Tệp có tên hidden không đồng nghĩa được khóa bằng quyền hệ điều hành. Kiểm AST và hash hiện tại cũng không chứng minh được lịch sử rằng chưa ai xem nhãn trước lần chạy gốc. Báo cáo chỉ ghi đúng mức kiểm soát đã thực hiện; không dùng từ “đảm bảo tuyệt đối không rò rỉ”. Tương tự, 0 cặp gần trùng theo pHash không chứng minh các cảnh độc lập hoàn toàn.

## Cài và chạy phần việc cá nhân

Đứng tại gốc repository, dùng môi trường Python riêng:

```powershell
python -m venv .venv-data
.\.venv-data\Scripts\python.exe -m pip install -r contributions/2A202603183/requirements-data.txt
.\.venv-data\Scripts\python.exe -m src.prepare_data --seed 16 --total 150 --dev-size 30
.\.venv-data\Scripts\python.exe -m pytest -q tests/test_submission_contract.py
.\.venv-data\Scripts\python.exe -m src.audit_data
```

Lệnh chuẩn bị dữ liệu có thể tải ảnh/annotations và ghi lại manifest/GT; chỉ chạy khi cần dựng lại dữ liệu theo cấu hình nhóm. Trên checkout đã khôi phục ảnh, demo kiểm chứng nhanh chỉ cần chạy hai lệnh cuối. Thêm `--online-credits` vào audit để kiểm lại Flickr; không có tùy chọn này thì báo cáo không khẳng định đã kiểm nguồn trực tuyến mới. Lưu bản audit đã bàn giao trước khi chạy lại vì trạng thái truy cập nguồn có thể thay đổi.

Môi trường tối thiểu ở trên phục vụ dữ liệu/test, không đủ để chạy CLIP, DINOv2 hay YOLO. Muốn chạy toàn bộ PoC, dùng `requirements.txt` của nhóm. Thử nghiệm mô hình và kết quả 17/20 vẫn thuộc phần tích hợp của nhóm; lần kiểm này không chạy lại detector hoặc embedding.

## Bàn giao và phần cần nhóm làm tiếp

- Đã chuẩn bị mã dữ liệu, manifest, splits, hai tệp GT, bộ test, audit và lời trình bày slide 04. Các file kết quả chọn ảnh và nhãn hiện có không bị thay đổi.
- Ảnh gốc được giữ cục bộ tại `data/raw_subset/`, đã được `.gitignore` loại khỏi Git. Gói bàn giao cá nhân không chứa ảnh gốc hoặc trọng số.
- Mục README/kịch bản/slide 04 đã chỉnh cách diễn đạt về pHash và kiểm soát nhãn. Sau tích hợp, phần kết quả và kế hoạch nhóm cũng đã đồng bộ thành “cụm pHash ước lượng”; cảnh báo fallback sai model đã được Cường xử lý ở commit `3acf9e7`. Các giới hạn kiểm AST và hai nguồn ảnh minh họa chưa xác minh vẫn được giữ rõ trong hồ sơ.
- Chưa ghi nhận người học đã demo hoặc thuyết trình trước lớp. Nội dung kiểm chứng và hồ sơ này được chuẩn bị với sự hỗ trợ của Codex; nhóm tự xác nhận đóng góp và nội dung trình bày khi nộp.
- Nhánh bàn giao cá nhân: `per/hoang-nhat-anh`. Nhóm kiểm tra commit và trạng thái đồng bộ trên nhánh này khi tích hợp.
