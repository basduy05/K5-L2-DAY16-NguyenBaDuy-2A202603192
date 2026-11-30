# Kịch Bản Thuyết Trình Nhóm 4 Người — Day 16 · Đề A

> **Đề tài:** Khai Thác Lỗi Bỏ Sót Người Nhỏ Trong Kho Ảnh Chưa Gán Nhãn (`schema: day16-codex-v1`, `track: A`)
> **Nhóm thực hiện:** `A-005` — **Nguyễn Bá Duy** (`2A202603192`) · **Hoàng Nhật Anh** (`2A202603183`) · **Nguyễn Đức Cường** (`2A202603040`) · **Phạm Mạnh Hùng** (`2A202603240`)
> **Slide trình chiếu:** [slides_day16_de_a.html](slides_day16_de_a.html) (Nhấn `F` để toàn màn hình, `←/→` hoặc `Space` để chuyển slide, phím `1`–`9`, `0` để nhảy nhanh tới slide 1–10).

---

## Bảng Phân Bổ Thời Gian & Người Trình Bày

| Slide | Nội dung | Người trình bày | Demo nhanh (7 phút) | Thuyết trình đầy đủ (12 phút) |
| :---: | :--- | :--- | :---: | :---: |
| **01** | Bìa & Phân công 4 thành viên | **Nguyễn Bá Duy (`2A202603192`)** | `00:00 – 00:30` | `00:00 – 00:45` |
| **02** | Vấn đề, định nghĩa lỗi & giả thuyết $H_1$ | **Nguyễn Bá Duy (`2A202603192`)** | `00:30 – 01:15` | `00:45 – 02:00` |
| **03** | Cơ sở nghiên cứu `[R03, D2, R06, R10, R26]` | **Nguyễn Bá Duy (`2A202603192`)** | `01:15 – 02:00` | `02:00 – 03:15` |
| **04** | Dữ liệu 150 ảnh, bản quyền & Zero-Leakage | **Hoàng Nhật Anh (`2A202603183`)** | `02:00 – 02:50` | `03:15 – 04:45` |
| **05** | Kiến trúc PoC & 5 nhánh đối chứng ($K=20$) | **Nguyễn Đức Cường (`2A202603040`)** | `02:50 – 03:40` | `04:45 – 06:00` |
| **06** | Kết quả định lượng (`17/20 = 85.0%`) | **Phạm Mạnh Hùng (`2A202603240`)** | `03:40 – 04:30` | `06:00 – 07:15` |
| **07** | Ablation Study & độ bất ổn Random 5-seed | **Đức Cường (`2A202603040`) & Mạnh Hùng (`2A202603240`)** | `04:30 – 05:15` | `07:15 – 08:30` |
| **08** | Minh chứng trực quan 4 ca (`374545`..`252716`) | **Phạm Mạnh Hùng (`2A202603240`)** | `05:15 – 06:05` | `08:30 – 09:45` |
| **09** | Giới hạn PoC & lộ trình tiếp theo | **Bá Duy (`2A202603192`) & Mạnh Hùng (`2A202603240`)** | `06:05 – 06:35` | `09:45 – 11:00` |
| **10** | Đóng góp nhóm & Live Demo 1 lệnh | **Cả nhóm A-005** | `06:35 – 07:00` | `11:00 – 12:00` |

---

## Lời Thoại Chi Tiết Từng Slide (Verbatim Script)

### SLIDE 01: Bìa & Giới Thiệu Nhóm (Nguyễn Bá Duy — `2A202603192`)
> "Xin chào giảng viên và các bạn. Nhóm chúng em là **Nhóm A-005**, thực hiện **Đề A của Day 16: Khai thác lỗi bỏ sót người nhỏ trong kho ảnh chưa gán nhãn**.
> Nhóm gồm 4 thành viên phụ trách 4 mảng song song: **Nguyễn Bá Duy (`2A202603192`)** nghiên cứu phương pháp và giả thuyết; **Hoàng Nhật Anh (`2A202603183`)** quản trị dữ liệu, giấy phép và chống rò rỉ nhãn; **Nguyễn Đức Cường (`2A202603040`)** triển khai PoC và các nhánh đối chứng; và **Phạm Mạnh Hùng (`2A202603240`)** phụ trách kiểm chứng độc lập, phân tích lỗi và trình bày. Sau đây em xin bắt đầu từ định nghĩa vấn đề."
- *Action Cue:* Mở toàn màn hình (`F`), chuyển sang Slide 02.


