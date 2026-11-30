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
| **03** | Cơ sở nghiên cứu `[R03, R04, R06, R10, R26]` | **Nguyễn Bá Duy (`2A202603192`)** | `01:15 – 02:00` | `02:00 – 03:15` |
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
> "Để trả lời câu hỏi này, nhóm đã đọc và đối chiếu 4 nguồn kỹ thuật trong danh mục tham khảo `[R03, R04, R06, R10, R26]`:
> Thứ nhất, **Slide 58 & tài liệu FiftyOne `[R10]`** gợi ý phương pháp `Embedding-MaxSim`: lấy vector đặc trưng chuẩn hóa L2 và xếp hạng theo độ tương đồng cosine cực đại với các ảnh lỗi mẫu ở tập phát triển.
> Thứ hai, nhóm so sánh giữa **CLIP `[R06]`** (mạnh về ngữ nghĩa cảnh) và **DINOv2 `[R04]`** (học tự giám sát, giữ cấu trúc không gian tốt hơn).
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
> "Để chứng minh công bằng, cả 5 nhánh đều chạy trên **cùng 120 ảnh `pool`**, **cùng ngân sách `K = 20` ảnh** và không đọc nhãn `pool`:
> - Nhánh 1 là **Baseline chọn ngẫu nhiên**: nhóm chạy tổng cộng 5 seeds (`16..20`), bao gồm `seed=16` để đo độ dao động.
> - Nhánh 2 và 3 là **Embedding MaxSim** theo Slide 58, lần lượt dùng **CLIP** và **DINOv2** so với 4 ảnh `seed_errors`.
> - Nhánh 4 là **Hybrid Fusion + pHash Dedup**, trộn điểm CLIP và Disagreement với `alpha = 0.50` rồi lọc trùng.
> - Nhánh 5 là **Proposed: Small-Box Disagreement** — tính tổng độ tin cậy các box `person` nhỏ `< 1024 px²` mà `YOLO11m` phát hiện (`conf >= 0.35`) nhưng `SSDlite320` bỏ sót (`IoU < 0.50`).
> Mời **Phạm Mạnh Hùng** trình bày kết quả thực đo."

### SLIDE 06: Kết Quả Định Lượng (Phạm Mạnh Hùng — `2A202603240`)
> "Khi mở khóa `hidden_eval_gt.json` để kiểm chứng độc lập, tỷ lệ nền chứa lỗi trong 120 ảnh `pool` là `18/120`, tức `15.0%`.
> - **Random Baseline** với `seed=16` chỉ trúng **2/20 ảnh (`10.0%`)**; trung bình trên 5 seeds đạt **2.8/20 (`14.0% ± 7.35%`)**.
> - **CLIP MaxSim** nâng lên **5/20 (`25.0%`)**, tăng `+11.0` điểm phần trăm.
> - **DINOv2 MaxSim** đạt **7/20 (`35.0%`)**, tăng `+21.0` điểm phần trăm.
> - Đặc biệt, phương pháp đề xuất **Small-Box Disagreement** trúng **17/20 ảnh (`85.0%`)** — thu hồi gần như trọn vẹn `17/18` ảnh lỗi có trong toàn kho, vượt **+71.0 điểm phần trăm** (gấp `6.07×`) so với trung bình Random 5-seed, đồng thời giữ `20/20` cụm cảnh pHash độc lập."

### SLIDE 07: Phát Hiện Quan Trọng Từ Ablation Study (Nguyễn Đức Cường & Phạm Mạnh Hùng)
> *(Đức Cường):* "Nhìn vào biểu đồ số lượng đối tượng người nhỏ thu hồi được và độ dao động 5-seed, ta thấy Random dao động rất mạnh từ `5%` đến `25%`. Trong khi đó `Proposed Disagreement` thu hồi tới **88 đối tượng người nhỏ bị bỏ sót**, so với chỉ **11** ở Random (`seed=16`)."
> *(Mạnh Hùng):* "Một phát hiện rất giá trị của nhánh Ablation là: khi trộn đều `50% CLIP + 50% Disagreement` (`Hybrid`), kết quả lại tụt từ `85%` xuống `70% (14/20)`. Lý do là vì CLIP dựa vào 4 ảnh mẫu ngoài trời nên đã kéo vào 3 ảnh có cảnh tương tự nhưng không chứa người nhỏ, đẩy 3 ca bất đồng thực sự ra khỏi Top 20."

