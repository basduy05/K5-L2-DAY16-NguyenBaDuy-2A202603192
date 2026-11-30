# Day 16 · Đề A · Tìm thêm ảnh có người nhỏ bị bỏ sót

Tìm thêm ảnh chứa người nhỏ mà mô hình đã bỏ sót. So sánh cách tìm của nhóm với chọn ngẫu nhiên. Đây là bài làm theo nhóm.

## Nộp bài theo 4 bước

1. Sao chép cả thư mục mẫu của đề A. Giữ nguyên tên tệp và tiêu đề cột CSV.
2. Mở `submission.json`. Điền mã nhóm vào `group_id` và cấu hình thử nghiệm vào mục `protocol`. Giữ nguyên `schema` và `track`. Đổi `status` thành `completed` nếu đã hoàn thành, hoặc `partial` nếu nộp phần đã làm. Với bài chạy lỗi, ghi bước lỗi, log và hướng sửa trong báo cáo.
3. Điền `data_manifest.csv` và các bảng trong `evidence/` rồi lưu CSV dạng UTF-8. Hoàn thành phần **Khung báo cáo nộp bài** bên dưới.
4. Chuẩn bị một link repo hoặc notebook mà người chấm có quyền xem. Đặt README, JSON và CSV cùng bài nộp. Nếu dùng notebook, đính kèm hoặc liên kết tới các tệp minh chứng từ notebook. Xem thông báo của Lab Coach về kênh nộp, thời hạn và ai cần gửi link.

## Cách làm và ghi kết quả

- Trong `protocol.target_failure`, định nghĩa người nhỏ và thế nào là một ca bỏ sót. Nếu dùng mô hình phát hiện, ghi phiên bản, ngưỡng tin cậy và ngưỡng IoU (độ chồng giữa hai khung bao) dùng để xác minh.
- Chọn cùng `K` ảnh từ cùng kho ứng viên cho hai cách. Dùng chọn ngẫu nhiên làm đối chứng. Tách tập dùng để phát triển phương pháp khỏi kho ứng viên. Nếu giả lập kho chưa gán nhãn, chỉ mở nhãn sau khi đã chốt danh sách.
- Điền `evidence/selected.csv`. Đặt `method=baseline` cho chọn ngẫu nhiên và `method=proposed` cho cách của nhóm. Đánh `rank` từ 1 đến `K` riêng cho mỗi cách. `verified=true` khi ảnh có lỗi mục tiêu đã xác minh, `false` khi đã kiểm và ảnh không có lỗi đó.
- Báo tỷ lệ ảnh có lỗi mục tiêu cho từng cách và mức chênh theo điểm phần trăm. Nếu đối chứng bằng 0, chỉ báo chênh lệch. Minh họa ít nhất **3 ảnh** đúng hoặc sai bằng tư liệu được phép chia sẻ.

## Các cột dễ nhầm

| Trường | Cách điền |
| --- | --- |
| `group_id` | Trong `submission.json` là mã **nhóm học viên**. Trong `data_manifest.csv` là mã **cảnh, chuyến, phiên thu hoặc người tham gia** dùng để gom mẫu liên quan. Dùng `unknown` khi chưa xác định. |
| `sample_id`, `source_item_id` | `sample_id` là mã nhóm đặt để nối manifest với các bảng minh chứng. `source_item_id` là mã mẫu tại nguồn. |
| `role` | `train` = huấn luyện, `dev` = phát triển, `pool` = kho ứng viên hoặc nguồn đang phân tích, `test` = kiểm tra độc lập, `excluded` = loại khỏi thử nghiệm. Mẫu trong danh sách đã chọn phải thuộc `pool`. Tách các nhóm mẫu liên quan khi chúng thuộc những tập cần độc lập. |
| Quyền sử dụng | Ghi nguồn, URL, giấy phép hoặc điều khoản dùng, mục đích dùng, ngày và người kiểm quyền. `rights_status` dùng `allowed`, `review` hoặc `blocked`. `share_allowed` dùng `yes`, `no` hoặc `review`. Đưa mẫu chưa rõ quyền dùng vào `excluded`. Chỉ chia sẻ tư liệu gốc khi có quyền chia sẻ. |
| `seed`, `reference` | `seed` là số nguyên để có thể lặp lại lựa chọn ngẫu nhiên. Dùng `null` cho cách chạy tất định. `reference` ghi vị trí bằng chứng đã kiểm trong báo cáo hoặc tệp được phép chia sẻ. Các cờ trong CSV dùng `true` hoặc `false`. |