### Bổ sung mở đầu Slide 02 — Bản chất và việc cần thực hiện (30–45 giây)

> "Bài lab này giải quyết câu hỏi: nếu chỉ có thời gian kiểm tra 20 ảnh, làm sao tìm được nhiều ảnh có người nhỏ bị detector bỏ sót hơn chọn ngẫu nhiên? Nhóm cần định nghĩa lỗi, chuẩn bị dữ liệu, chọn ảnh mà chưa dùng nhãn pool, chốt danh sách rồi xác minh bằng nhãn chuẩn. Repo đã có pipeline và kết quả nên thao tác chạy lại phục vụ kiểm chứng; phần báo cáo phải giải thích cách chọn ảnh, ý nghĩa số liệu và các ca đúng, sai. Bài hiện tại chưa huấn luyện lại detector. Con số 85% là tỷ lệ chọn trúng ảnh có lỗi, không phải độ chính xác của detector."

### SLIDE 02: Vấn Đề & Giả Thuyết (Nguyễn Bá Duy — `2A202603192`)
> "Trên thực tế, các detector nhẹ chạy ở biên như **SSDlite320 MobileNetV3** resize ảnh đầu vào về `320×320`, nên rất dễ bỏ sót người đứng xa hoặc có kích thước nhỏ.
> Như phần mô phỏng trực tiếp bên phải: ở **ảnh gốc**, cả người đứng gần và người ở xa (`18×28 px`) đều rõ ràng. Nhưng khi qua lưới thô `10×10` của **SSDlite320**, người ở xa bị nén gọn vào chưa tới một ô đặc trưng, khiến điểm tin cậy tụt xuống `0.11` và bị **bỏ sót hoàn toàn**; trong khi **YOLO11m** ở lưới mịn hơn vẫn phát hiện được với `0.74`, tạo ra tín hiệu bất đồng.
> Để đo lường minh bạch theo Slide 51, nhóm chốt cứng định nghĩa trước khi chạy: một đối tượng `person` không phải `iscrowd` được tính là **người nhỏ** khi diện tích bounding box nhỏ hơn `32 × 32 = 1024 px²`. Một ảnh chứa **lỗi mục tiêu** khi có ít nhất 1 người nhỏ như vậy bị `SSDlite320` bỏ sót tại ngưỡng `conf >= 0.30` và `IoU >= 0.50`."
- *Action Cue:* Nhấn lần lượt 3 nút trên mô phỏng góc phải: `1. Ảnh gốc` → `2. SSDlite320 (320×320)` → `3. Auxiliary YOLO11m (640)`.

### SLIDE 03: Cơ Sở Nghiên Cứu Kỹ Thuật (Nguyễn Bá Duy — `2A202603192`)
> "Để trả lời câu hỏi này, nhóm đối chiếu các nguồn kỹ thuật trong danh mục tham khảo `[R03, D2, R06, R10, R26]`:
> Thứ nhất, **Slide 58 & tài liệu FiftyOne `[R10]`** gợi ý phương pháp `Embedding-MaxSim`: lấy vector đặc trưng chuẩn hóa L2 và xếp hạng theo độ tương đồng cosine cực đại với các ảnh lỗi mẫu ở tập phát triển.
> Thứ hai, nhóm so sánh giữa **CLIP `[R06]`** (mạnh về ngữ nghĩa cảnh) và **DINOv2 `[D2]`** (học tự giám sát). Cả hai nhánh dùng embedding toàn ảnh. `[D2]` là nguồn DINOv2 nhóm bổ sung; `[R04]` trong slide giảng viên nói về DINOv3.
> Thứ ba, lấy cảm hứng từ **Wang & Zhao CVPR 2025 `[R03]`**, nhóm đề xuất nhánh **Small-Box Disagreement**: dùng bất đồng giữa Target Model (`SSDlite320`) và một Auxiliary Detector mạnh hơn (`YOLO11m`) chỉ trên các box kích thước nhỏ `< 1024 px²`, kết hợp lọc trùng lặp bằng `pHash`.
> Tiếp theo, xin mời bạn **Hoàng Nhật Anh** trình bày phần dữ liệu và kiểm soát quyền sử dụng."

