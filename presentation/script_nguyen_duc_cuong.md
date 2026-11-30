# Script thuyết trình — Nguyễn Đức Cường (`2A202603040`)

Vai trò: **PoC & Baseline Engineering Lead**. Phụ trách Slide 05 (trên màn hình ghi `04 / KIẾN TRÚC
POC`), nửa đầu Slide 07 (`06 / ABLATION`), live demo ở Slide 10, và trả lời phản biện kỹ thuật.

Tổng thời gian nói: khoảng **2 phút 30 giây** (bản 12 phút). Bản demo nhanh 7 phút: chỉ đọc các câu in **đậm**.

Mọi số liệu dưới đây đều chạy lại được bằng `python -m src.run_all`. Phần phân tích tầng tín hiệu và
Hybrid lấy từ `evidence/method_signal_breakdown.csv` và `evidence/hybrid_vs_proposed_swap.csv`.

---

## SLIDE 05 — Kiến trúc PoC và 5 nhánh đối chứng (khoảng 1 phút 15 giây)

*Nhận lời từ Nhật Anh: "Mời Nguyễn Đức Cường trình bày phần triển khai."*

> "Cảm ơn Nhật Anh. Em là Cường, phụ trách phần triển khai PoC.
>
> **Nguyên tắc đầu tiên của bọn em là so sánh công bằng: cả 5 nhánh chạy trên cùng 120 ảnh pool, cùng
> ngân sách K bằng 20 ảnh, và không nhánh nào được đọc nhãn của pool.** Điều này có kiểm chứng tự động:
> test AST quét `target_model.py` và `methods.py`, đảm bảo hai file này không bao giờ nhắc tới
> `hidden_eval_gt.json`."

*[Chỉ vào bảng, đi từ trên xuống.]*

> "Năm nhánh là:
> - **Nhánh 1, Random:** đối chứng chính với seed 16. Bọn em chạy thêm seed 16 đến 20 để thấy random
>   dao động thế nào.
> - **Nhánh 2 và 3, CLIP và DINOv2:** làm đúng theo Slide 58 của bài giảng. Lấy embedding chuẩn hóa L2
>   của ảnh pool, tính cosine với 4 ảnh lỗi mẫu tìm được ở tập dev, rồi xếp theo giá trị lớn nhất.
> - **Nhánh 4, Hybrid:** trộn nửa điểm CLIP với nửa điểm Disagreement, rồi lọc ảnh gần trùng bằng pHash.
> - **Nhánh 5, Proposed, là phương pháp chính: Small-Box Disagreement.** Ý tưởng rất đơn giản. Bọn em
>   cho một detector mạnh hơn là YOLO11m chạy song song với SSDlite. **Nếu YOLO11m thấy một người nhỏ
>   dưới 32 nhân 32 pixel mà SSDlite không có box nào khớp, đó chính là một ca có khả năng bị bỏ sót.**
>   Điểm của ảnh là tổng độ tin cậy các box như vậy."

*[Chỉ vào ba dòng ghi chú cuối slide.]*

> "Về tái lập: **toàn bộ pipeline chạy lại bằng một lệnh, `python -m src.run_all`, trên CPU thường,
> không cần GPU, không retrain.** Tham số được khóa trong `config.py` trước khi mở nhãn. Em đã thử trên
> một bản clone sạch, chạy lại cả bốn model từ đầu: **shortlist của cả 5 nhánh trùng tuyệt đối với bản
> nộp.** Trong lúc thử, em còn phát hiện và sửa một lỗi: máy nào không có file `yolo11m.pt` thì code cũ
> âm thầm chuyển sang `yolo11n`, một model khác. Bây giờ code luôn tải đúng `yolo11m`.
>
> Selected.csv có 40 dòng, ứng với 38 ảnh khác nhau, và tất cả đều thuộc pool.
>
> Mời Mạnh Hùng trình bày kết quả đo được."

> ⚠️ **Đính chính trên slide:** dòng "Toàn bộ **41** mẫu selected.csv" là **sai**. Thực tế là 40 dòng,
> 38 ảnh khác nhau. Nhờ Hùng sửa trong `slides_day16_de_a.html`. Nếu chưa kịp sửa thì nói câu đính chính
> ở trên.

---

## SLIDE 07 — Ablation và độ ổn định (phần của Cường, khoảng 1 phút)

*Nhận lời sau Slide 06 của Hùng.*

> "Em xin đi vào phần ablation, tức là bóc từng thành phần ra để xem cái gì thực sự tạo ra kết quả.
>
> **Phát hiện thứ nhất: random rất bất ổn.** Cùng 120 ảnh, chỉ đổi seed từ 16 đến 20, số ảnh trúng nhảy
> từ 1 lên 5 trên 20, tức từ 5% đến 25%. Trung bình là 14%, lệch chuẩn 7,35 điểm. Nên nếu chỉ so với
> một lần random thì rất dễ kết luận sai.
>
> **Phát hiện thứ hai: Proposed không chỉ trúng nhiều ảnh hơn mà còn gom được nhiều người nhỏ hơn.**
> Hai mươi ảnh của Proposed chứa 88 người nhỏ bị bỏ sót. Random seed 16 chỉ có 11, gấp 8 lần. CLIP được
> 34, DINOv2 được 36."

*[Phần bổ sung, chỉ nói nếu còn thời gian (khoảng 20 giây). Đây là phân tích riêng của Cường.]*

