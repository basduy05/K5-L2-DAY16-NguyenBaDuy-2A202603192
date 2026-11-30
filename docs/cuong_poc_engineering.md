# PoC & Baseline Engineering — Nguyễn Đức Cường (`2A202603040`)

Phần việc theo [TEAM_PLAN.md](../TEAM_PLAN.md): `src/target_model.py`, `src/methods.py`, 5 nhánh trên cùng
`pool = 120` và `K = 20`, chạy lại bằng 1 lệnh, tổng hợp ablation, giải thích vì sao Hybrid thua
Disagreement, trả lời phản biện kỹ thuật, trình bày Slide 05 và 07.

## 1. Chạy lại 1 lệnh

```powershell
python -m src.run_all            # prepare_data -> methods -> evaluate -> analyze_methods -> pytest
python -m src.run_all --fresh    # xóa cache prediction + embedding, chạy lại cả 4 model từ đầu
```

`--skip-data` tự bị bỏ qua nếu `data/raw_subset/` còn thiếu ảnh. Ảnh bị gitignore, nên máy mới luôn
phải tải bù.

## 2. Kết quả dry-run trên máy sạch (30/11/2026)

Thử trên một bản `git clone` mới: xóa `outputs/*.json` và `.cache/embeddings_*`, rồi chạy lại
SSDlite320, YOLO11m (tự tải bản v8.4.0), CLIP và DINOv2 trên CPU.

Môi trường được ghi cho lượt chạy lại này: Windows 11, Python 3.13, torch 2.15.0+cpu, torchvision 0.29.2,
ultralytics 8.4.222, transformers 5.24.1. Đây là bản ghi riêng với môi trường bản nộp ban đầu trong README;
`requirements.txt` chỉ quy định phiên bản tối thiểu, chưa phải tệp khóa môi trường.

| Hạng mục | Kết quả |
|---|---|
| `data_manifest.csv`, `splits.json`, `dev_gt.json`, `hidden_eval_gt.json` | Trùng byte với bản đã commit (`git diff` trống) |
| SSDlite320: 873 box (dev), 4.106 box (pool) | Trùng số box và score. `bbox_area` chỉ lệch ±0,02 px² ở box lớn do khác phiên bản torch, không ảnh hưởng ngưỡng 1024 px² |
| YOLO11m: 284 box | Trùng hoàn toàn |
| Shortlist của cả 5 nhánh, 4 ảnh lỗi mẫu của dev | Trùng thứ tự và score (lệch tối đa 0) |
| `evaluate` + `pytest` | 18/120 nền; Random 2/20; 5 seed 2,8/20; Proposed 17/20; **5 passed** |

**Lỗi tái lập đã sửa (`src/target_model.py`):** nếu máy không có file `yolo11m.pt`, code cũ âm thầm
dùng **`yolo11n.pt`**, một model khác. Số liệu Proposed khi đó không còn là của YOLO11m. Nay code truyền
`yolo11m.pt` để ultralytics tự tải đúng bản, và in ra đường dẫn weights đã dùng. Thêm `*.pt` vào
`.gitignore`.

## 3. Proposed lấy điểm từ đâu (`evidence/method_signal_breakdown.csv`)

`score_small_disagreement` có **2 nguồn tín hiệu** (docstring trong `src/methods.py` đã ghi rõ).
Cả hai dùng chung một điểm để xếp hạng; chưa áp dụng lọc ưu tiên hai tầng. Fallback có thể đứng trên ảnh có điểm bất đồng thấp.

| Tầng | Điều kiện | Ảnh trong top-20 | Đúng |
|---|---|---|---|
| Bất đồng | YOLO11m có box người nhỏ (≥ 0,35, < 1024 px²) mà SSDlite ≥ 0,30 không khớp (IoU < 0,5) | 18 (rank 1–17, 19) | **17/18** |
| Fallback | YOLO11m không có box nhỏ nào → `0,05 × Σ` score box nhỏ của SSDlite trong [0,10; 0,30) | 2 (rank 18, 20) | 0/2 |

- Toàn pool có đúng 18 ảnh có bất đồng > 0, và chúng phủ **17/18 ảnh lỗi** của pool.
  Nghĩa là tầng bất đồng đạt precision 17/18 và recall 17/18.
- 17 hit đứng liền nhau ở rank 1–17. Cả 3 ảnh sai đều nằm cuối danh sách (rank 18–20).
- **Đính chính ca sai `coco-val-225670` (rank 18):** YOLO11m **không** có box người nhỏ nào ≥ 0,35
  ở ảnh này. Điểm 0,4652 đến từ tầng fallback: SSDlite sinh rất nhiều box "person" score thấp quanh
  khán đài và băng rôn. **Đã đồng bộ:** README, slide 08 và kịch bản chung đã sửa mô tả này ở phần tích hợp của Hùng (`1b5bba0`, merge `904ab0a`).
- Ca sai thật của tầng bất đồng là `coco-val-268000` (rank 19, YOLO11m có 1 box nhỏ không khớp).

## 4. Vì sao Hybrid (70%) thua Disagreement (85%) (`evidence/hybrid_vs_proposed_swap.csv`)

So với Proposed, Hybrid (`0,5·CLIP + 0,5·Disagreement`, rồi lọc pHash) **đổi 5 ảnh**:

- **Thêm 5 ảnh, cả 5 đều sai:** `080273` (rank 5), `008899` (rank 7), `451879`, `239773`, `410510`.
  Các ảnh này có cảnh ngoài trời giống 4 ảnh lỗi mẫu nên CLIP cho điểm cao, nhưng không có người nhỏ.
- **Bỏ 5 ảnh:** 3 ảnh đúng (`135902`, `469192`, `157767`, có điểm bất đồng thấp 0,56–0,68) và 2 ảnh sai (`225670`, `268000`).
- Kết quả 17 − 3 = 14/20.
- **pHash dedup không đóng góp gì:** mọi nhánh đều có 20/20 cụm pHash, nên không ảnh nào bị lọc.
  Toàn bộ mức giảm đến từ thành phần CLIP.
- **Nguyên nhân gốc:** sau min-max, CLIP có biên độ hẹp nhưng được trọng số ngang Disagreement. Tín hiệu
  "cảnh giống ảnh mẫu" chưa đủ để xác định **người nhỏ bị bỏ sót**. **Đã đồng bộ:** kịch bản chung và slide 07
  ghi "đổi 5 ảnh, mất ròng 3 hit" sau phần tích hợp của Hùng (`904ab0a`).

## 5. Gợi ý lời thoại Slide 05 và 07

**Slide 05 — Kiến trúc PoC (khoảng 50 giây):**
> "Cả 5 nhánh chạy trên cùng 120 ảnh pool, cùng K = 20; quy trình tách bước chọn khỏi bước chấm bằng nhãn pool.
> Kiểm AST không tìm thấy tham chiếu trực tiếp đến nhãn pool trong `target_model.py` và `methods.py`.
> Kiểm này không chứng minh lịch sử truy cập hoặc khóa quyền truy cập hệ điều hành.
> - Random: tổng cộng 5 seed từ 16 đến 20, gồm seed 16, để đo dao động.
> - CLIP và DINOv2: lấy max cosine tới 4 ảnh lỗi mẫu của dev, theo Slide 58.
> - Proposed: với mỗi ảnh, cộng score các box người nhỏ dưới 1024 px² mà YOLO11m thấy nhưng SSDlite
>   không khớp. Nếu YOLO11m không có box nhỏ nào, dùng điểm không chắc chắn của SSDlite làm điểm phụ.
> - Hybrid: trộn CLIP với Proposed, rồi lọc trùng bằng pHash.
>
> Toàn bộ chạy lại bằng một lệnh `python -m src.run_all`. Em đã thử trên một bản clone sạch: shortlist
> của cả 5 nhánh trùng tuyệt đối với bản nộp."

**Slide 07 — Ablation (phần của Cường, khoảng 40 giây):**
> "Tách Proposed theo nguồn tín hiệu: 18 ảnh lấy điểm từ bất đồng thật thì đúng 17. Hai ảnh ở hạng 18 và 20 lấy
> điểm từ fallback thì sai cả hai. Toàn pool chỉ có 18 ảnh có bất đồng, và chúng chứa 17 trên 18 ảnh
> lỗi. Vì vậy tín hiệu bất đồng vừa chính xác vừa gần như đủ.
> Hybrid đổi 5 ảnh: CLIP kéo vào 5 cảnh ngoài trời giống ảnh mẫu nhưng không có người nhỏ, và đẩy ra
> 3 ảnh đúng có điểm bất đồng thấp. pHash không lọc ảnh nào, nên toàn bộ mức tụt là do CLIP."

## 6. Câu hỏi phản biện kỹ thuật (Cường trả lời)

1. **Thay `yolo11m` bằng model khác thì sao?** Kết quả phụ thuộc vào detector phụ. Vì vậy code đã chốt
   cứng `yolo11m.pt` và in ra weights đã dùng. Bản cũ có thể âm thầm rơi về `yolo11n`, đã sửa.
2. **Fallback có phải "ăn gian" không?** Fallback không đọc nhãn, nó chỉ là độ không chắc của SSDlite.
   Nhưng nó cho **0/2** trong top-20. Nếu chỉ bỏ fallback, còn 18 ảnh có điểm bất đồng dương (17 đúng);
   hai suất còn lại có điểm 0 và code phá hòa theo `sample_id`, không chọn ngẫu nhiên. Bước tiếp theo nên báo riêng hai nguồn tín hiệu, hoặc thử lọc ưu tiên hai tầng.
3. **Có tinh chỉnh `aux_conf = 0,35` trên pool không?** Tham số hiện tại nằm trong `src/config.py`.
   Chạy lại cho kết quả giống nhau kiểm tra tính tái lập, chưa chứng minh được thời điểm chốt tham số.
   Với lượt thử mới, cần lưu hash cấu hình và shortlist cùng dấu thời gian trước khi mở nhãn đánh giá.
4. **YOLO11m học trên COCO train, pool là COCO val: có lợi thế không công bằng không?** Có lợi thế về
   phân phối dữ liệu, đây là giới hạn đã nêu. Trên ảnh camera xe, detector phụ yếu hơn nên precision
   dự kiến thấp hơn. Cần thử lại trên KITTI hoặc BDD100K.
5. **Vì sao DINOv2 tốt hơn CLIP?** DINOv2 giữ cấu trúc không gian tốt hơn, nhưng cả hai đều là embedding
   toàn ảnh nên không mã hóa kích thước người. Embedding chỉ đạt 25–35%, thua xa tín hiệu từ detector.