### SLIDE 04: Dữ Liệu, Bản Quyền & Chống Rò Rỉ Nhãn (Hoàng Nhật Anh — `2A202603183`)
> "Về dữ liệu, nhóm trích mẫu ngẫu nhiên tái lập được với `seed = 16` gồm **150 ảnh** từ `5.000` ảnh hợp lệ của **COCO 2017 `validation`**.
> Tập được chia thành **30 ảnh dev** và **120 ảnh pool**. Em đã kiểm lại đủ **150 checksum**, kích thước và pHash; tái tạo manifest và hai tệp GT cũng khớp dữ liệu nhóm. Trong **3.600 cặp dev–pool**, không có cặp nào đạt ngưỡng gần trùng `pHash <= 4`; kết quả này chưa chứng minh các cảnh hoàn toàn độc lập.
> Nhãn pool được tách trong `data/hidden_eval_gt.json`. Kiểm AST không tìm thấy tham chiếu nhãn pool trong hai mô-đun suy luận và chọn ảnh; đây là kiểm soát ở mức mã nguồn, không phải khóa truy cập hệ điều hành.
> Manifest đủ 16 cột. Theo chính sách nhóm, **39 ảnh có cờ yes, 70 review, 41 no** khi chia sẻ. Bốn ảnh minh họa không có điều khoản ND theo metadata COCO; hiện em xác minh được tác giả và giấy phép của 2 ảnh trên Flickr, 2 ảnh còn lại cần kiểm tra thêm nguồn trước khi chia sẻ. Mời **Nguyễn Đức Cường** trình bày phần triển khai."
- *Action Cue:* Nhấn chuyển giữa `Baseline Random (14%)` → `DINOv2 MaxSim (35%)` → `Proposed Disagreement (85%)` để minh họa cơ chế khóa GT trước khi mở kiểm chứng.


### Bổ sung Slide 05 — Thuyết minh sơ đồ luồng (45–60 giây)

> "Xin đọc sơ đồ từ trái sang phải. 150 ảnh được chia thành 30 ảnh dev và 120 ảnh pool. Trên dev, nhóm dùng SSDlite và nhãn dev tìm được bốn ảnh lỗi mẫu. Các ảnh mẫu này làm truy vấn cho CLIP và DINOv2. Trên pool, nhóm dùng ảnh thô để chạy năm cách chọn: Random, CLIP, DINOv2, Disagreement và Hybrid. Riêng Disagreement so sánh dự đoán SSDlite với YOLO; Hybrid kết hợp CLIP với Disagreement và lọc gần trùng bằng pHash. Mỗi cách chốt danh sách 20 ảnh, rồi bước đánh giá mới dùng nhãn pool để xác minh. Đầu ra là tỷ lệ trúng lỗi, chênh lệch với random và hình phân tích. Nhãn pool được tách khỏi bước chọn theo quy trình, không phải khóa quyền truy cập hệ điều hành."

**Thao tác:** Chỉ nhánh dev phía trên → pool phía dưới → năm cách chọn → danh sách K=20 → mũi tên GT chỉ đi vào đánh giá. Slide có thể cuộn dọc để xem bảng chi tiết bên dưới.

**Giải thích demo:** `python -m src.evaluate --k 20` tính lại số liệu từ dự đoán và danh sách đã lưu, đồng thời ghi lại minh chứng. `python -m pytest -q tests/test_submission_contract.py` kiểm ràng buộc. Hai lệnh này không chạy suy luận mới. Bước `src.methods` cũng có thể tái sử dụng cache; chỉ gọi là chạy mới mô hình khi thực sự trích xuất lại dự đoán/embedding.

**Thời lượng bổ sung:** khoảng 75–105 giây cho hai đoạn mới. Nếu giữ mốc 7 phút, dùng mỗi đoạn 1–2 câu và rút ngắn phần liệt kê phương pháp. Số slide giữ nguyên 10.

