# Kế Hoạch Thực Hiện Bài Nhóm 4 Người — Day 16 · Đề A (Khai Thác Lỗi Bỏ Sót Người Nhỏ)

- **Repository nộp bài:** [K5-L2-DAY16-NguyenBaDuy-2A202603192](https://github.com/basduy05/K5-L2-DAY16-NguyenBaDuy-2A202603192)
- **Mã nhóm:** `A-005` (`T005`) · **Track:** `A` · **Schema:** `day16-codex-v1`
- **Tài liệu gốc:** Day 16 — Thu thập dữ liệu nâng cao (Slide 39–63, AI20K L2–L3 · VinUniversity 2026)

---

## 1. Danh Sách Thành Viên, Mã Học Viên (MSHV) & Phân Công Vai Trò

| STT | Họ và Tên | Mã Học Viên (MSHV) | Vai trò phụ trách | Trách nhiệm cốt lõi & Tệp sở hữu |
| :---: | :--- | :---: | :--- | :--- |
| **1** | **Nguyễn Bá Duy** *(Trưởng nhóm)* | `2A202603192` | **Research, Architecture & Integration Lead** | - Nghiên cứu `[R03, D2, R06, R10, R26]`, chốt định nghĩa `target_failure` (`< 1024 px²`), `IoU = 0.50`, `conf = 0.30`.<br>- Thiết kế kiến trúc `src/config.py`, `src/geometry.py`, tổng hợp `README.md`, `TEAM_PLAN.md` và quản trị repo GitHub.<br>- Trình bày **Slide 01, 02, 03, 09** + điều phối demo. |
| **2** | **Hoàng Nhật Anh** | `2A202603183` | **Data, Licensing & Zero-Leakage Lead** | - Viết & kiểm chứng `src/prepare_data.py` tải 150 ảnh COCO 2017 `val` (`seed=16`).<br>- Lập `data_manifest.csv` đủ 16 cột chuẩn `day16-codex-v1` (SHA-256, `license_ref`, phân tách `share_allowed` `yes/review/no`).<br>- Tách tập `dev` (30) / `pool` (120), tách nhãn pool vào `hidden_eval_gt.json` và viết `tests/test_submission_contract.py`.<br>- Trình bày **Slide 04**. |
| **3** | **Nguyễn Đức Cường** | `2A202603040` | **PoC & Baseline Engineering Lead** | - Triển khai `src/target_model.py` (`SSDlite320` Target + `YOLO11m` Auxiliary) và `src/methods.py`.<br>- Chạy công bằng 5 nhánh trên cùng `pool=120`, `K=20`: `Random` (5 seeds `16..20`), `CLIP MaxSim`, `DINOv2 MaxSim`, `Small-Box Disagreement`, `Hybrid Fusion + pHash Dedup`.<br>- Đảm bảo tái lập 1 lệnh và trả lời phản biện kỹ thuật.<br>- Trình bày **Slide 05, 07**. |
| **4** | **Phạm Mạnh Hùng** | `2A202603240` | **Evaluation, Error Analysis & Presentation Lead** | - Xây dựng `src/evaluate.py`, xuất `submission.json`, `evidence/selected.csv` (`baseline` + `proposed`), `ablation_*` và `per_image_eval.csv`.<br>- Vẽ 3 biểu đồ & lưới minh họa (`comparison_bar.png`, `ablation_seed_stability.png`, `error_analysis_examples.png`) với 4 ca thực tế (`374545`, `411754`, `225670`, `252716`).<br>- Thiết kế [slides_day16_de_a.html](presentation/slides_day16_de_a.html) & kịch bản [presentation_script.md](presentation/presentation_script.md).<br>- Trình bày **Slide 06, 07, 08, 09**. |

---

## 2. Sơ Đồ Phối Hợp Song Song & Cổng Kiểm Soát (Sync Gates)

```mermaid
flowchart LR
    G1["Gate 1 (00-15p): Chốt định nghĩa lỗi & K=20<br/>(Nguyễn Bá Duy - 2A202603192)"]
    G1 --> M1["M1: Nghiên cứu R03,D2,R06,R10,R26<br/>(Nguyễn Bá Duy - 2A202603192)"]
    G1 --> M2["M2: Tải 150 ảnh COCO, manifest & tách GT<br/>(Hoàng Nhật Anh - 2A202603183)"]
    M2 -->|"Gate 2 (35p): dev=30, pool=120, 0 dup"| M3["M3: Chạy SSDlite320, YOLO11m & 5 nhánh<br/>(Nguyễn Đức Cường - 2A202603040)"]
    M1 -->|"Tham số khóa"| M3
    M3 -->|"Gate 3 (75p): shortlists.json (K=20)"| M4["M4: Mở hidden_eval_gt, vẽ biểu đồ & phân tích lỗi<br/>(Phạm Mạnh Hùng - 2A202603240)"]
    M4 -->|"Gate 4 (100-120p): 5/5 pytest PASS & Live Demo"| DEMO["Nộp bài & Thuyết trình nhóm (4 thành viên)"]
```

---

## 3. Lộ Trình Làm Việc Chi Tiết (120 Phút Lab — Bám Sát Slide 47)

| Thời gian | Đầu ra bắt buộc | Nguyễn Bá Duy (`2A202603192`) | Hoàng Nhật Anh (`2A202603183`) | Nguyễn Đức Cường (`2A202603040`) | Phạm Mạnh Hùng (`2A202603240`) |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **00–15p** | Chốt đề cương & `config.py` | Chốt giả thuyết $H_1$, ngưỡng `area < 1024 px²`, `IoU=0.50` | Chốt nguồn COCO 2017 Val ($N=150$, `seed=16`) | Chốt cặp `SSDlite320` + `YOLO11m` & `CLIP/DINOv2` | Chốt metric `Hit Rate @ 20` & mẫu đối chứng |
| **15–35p** | `data_manifest.csv` + `splits.json` | Tóm tắt luận điểm từ 4 tài liệu `[Rxx]` | Chạy `prepare_data.py`, kiểm license & SHA-256 | Chuẩn bị `.venv`, kiểm thử load weights | Chuẩn bị khung `evaluate.py` & bảng so sánh |
| **35–75p** | `outputs/shortlists.json` | Giám sát không lệch điều kiện giữa 5 nhánh | Viết `test_submission_contract.py` kiểm AST | Chạy `methods.py` (`Random 5-seed`, `CLIP`, `DINOv2`, `Disagr.`, `Hybrid`) | Chuẩn bị template vẽ bounding box GT vs Pred |
| **75–100p** | `evidence/*` + 3 hình PNG | Viết phân tích giới hạn & bước tiếp theo | Kiểm tra license 4 ảnh minh họa (tránh `NoDerivs`) | Tổng hợp bảng Ablation & lý giải `Hybrid < Disagr.` | Chạy `evaluate.py`, chọn 4 ca `374545, 411754, 225670, 252716` |
| **100–110p** | `README.md`, `submission.json` | Hoàn thiện `README.md` & kiểm tra repo sạch | Chạy `pytest -q` (`5 passed`) | Dry-run lệnh demo 1 dòng trên máy sạch | Hoàn thiện `slides_day16_de_a.html` & `presentation_script.md` |
| **110–120p** | Demo & Phản biện | Trình bày Slide 01–03, 09 & chốt Q&A | Trình bày Slide 04 & bảo vệ phần dữ liệu/quyền | Trình bày Slide 05, 07 & live-run code | Trình bày Slide 06, 08 & phân tích ca lỗi |

---

## 4. Kết Quả Nghiệm Thu Thực Tế (Rubric 100 + 15đ — Slide 54)

- **Baseline (`Random@20`):** `seed=16` đạt **2/20 (`10.00%`)**; trung bình 5 seeds (`16..20`) đạt **2.8/20 (`14.00% ± 7.35%`)**.
- **Proposed (`Small-Box Disagreement` — `SSDlite320` vs `YOLO11m`):** **17/20 (`85.00%`)**, thu hồi **88 đối tượng người nhỏ bị bỏ sót**, vượt **+71.00 điểm phần trăm** (`6.07×`) so với Random 5-seed mean, có `20/20` cụm pHash ước lượng (`Hamming <= 6`); chưa xác nhận các cảnh độc lập.
- **Ablation (+15đ Rubric):** `CLIP MaxSim` **5/20 (`25.00%`)**, `DINOv2 MaxSim` **7/20 (`35.00%`)**, `Hybrid Fusion + pHash Dedup` **14/20 (`70.00%`)**.
- **Kiểm thử tự động:** `pytest -q tests/test_submission_contract.py` → **5 passed**: không tìm thấy tham chiếu trực tiếp đến nhãn pool trong hai mô-đun được kiểm; hợp lệ schema `day16-codex-v1`, manifest 150 dòng và `K=20`; kiểm điều kiện license trong metadata ảnh minh họa. Test không chứng minh lịch sử truy cập nhãn hay hoàn tất việc ghi công nguồn; hai ảnh minh họa vẫn cần kiểm thêm nguồn như hồ sơ dữ liệu đã nêu.
