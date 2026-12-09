# Nhờ trợ lý AI viết quy tắc kiểm — Vị trí Bài 3 (`tuychon_bai3_vi_tri`)

Người thực hiện: Trương Duy Anh (`2A202603027` · `nhom7c` · K5 - L2A)  
Quy tắc cài đặt: `tuychon_bai3_vi_tri(L)` trong `src/kiem_cabin.py` (`diem_ngoai_hop`, `nhay_diem`, `thu_tu_doc`).

---

## Prompt gửi trợ lý AI (đủ 4 phần)

> **1. Dữ liệu vào:**
> - `dms/frames.csv`: các cột `clip, frame, face_x1, face_y1, face_x2, face_y2, eye, mouth, head, gaze, can_review` (30 fps; tọa độ hộp mặt tính theo pixel ảnh, `x` tăng sang phải, `y` tăng xuống dưới; `L["frames"][clip]` đã sắp tăng dần theo `frame`).
> - `dms/face_points.csv`: các cột `clip, frame, group, skeleton, point_id, x, y, occluded, outside`. Hàm có sẵn `diem_dung_duoc(L, clip, frame)` trả về `dict point_id -> (x, y)` cho các điểm có tọa độ và `outside == "0"`.
> - Hằng số có sẵn trong `src/cabin_chuan.py`: `SKELETON` gồm 7 nhóm (`longmaytrai` 0–4, `longmayphai` 5–9, `songmui` 10–13, `mattrai` 14–21, `matphai` 22–29, `moingoai` 30–41, `moitrong` 42–49), trái/phải tính theo ảnh.
> - Lưu ý bảo mật: chỉ cung cấp schema và tọa độ giả danh hóa, không dán ảnh mặt hay video.
>
> **2. Quy tắc (bám guideline Day 21 · Bài 3 và `docs/ma-quy-tac.md`):**
> Với từng `(clip, frame)` trên các điểm dùng được (`outside == "0"`, có `x, y`):
> - `diem_ngoai_hop` (mức `tb`): tồn tại điểm có `x < face_x1` hoặc `x > face_x2` hoặc `y < face_y1` hoặc `y > face_y2`.
> - `nhay_diem` (mức `tb`): giữa hai frame liên tiếp (`f == prev_f + 1`), tâm trung bình `(mean_x, mean_y)` của ít nhất một skeleton dịch chuyển `> 10%` bề rộng hộp mặt (`face_x2 - face_x1`). Không cờ trùng các skeleton đã có điểm ngoài hộp (`diem_ngoai_hop`) hoặc frame đang đảo trái/phải (`dao_trai_phai`), và không cờ lặp frame kế tiếp khi điểm quay về vị trí cũ sau cú nhảy 1 frame.
> - `thu_tu_doc` (mức `thap`): không thỏa thứ tự dọc `mean_y(mắt) < mean_y(mũi) < mean_y(miệng)` (với mắt = `mattrai + matphai`, mũi = `songmui`, miệng = `moingoai + moitrong`). Mức `thap` vì mặt ngửa (`head=up`) với camera táp-lô là ca hợp lệ cần người kiểm mở ảnh xác nhận.
>
> **3. Kết quả ra:**
> Gọi `flag("dms", clip, f"{s}-{t}", quy_tac, muc, "Bài 3", chi_tiet)` sau khi gộp các frame liên tiếp bằng `gop_frame()` để xuất đúng 7 cột `phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet` trong `ket-qua/report_CAB-B01.csv`.
>
> **4. Ràng buộc:**
> - Chỉ dùng thư viện chuẩn Python (`math`, `statistics`, `csv`) và các hàm có sẵn trong `src/kiem_cabin.py`, `src/cabin_chuan.py`.
> - Không đọc ảnh/video trong quy tắc kiểm; code ngắn gọn, dễ đọc, mỗi kiểm tra tách bạch.

---

## Thử trước khi tin (5 ca sai cố ý + 5 ca đúng)

Bộ dữ liệu kiểm thử giả lập dùng hộp mặt chuẩn `[100, 100, 200, 200]` (bề rộng `100 px`, ngưỡng nhảy 10% = `10 px`), tọa độ chuẩn `y_mat = 120`, `y_mui = 150`, `y_mieng = 180`.

### Bộ 5 ca SAI cố ý (kỳ vọng: 5/5 cờ)

| STT | Kịch bản thử | Dữ liệu đầu vào tóm tắt | Kết quả script | Đánh giá |
| --- | --- | --- | --- | --- |
| 1 | `SAI-1` | Điểm `11` (`songmui`) ở `(230, 150)` với `face_x2 = 200` | 1 cờ: `diem_ngoai_hop` (`0-0`, `tb`) | Đạt |
| 2 | `SAI-2` | Điểm `2` (`longmaytrai`) ở `(130, 80)` với `face_y1 = 100` | 1 cờ: `diem_ngoai_hop` (`0-0`, `tb`) | Đạt |
| 3 | `SAI-3` | Frame `0→1→2`: `mattrai` nhảy `+18 px` ở `f=1` rồi về lại ở `f=2` | 1 cờ: `nhay_diem` (`1-1`, `tb`) | Đạt |
| 4 | `SAI-4` | Mắt thấp hơn mũi: `y_mat = 160 >= y_mui = 150` | 1 cờ: `thu_tu_doc` (`0-0`, `thap`) | Đạt |
| 5 | `SAI-5` | Mũi thấp hơn miệng: `y_mui = 185 >= y_mieng = 180` | 1 cờ: `thu_tu_doc` (`0-0`, `thap`) | Đạt |