### SLIDE 05: Kiến Trúc PoC & 5 Nhánh Đối Chứng (Nguyễn Đức Cường — `2A202603040`)
> "Để so sánh cùng điều kiện, cả 5 nhánh đều chạy trên **cùng 120 ảnh `pool`**, **cùng ngân sách `K = 20` ảnh** và không đọc nhãn `pool`:
> - Nhánh 1 là **Baseline chọn ngẫu nhiên**: nhóm chạy tổng cộng 5 seeds (`16..20`), bao gồm `seed=16` để đo độ dao động.
> - Nhánh 2 và 3 là **Embedding MaxSim** theo Slide 58, lần lượt dùng **CLIP** và **DINOv2** so với 4 ảnh `seed_errors`.
> - Nhánh 4 là **Hybrid Fusion + pHash Dedup**, trộn điểm CLIP và Disagreement với `alpha = 0.50` rồi lọc trùng.
> - Nhánh 5 là **Proposed: Small-Box Disagreement** — tính tổng độ tin cậy các box `person` nhỏ `< 1024 px²` mà `YOLO11m` phát hiện (`conf >= 0.35`) nhưng `SSDlite320` bỏ sót (`IoU < 0.50`). Khi YOLO không có khung nhỏ đủ ngưỡng, dùng điểm dự phòng từ khung nhỏ SSDlite trong `[0.10, 0.30)`. Hai nguồn xếp chung theo điểm.
> Mời **Phạm Mạnh Hùng** trình bày kết quả thực đo."

### SLIDE 06: Kết Quả Định Lượng (Phạm Mạnh Hùng — `2A202603240`)
> "Trong 120 ảnh ứng viên có 18 ảnh chứa ít nhất một người nhỏ mà SSDlite320 bỏ sót. Với ngân sách xem 20 ảnh, chọn ngẫu nhiên ở seed 16 tìm được 2 ảnh. Trung bình 5 seed là 14%.
> Small-Box Disagreement tìm được 17 trong 20 ảnh đã chọn, tức 85%, cao hơn trung bình ngẫu nhiên 71 điểm phần trăm. Nhìn trên toàn kho, danh sách tìm được 17 trong 18 ảnh có lỗi. Tổng số người nhỏ bị bỏ sót trong các ảnh đã chọn là 88."

### SLIDE 07: Phát Hiện Quan Trọng Từ Ablation Study (Nguyễn Đức Cường & Phạm Mạnh Hùng)
> *(Đức Cường):* "Nhìn vào biểu đồ số lượng đối tượng người nhỏ thu hồi được và độ dao động 5-seed, ta thấy Random dao động rất mạnh từ `5%` đến `25%`. Trong khi đó `Proposed Disagreement` thu hồi tới **88 đối tượng người nhỏ bị bỏ sót**, so với chỉ **11** ở Random (`seed=16`)."
> *(Mạnh Hùng):* "Hybrid đạt 14/20, còn Disagreement đạt 17/20. Đối chiếu hai danh sách cho thấy Hybrid thay 5 ảnh. Cả 5 ảnh được thêm đều không có lỗi mục tiêu, trong khi 3 trong 5 ảnh bị loại có lỗi. Kết quả này mô tả nhánh trộn điểm kết hợp pHash trong chính thử nghiệm của nhóm."

### SLIDE 08: Minh Chứng Trực Quan & Phân Tích Ca Sai (Phạm Mạnh Hùng — `2A202603240`)
> "Khung xanh lá đánh dấu người nhỏ bị bỏ sót. Khung đỏ là dự đoán SSDlite320 đạt ngưỡng 0,30.
> - Hai ảnh ở hạng 1 và 2 có lần lượt 13 và 3 người nhỏ bị bỏ sót. Nhãn COCO ghi tổng cộng 13 và 5 người trong hai ảnh.
> - Ảnh chú chó ở hạng 18 có 0 người theo nhãn COCO. YOLO11m không trả về khung người. Ảnh được đưa vào danh sách do điểm dự phòng 0,4652 từ các khung nhỏ có độ tin cậy thấp của SSDlite320.
> - Ảnh cuối có 2 người nhỏ bị SSDlite320 bỏ sót. Hai khung nhỏ của YOLO11m có điểm khoảng 0,31 và 0,16, đều dưới ngưỡng 0,35. Ảnh có điểm xếp hạng 0 và nằm ngoài Top 20."
- *Thao tác:* Bấm lần lượt bốn thẻ ca trên slide để mở từng ảnh. Nút **Xem lưới cả 4 ca** hiển thị ảnh tổng hợp.