### SLIDE 08: Minh Chứng Trực Quan & Phân Tích Ca Sai (Phạm Mạnh Hùng — `2A202603240`)
> "Trên màn hình là 4 ca thực tế được trích từ `evidence/figures/error_analysis_examples.png`, với khung **xanh lá** là người nhỏ bị bỏ sót và khung **đỏ** là dự đoán của `SSDlite320`:
> - Hai ảnh trên là **True Hit** ở rank 1 và rank 2 của Proposed: ảnh công viên `coco-val-374545` có tới `13/13` người nhỏ bị `SSDlite320` bỏ sót hoàn toàn; ảnh `coco-val-411754` bỏ sót `3` người nhỏ cuối hành lang.
> - Ảnh dưới bên trái là **ca sai False Alarm** (`coco-val-225670`, rank 18): chú chó đen nhảy qua hồ bơi không có người nào trong GT, nhưng chi tiết khán đài và biển chữ nhỏ làm `YOLO11m` sinh false positive kích thước nhỏ, trong khi `SSDlite320` cũng nhận nhầm chú chó thành người.
> - Ảnh dưới bên phải là **ca bị bỏ sót** (`coco-val-252716`): có `2` người cực nhỏ sát đường chân trời bị cả `SSDlite320` lẫn `YOLO11m` bỏ sót nên tín hiệu bất đồng bằng 0."
- *Action Cue:* Bấm lần lượt từng thẻ ca `1 → 2 → 3 → 4` bên phải để khung định vị phóng chiếu đúng góc ảnh tương ứng.

### SLIDE 09: Giới Hạn & Bước Tiếp Theo (Nguyễn Bá Duy & Phạm Mạnh Hùng)
> *(Bá Duy):* "Nhóm xin giữ nguyên tắc trung thực theo Slide 51: PoC này mới chứng minh khả năng **chọn đúng ảnh lỗi từ kho chưa gán nhãn**, **chưa huấn luyện lại** `SSDlite320` nên chưa kết luận về mức tăng recall sau retrain. Ngoài ra, tập COCO là ảnh tĩnh tổng quát, vẫn có domain gap so với ảnh camera xe thực tế."
> *(Mạnh Hùng):* "Trong bước tiếp theo, nhóm đề xuất: (1) chuyển từ trộn tuyến tính sang lọc 2 tầng — ưu tiên `Disagreement > 0` trước rồi mới bổ sung bằng `DINOv2`; (2) đưa 17 ảnh lỗi vừa khai thác vào CVAT/AutoCVAT để gán nhãn và đo lại recall trên một tập kiểm tra độc lập sau fine-tune."

### SLIDE 10: Kết Luận & Live Demo (Cả nhóm A-005)
> "Toàn bộ sản phẩm nộp đã được đóng gói đúng chuẩn `day16-codex-v1` trong thư mục `A/` gồm `submission.json`, `data_manifest.csv`, `evidence/selected.csv`, bảng Ablation và bộ test tự động đạt `5/5 passed`. Bây giờ nhóm xin chạy lại trực tiếp lệnh đánh giá và kiểm thử hợp đồng dữ liệu trước lớp, và sẵn sàng trả lời câu hỏi phản biện ạ!"
- *Action Cue:* Mở terminal tại thư mục `A/` và chạy `python -m src.evaluate --k 20; pytest -q tests/test_submission_contract.py`.

---

## Bộ Câu Hỏi Phản Biện Dự Phòng (Q&A — Slide 55)

1. **Hỏi: Vì sao dùng `YOLO11m` làm Auxiliary mà không tính đây là rò rỉ nhãn?**
   - *Đáp (Hoàng Nhật Anh / Nguyễn Đức Cường):* Vì `YOLO11m` chỉ suy luận trên **ảnh thô** (không hề đọc tệp nhãn `hidden_eval_gt.json`), tương tự kỹ thuật *teacher-student disagreement* hoặc *ensemble disagreement* trên kho chưa gán nhãn ngoài thực tế. Tuy nhiên, như đã phân tích ở ca `coco-val-225670`, bất đồng cũng có thể sinh False Alarm nếu chính Auxiliary detector nhận nhầm.
2. **Hỏi: Nếu trong thực tế chưa có sẵn một detector mạnh hơn thì nhóm làm thế nào?**
   - *Đáp (Nguyễn Bá Duy):* Khi không có Auxiliary detector, nhóm vẫn có nhánh **DINOv2 Embedding MaxSim** (chỉ cần 4 ảnh lỗi mẫu từ `seed_dev`), đạt `7/20 = 35.0%` (`+21.0 pp`, gấp `2.5×` trung bình Random 5-seed).
3. **Hỏi: Làm sao đảm bảo các bạn không chỉnh ngưỡng `conf` / `IoU` hay `alpha` sau khi xem kết quả tập `pool`?**
   - *Đáp (Nguyễn Đức Cường / Phạm Mạnh Hùng):* Toàn bộ tham số (`seed=16`, `small_area_px2=1024.0`, `target_conf=0.30`, `iou_match=0.50`, `k=20`, `alpha=0.50`) được khóa trong `src/config.py` trước khi mở `hidden_eval_gt.json`; minh chứng rõ nhất là `Hybrid (alpha=0.50)` cho kết quả `70%` thấp hơn `85%` nhưng nhóm vẫn giữ nguyên và giải thích trung thực trong phần Ablation.
4. **Hỏi: Chạy lại một bước ngay tại chỗ để chứng minh không bịa số liệu?**
   - *Đáp (Nguyễn Đức Cường):* Chạy `python -m src.evaluate --k 20; pytest -q tests/test_submission_contract.py` — in ra đúng `18/120 (15.00%)`, `Baseline 2/20 (10.00%)`, `5-seed mean 2.8/20 (14.00% ± 7.35%)`, `Proposed 17/20 (85.00%)`, và `5 passed`.