## Ví dụ điền mẫu

Các ID, số liệu và nguồn dưới đây là dữ liệu giả lập. Khi nộp, thay bằng dữ liệu của nhóm.

`submission.json`

```json
{
  "schema": "day16-codex-v1",
  "group_id": "NHOM-DEMO",
  "track": "A",
  "status": "completed",
  "protocol": {
    "pool": "kho-demo-v1",
    "evaluation_unit": "image",
    "baseline": {
      "name": "Lấy mẫu ngẫu nhiên",
      "seed": 16
    },
    "proposed": {
      "name": "Tìm ảnh tương tự",
      "seed": null
    },
    "split_rule": "Tách tập dev khỏi kho ứng viên theo cảnh.",
    "verification_rule": "Đối chiếu nhãn gốc và dự đoán sau khi khóa danh sách. Ngưỡng tin cậy 0,30 và IoU 0,50.",
    "k": 2,
    "target_failure": "Ảnh có ít nhất một người cao dưới 32 px mà detector bỏ sót."
  }
}
```

`data_manifest.csv` minh họa một dòng. Thêm một dòng cho mỗi mẫu dùng trong các bảng minh chứng.

```csv
sample_id,source_name,source_url,source_version,source_item_id,access_date,license_ref,rights_status,approved_use,rights_checked_on,rights_checked_by,share_allowed,transformations,checksum,role,group_id
img-01,DuLieuDemo,https://example.org/day16-demo,v1,goc-01,2026-11-29,Giay-phep-demo,allowed,lab,2026-11-29,Nguoi-kiem-demo,no,none,,pool,scene-01
```

`evidence/selected.csv`

```csv
method,rank,sample_id,verified,reference
baseline,1,img-02,false,README.md
baseline,2,img-03,false,README.md
proposed,1,img-01,true,README.md
proposed,2,img-02,false,README.md
```

Kết quả ví dụ: đối chứng 0/2, cách của nhóm 1/2, chênh lệch **+50 điểm phần trăm**.

## Khung báo cáo nộp bài

> **Nhóm thực hiện:** `A-005` (4 thành viên) · **Kế hoạch nhóm:** [TEAM_PLAN.md](TEAM_PLAN.md) · **Trạng thái:** `completed` · **Slide & Kịch bản:** [slides_day16_de_a.html](presentation/slides_day16_de_a.html) · [presentation_script.md](presentation/presentation_script.md)
>
> **Thành viên & Mã học viên:** **Nguyễn Bá Duy** (`2A202603192`) · **Hoàng Nhật Anh** (`2A202603183`) · **Nguyễn Đức Cường** (`2A202603040`) · **Phạm Mạnh Hùng** (`2A202603240`)

### Vấn đề và nghiên cứu