### SLIDE 09: Giới Hạn & Bước Tiếp Theo (Nguyễn Bá Duy & Phạm Mạnh Hùng)
> *(Bá Duy):* "Nhóm xin giữ nguyên tắc trung thực theo Slide 51: PoC này mới chứng minh khả năng **chọn đúng ảnh lỗi từ kho chưa gán nhãn**, **chưa huấn luyện lại** `SSDlite320` nên chưa kết luận về mức tăng recall sau retrain. Ngoài ra, tập COCO là ảnh tĩnh tổng quát, vẫn có domain gap so với ảnh camera xe thực tế."
> *(Mạnh Hùng):* "Ở lượt tiếp theo, nhóm sẽ thử ưu tiên ảnh có khung YOLO nhỏ bị SSDlite320 bỏ qua và dùng DINOv2 để bổ sung nếu còn thiếu ảnh trong ngân sách 20. Sau khi rà lại nhãn của 17 ảnh đã tìm được, nhóm có thể huấn luyện lại và đo recall trên một tập kiểm tra độc lập."

### SLIDE 10: Kết Luận & Live Demo (Cả nhóm A-005)
> "Trong repo nhóm có `submission.json`, `data_manifest.csv`, `evidence/selected.csv` và bảng so sánh các phương pháp. Nhóm sẽ chấm lại danh sách đã lưu và chạy 5 kiểm thử của bài nộp."
- *Thao tác:* Mở terminal tại thư mục gốc repo. Chạy `python -m src.evaluate --k 20 --metrics-only`, sau đó chạy `python -m pytest -q tests/test_submission_contract.py`.

---

## Bộ Câu Hỏi Phản Biện Dự Phòng (Q&A — Slide 55)

1. **Hỏi: Vì sao dùng `YOLO11m` làm Auxiliary mà không tính đây là rò rỉ nhãn?**
   - *Đáp (Hoàng Nhật Anh / Nguyễn Đức Cường):* YOLO11m tạo dự đoán từ ảnh. Bước xếp hạng dùng dự đoán đó và chỉ dùng nhãn ở tập phát triển cho các nhánh embedding. Nhãn của kho ứng viên được đọc ở bước chấm danh sách đã lưu.
2. **Hỏi: Nếu trong thực tế chưa có sẵn một detector mạnh hơn thì nhóm làm thế nào?**
   - *Đáp (Nguyễn Bá Duy):* Khi không có Auxiliary detector, nhóm vẫn có nhánh **DINOv2 Embedding MaxSim** (chỉ cần 4 ảnh lỗi mẫu từ `seed_dev`), đạt `7/20 = 35.0%` (`+21.0 pp`, gấp `2.5×` trung bình Random 5-seed).
3. **Hỏi: Làm sao đảm bảo các bạn không chỉnh ngưỡng `conf` / `IoU` hay `alpha` sau khi xem kết quả tập `pool`?**
   - *Đáp (Nguyễn Đức Cường / Phạm Mạnh Hùng):* Các ngưỡng được ghi trong `src/config.py`. Demo đọc danh sách đã lưu và chấm một lần với nhãn thật. Nếu cần chứng minh thứ tự của lần chạy mới, nhóm sẽ lưu dấu thời gian và mã băm của cấu hình cùng danh sách trước khi mở nhãn.
4. **Hỏi: Chạy lại một bước ngay tại chỗ để chứng minh không bịa số liệu?**
   - *Đáp (Nguyễn Đức Cường):* Chạy `python -m src.evaluate --k 20 --metrics-only` để chấm lại từ danh sách, dự đoán và nhãn đã lưu. Kết quả là `18/120 (15.00%)` trên toàn kho, `2/20 (10.00%)` ở seed 16 và `17/20 (85.00%)` ở Proposed. Sau đó chạy `python -m pytest -q tests/test_submission_contract.py`.