> "Em còn tách Proposed theo nguồn tín hiệu. **Mười tám ảnh lấy điểm từ bất đồng thật giữa hai detector
> thì đúng 17.** Hai ảnh cuối danh sách, rank 18 và 20, lấy điểm từ nhánh dự phòng, tức độ không chắc
> của SSDlite khi YOLO không thấy người nhỏ nào, và cả hai đều sai. Toàn pool chỉ có 18 ảnh có bất đồng,
> và chúng chứa 17 trên 18 ảnh lỗi. Nghĩa là tín hiệu bất đồng vừa chính xác vừa gần như đủ.
>
> Phát hiện thứ ba, về Hybrid, xin mời Hùng."

> ⚠️ **Gửi Hùng (câu về Hybrid ở nửa sau Slide 07):** slide ghi "kéo vào **3** ảnh". Chính xác là Hybrid
> **đổi 5 ảnh**: thêm 5 ảnh sai (`080273`, `008899`, `451879`, `239773`, `410510`) và bỏ 3 ảnh đúng
> (`135902`, `469192`, `157767`) cùng 2 ảnh sai, nên **mất ròng 3 hit** (17 → 14). pHash không lọc ảnh
> nào (mọi nhánh đều có 20/20 cụm), nên toàn bộ mức giảm là do CLIP.

---

## SLIDE 10 — Live demo một lệnh (khoảng 15 giây nói, chạy khoảng 5 giây)

Chuẩn bị trước: mở sẵn terminal ở thư mục repo, đã activate venv, đã có ảnh trong `data/raw_subset/`.

```powershell
$env:PYTHONUTF8 = "1"
python -m src.evaluate --k 20; python -m src.analyze_methods; pytest -q tests/test_submission_contract.py
```

> "Bây giờ em chạy lại phần đánh giá ngay tại chỗ. Nó in ra tỷ lệ nền 18 trên 120, random 2 trên 20,
> Proposed 17 trên 20, bảng tách tầng tín hiệu, và 5 test đều pass. Toàn bộ pipeline từ đầu thì là
> `python -m src.run_all`, khoảng một phút rưỡi."

Nếu giảng viên yêu cầu chạy lại từ model: `python -m src.run_all --fresh` (CPU khoảng 5–10 phút; nói
trước là sẽ mất vài phút).

---

## Phản biện kỹ thuật — Cường trả lời

**1. "Dùng YOLO11m có phải là gian lận, như kiểu dùng nhãn không?"**
> "Dạ không. YOLO11m chỉ chạy trên ảnh thô, không đọc file nhãn nào. Ngoài thực tế, team ML thường có
> sẵn một model lớn hơn hoặc một phiên bản mới hơn. Dùng bất đồng giữa hai model để chọn dữ liệu là kỹ
> thuật phổ biến. Test AST cũng chứng minh code chọn ảnh không chạm vào nhãn pool."

**2. "Đổi sang detector phụ khác thì kết quả có giữ không?"**
> "Kết quả phụ thuộc vào detector phụ. Vì vậy bọn em khóa cứng `yolo11m.pt` và in ra weights đã dùng.
> Trước đây code có thể âm thầm dùng `yolo11n`, em đã sửa. Nếu detector phụ yếu hơn, ví dụ trên ảnh
> camera xe, precision chắc chắn giảm. Đó là việc cần thử tiếp trên KITTI hoặc BDD100K."

**3. "Có chỉnh ngưỡng `aux_conf = 0,35` sau khi xem kết quả pool không?"**
> "Không ạ. Tất cả tham số khóa trong `src/config.py` trước khi chạy evaluate. Bằng chứng là Hybrid ra
> 70%, thấp hơn Proposed, nhưng bọn em vẫn giữ nguyên alpha 0,5 và báo cáo trung thực. Chạy lại từ đầu
> trên máy khác thì shortlist trùng tuyệt đối."

**4. "Nhánh dự phòng trong hàm điểm là gì, có phải thêm vào để tăng điểm không?"**
> "Nhánh đó dùng độ không chắc của SSDlite khi YOLO không thấy người nhỏ nào, cũng không đọc nhãn. Nhưng
> em đã tách ra để kiểm tra: nó cho 0 trên 2 trong top 20, tức là không giúp gì. Kết quả 17 hit hoàn toàn
> đến từ bất đồng thật, ở rank 1 đến 17. Bước tiếp theo bọn em sẽ báo riêng hai tầng, hoặc thay hai suất
> cuối bằng DINOv2."

**5. "Ca `coco-val-225670`, ảnh con chó, sai vì đâu?"**
> "Ca này em kiểm tra lại thì thấy YOLO11m không có box người nhỏ nào đủ ngưỡng. Ảnh lọt vào rank 18 là
> do nhánh dự phòng: SSDlite sinh rất nhiều box 'person' score thấp quanh khán đài và băng rôn. Ca sai
> thật sự của tín hiệu bất đồng là `coco-val-268000`, ở rank 19."
>
> ⚠️ README và Slide 08 đang ghi ca này là "YOLO11m false positive". Nhờ Duy và Hùng sửa cho thống nhất.

**6. "Vì sao embedding chỉ được 25–35%?"**
> "CLIP và DINOv2 đều là embedding của cả ảnh, nên chúng mã hóa loại cảnh như bãi biển hay đường phố,
> chứ không mã hóa kích thước người. Với chỉ 4 ảnh mẫu, chúng kéo về các cảnh giống ảnh mẫu nhưng không
> có người nhỏ. Hướng cải tiến là embedding theo vùng, quanh từng box người."

**7. "Hybrid lẽ ra phải tốt hơn chứ, sao lại kém?"**
> "Vì trộn tuyến tính cho CLIP trọng số ngang với bất đồng, trong khi CLIP không mang thông tin về người
> nhỏ. Hybrid đổi 5 ảnh: thêm 5 ảnh sai, bỏ 3 ảnh đúng có điểm bất đồng thấp. Bài học là nên lọc hai
> tầng: ưu tiên ảnh có bất đồng, chỉ dùng embedding để lấp chỗ còn trống."