**Tổng bộ sai:** `5/5` cờ (100% recall).

### Bộ 5 ca ĐÚNG (kỳ vọng: 0/5 cờ)

| STT | Kịch bản thử | Dữ liệu đầu vào tóm tắt | Kết quả script | Đánh giá |
| --- | --- | --- | --- | --- |
| 1 | `DUNG-1` | Mặt chuẩn trong hộp `[100, 200]`, `y_mat=120 < y_mui=150 < y_mieng=180` | 0 cờ | Đạt |
| 2 | `DUNG-2` | Điểm nằm sát biên hộp mặt (`x=100`, `y=200`) | 0 cờ | Đạt |
| 3 | `DUNG-3` | Điểm `35` ở `(250, 250)` nhưng gắn `outside=1` (bị che/khẩu trang) | 0 cờ | Đạt |
| 4 | `DUNG-4` | `mattrai` dịch chuyển tự nhiên `+8 px` (`<= 10%` bề rộng mặt) giữa `f=0` và `f=1` | 0 cờ | Đạt |
| 5 | `DUNG-5` | Hai frame không liên tiếp (`f=0` và `f=5`) dịch `20 px` | 0 cờ | Đạt |

**Tổng bộ đúng:** `0/5` cờ (0 cờ nhầm).

---

## Kiểm chứng thực tế trên lô luyện (`luyen/CAB-L01`) và lô chấm (`lo/CAB-B01`)

- **Trên `luyen/CAB-L01` (đối chiếu `cham_report.py`):**
  - `diem_ngoai_hop`: `1/1` (`cab_9004`, `260-260`), 0 cờ nhầm.
  - `nhay_diem`: `1/1` (`cab_9001`, `150-150`), 0 cờ nhầm.
  - `thu_tu_doc`: 0 cờ nhầm.
  - Unit test bổ sung `test_bai3_position_checks` trong `tests/test_qc.py` pass (`13/13` tests OK).
- **Trên `lo/CAB-B01` (xác nhận bằng ảnh qua `src/xem.py`):**
  - `cab_1001` (`180-180`, `nhay_diem`): **lỗi thật** (`moingoai` nhảy lệch khỏi miệng ở `f180`, xem `ket-qua/issue/xem_cab_1001_f180.png`).
  - `cab_1007` (`90-90`, `diem_ngoai_hop`): **lỗi thật** (điểm `11` văng ra ngoài hộp mặt, xem `ket-qua/issue/xem_cab_1007_f90.png`).
  - `cab_1006` (`122-188`, `thu_tu_doc`, mức `thap`): **ca hợp lệ đối chứng** (người lái ngửa mặt `head=up` trước camera táp-lô nên mũi nằm cao hơn mắt trên ảnh 2D, xem `ket-qua/issue/xem_cab_1006_f155.png`).

---

## Những chỗ phải sửa lại từ bản code AI sinh ban đầu

1. **Báo trùng `nhay_diem` khi có `diem_ngoai_hop` và `dao_trai_phai`:** Bản đầu tính tâm mọi skeleton nên trên `luyen/CAB-L01` đã cờ nhầm thêm `cab_9002` (`160-190`, vốn là lỗi `dao_trai_phai`) và `cab_9004` (`260-260`, vốn là lỗi `diem_ngoai_hop`). Đã sửa bằng cách loại skeleton có điểm ngoài hộp khỏi tính tâm `nhay_diem` và bỏ qua bước so nhảy khi frame hiện tại hoặc trước đó đang bị đảo trái/phải.
2. **Bỏ lọt `thu_tu_doc` khi dùng `continue` sau `nhay_diem`:** Bản đầu dùng `continue` khi `jumped=True` để giữ `prev_tam`, vô tình bỏ qua kiểm tra `thu_tu_doc` trên cùng frame. Đã sửa thành chỉ cập nhật `prev_tam = cur_tam` khi `not jumped`, không dùng `continue`.
3. **Giới hạn đã biết:** Quy tắc `thu_tu_doc` chỉ xét thứ tự dọc 2D nên vẫn báo mức `thap` ở đoạn ngửa đầu `head=up` (cần người mở ảnh xác nhận là `hop_le` thay vì sửa tự động); quy tắc `nhay_diem` đo dịch chuyển tâm skeleton nên nếu chỉ 1 điểm trong skeleton lớn (như `moingoai` 12 điểm) lệch nhẹ `< 10%` bề rộng mặt sẽ không bị cờ.
