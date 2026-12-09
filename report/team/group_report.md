# Hồ sơ gói dữ liệu cabin GĐ2 — Ô 4: QC tự động (lô CAB-B01)

Người lập: Trương Duy Anh (`2A202603027` · Nhóm `nhom7c` · K5 - L2A)   Ngày: 2026-12-09   Guideline: Day21-DMS Gán nhãn và kiểm tra · Day22-OMS và kiểm tra

## 1. Máy quét gì
| Phần | Số mục quét | Số cờ | Cờ mức cao |
|---|---|---|---|
| Hồ sơ (manifest, phiếu, chia tập, ma trận) | 354 dòng | 29 | 26 |
| DMS (frame, sự kiện, Bài 3) | 8 clip / 2.880 frame | 22 | 15 |
| OMS (Bài 1, 2, 4) | 40 ảnh / 264 nhãn | 3 | 3 |
| **Tổng cộng** | **354 dòng · 8 clip · 40 ảnh** | **54** | **44** |

*(Số liệu khớp trực tiếp với `ket-qua/report_CAB-B01.csv` sinh từ `src/kiem_cabin.py` hiện tại: 44 cờ mức `cao`, 9 cờ mức `tb`, 1 cờ mức `thap`. Phần OMS hiện mới chạy `oms_bai1_co_ban`; `TODO-6`, `TODO-7` và `tuychon_oms_nang_cao` sẽ được cập nhật lại số liệu sau khi tích hợp.)*

## 2. Người xem gì
- **Đã mở ảnh/video và bảng đối chiếu:** `33` cờ trong `ket-qua/issue_list.csv` (cách chọn: toàn bộ `3/3` cờ OMS mức `cao` hiện có, `18` cờ DMS & Bài 3 kèm ảnh/biểu đồ xuất bằng `src/xem.py` trong `ket-qua/issue/`, và `12` cờ Hồ sơ đại diện đủ mọi nhóm quy tắc danh tính, phiếu đồng ý, chia tập và ma trận phủ).
- **Trong số đã mở:** `32` lỗi thật (`loi_that`), `1` hợp lệ (`hop_le`: `I-DMS-17` — `cab_1006`, `122-188`, quy tắc `thu_tu_doc` mức `thap`, xác nhận người lái ngửa mặt `head=up` hợp lệ) → **precision ước lượng = `97,0%`** (`32/33`; riêng phần quy tắc bắt buộc là `100%`). Ngoài ra có 1 ca *"cờ đúng nhưng sửa khác chỗ"*: `I-DMS-05` (`cab_1003`, `154-171`, `ear_vs_nhan` — mắt trái vẫn mở, do lóa kính làm điểm Bài 3 lệch nên phải đặt lại điểm `mattrai` 14–21 và giữ nguyên `eye=open`).
- **Mẫu kiểm tay ngoài cờ (ảnh/clip KHÔNG bị cờ):** đã mở kiểm tra `3` ảnh OMS không bị cờ (`oms_0001`, `oms_0002`, `oms_0004`), thấy `0` lỗi Bài 1 → ước lượng lỗi lọt ở các quy tắc đã cài đặt thấp (`≈ 0%` trên mẫu nhỏ), nhưng **chưa đánh giá hết lỗi lọt của Bài 2 (mặt nạ dây) và Bài 4 (pose)** do chưa chạy `TODO-6/7`.

## 3. Rủi ro đã biết (nói thật phần còn lọt)
- **Loại lỗi script không thấy được:**
  - Nhóm kiểm tra OMS **Bài 2** (`thieu_mat_na`, `mat_na_phu_tay`, `mat_na_trung`), **Bài 4** (`thieu_pose`, `pose_occ_out`, `pose_thieu_scope`, `pose_dao_lr`) và **OMS nâng cao** (`belt_khong_can_cu`, `ghe_tre_lech`, `ghe_tre_khong_tre`, `seat_theo_hong`) chưa được cài trong `src/kiem_cabin.py` tại thời điểm lập báo cáo nên chắc chắn còn bỏ lọt lỗi ở các mảng này.
  - Các lỗi định tính mà quy tắc hình học không bắt được: box người/ghế lỏng hoặc cắt thiếu, bỏ sót đối tượng hoàn toàn (missed label), người ngáp khẽ/che tay (`mouth=occluded`) không tính được MAR, hoặc một điểm đơn lẻ trong skeleton lớn lệch nhẹ `< 10%` bề rộng mặt.