- **Phạm vi & vấn đề thực tế:** Các mô hình phát hiện đối tượng tối ưu tốc độ trên thiết bị biên như `torchvision` **SSDlite320 MobileNetV3** (`[R26]`) thường resize ảnh đầu vào về `320×320`, làm mất chi tiết không gian và thường xuyên **bỏ sót người ở xa hoặc có kích thước nhỏ**.
- **Định nghĩa lỗi mục tiêu (chốt trước khi đo):** Một ảnh được tính là chứa lỗi mục tiêu khi có ít nhất `1` nhãn chuẩn `person` (`iscrowd=0`) có diện tích khung bao `bbox_area < 32×32 = 1024 px²` nhưng `SSDlite320` (`conf >= 0.30`) không có dự đoán `person` nào đạt `IoU >= 0.50`.
- **Giả thuyết nghiên cứu ($H_1$):** Trong kho ảnh chưa gán nhãn (`pool`, $N = 120$), các phương pháp khai thác có chủ đích — đặc biệt là **Embedding MaxSim** (`[R10]`, `[D2]`, `[R06]`, Slide 58) và **Small-Box Disagreement** giữa Target Model (`SSDlite320`) với Auxiliary Detector (`YOLO11m`, mở rộng từ `[R03]`) — sẽ đạt tỷ lệ thu hồi ảnh lỗi mục tiêu (`Hit Rate @ 20`) cao hơn rõ rệt so với **chọn ngẫu nhiên (`Random@20`)** trên cùng ngân sách $K = 20$ ảnh.
- **Tài liệu kỹ thuật đã đọc:**
  - `[R26]` **Torchvision SSDlite320 MobileNetV3 Large** — cơ chế mất thông tin phân giải nhỏ ở lưới đặc trưng `320×320`.
  - `[R10]` **FiftyOne Similarity Search** & Slide 58 — biểu diễn vector chuẩn hóa L2 và xếp hạng `scores = (E_pool @ E_seed.T).max(axis=1)`.
  - `[R06]` **OpenAI CLIP (`clip-vit-base-patch32`)** & `[D2]` **DINOv2 (`facebook/dinov2-small`)** — hai nhánh trích embedding toàn ảnh để so sánh cosine với ảnh lỗi mẫu. Nguồn `[D2]`: [mã nguồn DINOv2](https://github.com/facebookresearch/dinov2), [model card dinov2-small](https://huggingface.co/facebook/dinov2-small). `[D2]` là mã tham khảo bổ sung của nhóm; `[R04]` trong slide giảng viên chỉ **DINOv3**, không phải mô hình nhóm đã chạy.
  - `[R03]` **Wang & Zhao (CVPR 2025 — Uncertainty Meets Diversity)** — kết hợp tín hiệu bất đồng mô hình và khử trùng lặp `pHash` để giữ độ đa dạng cảnh.

### Dữ liệu và quyền sử dụng

- **Nguồn dữ liệu & lý do chọn:** Trích mẫu ngẫu nhiên có tái lập (`seed = 16`) gồm **150 ảnh** từ `5.000` ảnh hợp lệ của **COCO 2017 `validation`** (`COCO-2017-Val`), đảm bảo có đa dạng bối cảnh đường phố, công viên, bãi biển, thể thao và trong nhà có người ở nhiều tỷ lệ kích thước.
- **Phân chia tập & chống rò rỉ nhãn (Zero-Leakage):**
  - `role = dev` (`30` ảnh): Chạy `SSDlite320` đối chiếu với `data/dev_gt.json`, thu được **4 ảnh lỗi mẫu** (`coco-val-136633`, `coco-val-207306`, `coco-val-282037`, `coco-val-424551`).
  - `role = pool` (`120` ảnh): Tỷ lệ nền đo sau đánh giá là **18/120 (15.00%)**. Nhãn GT của `pool` được tách vào `data/hidden_eval_gt.json`; quy trình chọn ảnh dùng ảnh, dự đoán và dữ liệu dev trước khi chấm danh sách với nhãn pool. Kiểm AST không tìm thấy tham chiếu trực tiếp đến nhãn pool trong `src/target_model.py` và `src/methods.py`; kiểm này không chứng minh lịch sử truy cập hoặc khóa quyền truy cập hệ điều hành.
  - **Kiểm gần trùng:** Đã tính lại toàn bộ **3.600 cặp** giữa `dev` và `pool`: **0 cặp** có khoảng cách `pHash Hamming <= 4`; khoảng cách nhỏ nhất là **16**. Các ID `scene-001`… được giữ để tương thích kết quả nhóm, nhưng thực chất là cụm pHash ước lượng (`<= 6`), **chưa xác nhận là những cảnh độc lập**. Minh chứng: [data_audit.json](contributions/2A202603183/evidence/data_audit.json).
- **Quyền sử dụng & chia sẻ:**
  - `data_manifest.csv` ghi đủ 16 cột cho toàn bộ 150 ảnh kèm `source_url`, `source_item_id`, `license_ref` (CC BY 2.0: 28 ảnh; CC BY-SA 2.0: 11 ảnh; CC BY-NC 2.0: 22 ảnh; CC BY-NC-SA 2.0: 48 ảnh; CC BY-NC-ND 2.0: 33 ảnh; CC BY-ND 2.0: 8 ảnh) và `checksum` SHA-256 thực tế.
  - `rights_status = allowed`, `approved_use = lab`. Cờ `share_allowed` phân tách rõ: `yes` cho `CC BY / CC BY-SA`, `review` cho `CC BY-NC / CC BY-NC-SA` (chỉ minh họa phi thương mại trong lab), và `no` cho các ảnh `NoDerivs` (`CC BY-ND / CC BY-NC-ND`). Ảnh gốc trong `data/raw_subset/` không đưa lên Git (đã chặn qua `.gitignore`); các ảnh minh họa trong `evidence/figures/error_analysis_examples.png` đều chỉ dùng mẫu không thuộc `NoDerivs` và có ghi rõ `sample_id` + giấy phép.
  - **Quyền mô hình:** `torchvision` SSDlite320 (BSD-3-Clause), `CLIP` (MIT), `DINOv2` (Apache-2.0), `YOLO11m` (`ultralytics` AGPL-3.0, chỉ dùng nội bộ để tạo tín hiệu đối chiếu trong lab).
- **Giới hạn dữ liệu:** Tập `pool` nhỏ (`120` ảnh), chủ yếu là ảnh tĩnh tổng quát trên Flickr thay cho camera hành trình thực tế (domain gap khi áp dụng lên ADAS/OMS).
- **Kiểm chứng phần dữ liệu của Hoàng Nhật Anh:** `150/150` ảnh khớp SHA-256, kích thước và pHash; chạy lại `prepare_data.py` trong thư mục kiểm chứng tái tạo đúng manifest, splits và hai tệp GT. Việc tách `hidden_eval_gt.json` và kiểm AST là kiểm soát ở mức quy trình/mã nguồn, không phải khóa quyền truy cập hệ điều hành hoặc bằng chứng lịch sử không thể sửa. Kiểm Flickr hiện tại xác minh được 2/4 ảnh minh họa; 2 ảnh còn lại chưa truy xuất được tác giả/nguồn, cần tiếp tục xem xét khi chia sẻ. Xem [hồ sơ bàn giao cá nhân](contributions/2A202603183/README.md).

### Cài đặt và chạy lại

- **Môi trường được ghi trong bản nộp ban đầu:** Python 3.14, `torch 2.13.0+cpu`, `torchvision 0.28.0+cpu`, `ultralytics 8.4.215`, `transformers 5.16.1`, `ImageHash 4.3.2`, `pandas 3.0.3`, `numpy 2.4.6`, `matplotlib 3.10.9`, `pytest 9.2.0`. [Ghi chép chạy lại của Cường](docs/cuong_poc_engineering.md#2-kết-quả-dry-run-trên-máy-sạch-30112026) mô tả môi trường khác; giữ riêng hai bản ghi. [requirements.txt](requirements.txt) chỉ đặt giới hạn phiên bản tối thiểu (`>=`), chưa khóa chính xác môi trường nào.
- **Tham số cố định (`src/config.py`):** `seed = 16`, `total_images = 150`, `dev_size = 30`, `k = 20`, `small_area_px2 = 1024.0`, `target_conf = 0.30`, `aux_conf = 0.35`, `iou_match = 0.50`, `phash_dedup_thresh = 6`.
- **Lệnh chạy lại toàn trình (từ thư mục `A/`):**

```powershell
python -m src.prepare_data --seed 16 --total 150 --dev-size 30
python -m src.methods --seed 16 --k 20
python -m src.evaluate --k 20
pytest -q tests/test_submission_contract.py
```

- **Chạy lại phần chấm khi demo:** Trong thư mục gốc repo, chạy `python -m src.evaluate --k 20 --metrics-only`, rồi chạy `python -m pytest -q tests/test_submission_contract.py`. Lệnh chấm dùng danh sách, dự đoán và nhãn đã lưu để tạo lại bảng kết quả và `submission.json`. Dùng `python -m src.evaluate --k 20` khi muốn dựng lại hình và đã có ảnh gốc trong `data/raw_subset/`.

### Đối chứng và kết quả

- **Điều kiện so sánh:** Tất cả các phương pháp cùng chọn đúng `K = 20` ảnh trên cùng kho ứng viên `pool` (`N = 120` ảnh, đơn vị đếm: `image`). Quy trình tách bước chọn khỏi bước chấm bằng nhãn pool; giới hạn của kiểm AST được nêu ở phần dữ liệu.
- **Bảng kết quả tổng hợp** (nguồn máy đọc được: [selected.csv](evidence/selected.csv), [ablation_table.csv](evidence/ablation_table.csv), [ablation_summary.json](evidence/ablation_summary.json), [per_image_eval.csv](evidence/per_image_eval.csv)):

| Phương pháp | Trúng lỗi / 20 | Hit Rate @ 20 | Số `person` nhỏ bỏ sót tìm được | Cụm pHash ước lượng | Chênh lệch vs Random (5-seed mean) |
| --- | ---: | ---: | ---: | ---: | ---: |
| **Baseline: Random (`seed=16`)** | `2 / 20` | `10.00%` | 11 | 20 | `-4.00 pp` |
| **Baseline: Random (5 seeds `16..20`)** | `2.8 / 20` | `14.00% ± 7.35%` | — | — | Đối chứng chuẩn |
| **Ablation 1: CLIP Embedding MaxSim** | `5 / 20` | `25.00%` | 34 | 20 | `+11.00 pp` (`1.79×`) |
| **Ablation 2: DINOv2 Embedding MaxSim** | `7 / 20` | `35.00%` | 36 | 20 | `+21.00 pp` (`2.50×`) |
| **Ablation 3: Hybrid Fusion + pHash Dedup** | `14 / 20` | `70.00%` | 83 | 20 | `+56.00 pp` (`5.00×`) |
| **Proposed: Small-Box Disagreement (`SSDlite320` vs `YOLO11m`)** | **`17 / 20`** | **`85.00%`** | **`88`** | **`20`** | **`+71.00 pp`** (`6.07×`) |

- **Cách tính điểm Proposed:** cộng độ tin cậy các khung người nhỏ của YOLO đủ ngưỡng không khớp SSDlite. Nếu không có khung nhỏ YOLO đủ ngưỡng, dùng `0,05 × tổng score` khung nhỏ SSDlite trong `[0,10; 0,30)`. Hai nguồn tín hiệu xếp chung theo điểm; lọc ưu tiên hai tầng mới là đề xuất cho lượt sau.

- **Biểu đồ minh chứng:** [comparison_bar.png](evidence/figures/comparison_bar.png) và [ablation_seed_stability.png](evidence/figures/ablation_seed_stability.png).
- **Diễn giải kết quả:** `Small-Box Disagreement` có **17/20** ảnh được chọn chứa lỗi mục tiêu (`85.00%`). Số này tương ứng **17/18** ảnh có lỗi trong toàn kho. Trong 20 ảnh được chọn, có 88 người nhỏ bị bỏ sót và 20 nhóm theo ngưỡng pHash. Với 4 ảnh lỗi mẫu, `DINOv2 MaxSim` đạt `35.00%` và `CLIP MaxSim` đạt `25.00%`.

### Phân tích lỗi và bước tiếp theo

![Minh họa 4 ca phân tích lỗi](evidence/figures/error_analysis_examples.png)

- **Hai ảnh tìm đúng:** `coco-val-374545` (`CC BY 2.0`, hạng 1) có 13 người nhỏ bị bỏ sót trong tổng số 13 người. `coco-val-411754` (`CC BY-NC 2.0`, hạng 2) có 3 người nhỏ bị bỏ sót trong tổng số 5 người. Khung xanh lá đánh dấu các ca bỏ sót.
- **Ca sai 1 — False Alarm (`coco-val-225670` — `CC BY-NC-SA 2.0`, hạng 18):** Ảnh chú chó có 0 người theo nhãn COCO. `YOLO11m` không trả về khung người. Nhánh dự phòng cộng điểm của 74 khung nhỏ từ `SSDlite320` trong khoảng `[0.10, 0.30)` rồi nhân 0,05, tạo điểm xếp hạng 0,4652.
- **Ca sai 2 — Missed by Proposed (`coco-val-252716` — `CC BY-NC-SA 2.0`):** `SSDlite320` bỏ sót 2 người nhỏ trong tổng số 3 người. Hai khung nhỏ của `YOLO11m` có điểm 0,3129 và 0,1629, dưới ngưỡng 0,35. Điểm xếp hạng của ảnh là 0.
- **Hybrid (`14/20`) và Disagreement (`17/20`):** Hai danh sách chung 15 ảnh. Cả 5 ảnh được Hybrid thêm vào đều không có lỗi mục tiêu. Ba trong 5 ảnh bị thay có lỗi mục tiêu.
- **Bước tiếp theo:** (1) Lọc hai tầng (ưu tiên bất đồng `Disagreement`, chỉ dùng `DINOv2` khi thiếu ca bất đồng); (2) Đưa `17` ảnh đúng của `Proposed` vào CVAT/AutoCVAT để gán nhãn kiểm chứng và đo lại recall của `SSDlite320` trên một tập kiểm tra độc lập sau fine-tune (chưa tuyên bố tăng recall trước khi retrain).

### Demo và đóng góp

- **Phân công & đóng góp nhóm 4 thành viên (`Nhóm A-005`, xem chi tiết tại [TEAM_PLAN.md](TEAM_PLAN.md)):**
  - **Nguyễn Bá Duy (`2A202603192` — Research, Architecture & Integration Lead):** Nghiên cứu `[R03]`, `[D2]`, `[R06]`, `[R10]`, `[R26]`; chốt định nghĩa `target_failure` (`< 1024 px²`), `IoU = 0.50`, thiết kế ablation, tổng hợp `README.md` / `TEAM_PLAN.md`, quản trị repo GitHub và trình bày Slide 01–03, 09.
  - **Hoàng Nhật Anh (`2A202603183` — Data, Licensing & Zero-Leakage Lead):** Xây dựng `src/prepare_data.py`, tạo `data_manifest.csv` 150 dòng chuẩn `day16-codex-v1` kèm SHA-256 & kiểm tra quyền từng license (`share_allowed`), tách `dev`/`pool` (`0` near-dup), viết `tests/test_submission_contract.py` và trình bày Slide 04.
  - **Nguyễn Đức Cường (`2A202603040` — PoC & Baseline Engineering Lead):** Triển khai `src/target_model.py` (`SSDlite320`, `YOLO11m`) và `src/methods.py` (`Random` 5-seed, `CLIP`, `DINOv2`, `Small-Box Disagreement`, `Hybrid + pHash`), đảm bảo chạy lại 1 lệnh và trình bày Slide 05, 07.
  - **Phạm Mạnh Hùng (`2A202603240` — Evaluation, Error Analysis & Presentation Lead):** Xây dựng `src/evaluate.py`, xuất `evidence/selected.csv`, `ablation_*`, 3 biểu đồ/lưới ảnh minh họa (`374545`, `411754`, `225670`, `252716`), thiết kế slide [slides_day16_de_a.html](presentation/slides_day16_de_a.html), kịch bản [presentation_script.md](presentation/presentation_script.md) và trình bày Slide 06–09.
- **Minh chứng thử thách bổ sung (+15đ Rubric):** So sánh `5` nhánh thí nghiệm (`Random 5-seed`, `CLIP MaxSim`, `DINOv2 MaxSim`, `Hybrid + Dedup`, `Small-Box Disagreement`) tại `evidence/ablation_table.csv` và `evidence/figures/ablation_seed_stability.png`.
- **Kịch bản demo trực tiếp:** Mở `presentation/slides_day16_de_a.html`, trình bày theo `presentation/presentation_script.md`, rồi chạy lệnh chấm nhanh và bộ kiểm thử ở phần cài đặt.