- **Quy tắc còn báo nhầm hoặc dễ gây hiểu nhầm:**
  - `thu_tu_doc` (mức `thap`): sẽ báo trên các đoạn tài xế ngửa mặt (`head=up`) trước camera táp-lô (`I-DMS-17`). Cách xử lý: giữ mức `thap` để người kiểm mở ảnh đối chứng thay vì sửa hàng loạt.
  - `ear_vs_nhan`: báo chung cho cả lỗi sai nhãn `eye` (`I-DMS-07`) và lỗi lệch điểm Bài 3 do lóa kính (`I-DMS-05`), luôn phải mở frame video bằng `src/xem.py` trước khi quyết định sửa nhãn hay sửa điểm.
  - `lech_kich_ban`: là cờ cấp clip tổng hợp, thường đi kèm các cờ chi tiết hơn (`frame_thieu_su_kien`, `su_kien_qua_ngan`, `chong_lan`), cần đối chiếu chéo để tránh đếm trùng lỗi.

## 4. Quyết định lô: Release / Hold / Rework
- **Quyết định:** **Rework** (tạm giữ lô, không Release cho đến khi sửa xong toàn bộ lỗi nghiêm trọng và chạy lại QC đầy đủ).
- **Lý do (dẫn mã issue):**
  1. **Vi phạm quyền riêng tư và phiếu đồng ý (bắt buộc chặn Release):** lộ tên thật trong tên tệp (`I-HS-01`, `I-HS-02`), tọa độ GPS (`I-HS-03`), biển số xe (`I-HS-04`); còn 5 clip của người tham gia `P021` đã rút đồng ý `C021` (`I-HS-06`); clip thật thiếu phiếu (`I-HS-05`), phiếu do nhân viên tick sẵn (`I-HS-07`), sai người (`I-HS-08`), thiếu mục `rut_lai` (`I-HS-09`).
  2. **Lỗi chia tập và thiếu độ phủ ma trận:** 3 ảnh synthetic lọt vào tập test (`I-HS-10`), rò rỉ danh tính `P002` giữa train và test (`I-HS-11`), 3 ô ma trận thiếu clip thật (`I-HS-12`, riêng `khau_trang|nang_gat` = 0/10).
  3. **Lỗi nhãn DMS, Bài 3 và OMS mức `cao`:** lệch/đảo/chồng/thiếu sự kiện và nhãn frame (`I-DMS-01`..`I-DMS-03`, `I-DMS-06`..`I-DMS-09`, `I-DMS-13`, `I-DMS-14`), lỗi cấu trúc & vị trí landmark Bài 3 (`I-DMS-04`, `I-DMS-05`, `I-DMS-10`..`I-DMS-12`, `I-DMS-16`, `I-DMS-18`), và 3 lỗi OMS Bài 1 mức `cao` (`I-OMS-01`..`I-OMS-03`).
- **Việc phải xong trước khi gửi khách:**
  1. **Hồ sơ:** xóa ngay 5 clip và nhãn liên quan của `P021` (`C021`); ẩn danh tên tệp và xóa GPS/biển số trong `manifest.csv`; tạm giữ các clip thiếu/sai phiếu (`I-HS-05`, `I-HS-07`..`I-HS-09`); chuyển ảnh synthetic ra khỏi tập test và gom toàn bộ clip `P002` về một tập (`I-HS-10`, `I-HS-11`); thu bổ sung clip thật cho 3 ô ma trận thiếu (`I-HS-12`).
  2. **Nhãn DMS/Bài 3 & OMS:** sửa toàn bộ các issue `loi_that` (`I-DMS-01`..`I-DMS-16`, `I-DMS-18`, `I-OMS-01`..`I-OMS-03`) theo đúng hành động trong `ket-qua/issue_list.csv` (giữ nguyên ca hợp lệ `I-DMS-17`).
  3. **Tích hợp & chạy lại QC:** hoàn thiện `TODO-6`, `TODO-7`, `tuychon_oms_nang_cao`, chạy lại `python src/kiem_cabin.py lo/CAB-B01 --out ket-qua/report_CAB-B01.csv`, kiểm tay toàn bộ cờ OMS mức `cao` mới sinh ra rồi cập nhật chốt Ô 4 trước khi Release.
