# Báo cáo cá nhân · Day 23

- MSSV: `2A202603126`
- Họ và tên: Đinh Trường Phong
- Tên nhóm: `nhom7c` (K5 - L2A)

## Phần việc và bằng chứng

1. **Cài đặt quy tắc QC DMS trong `src/kiem_cabin.py`:**
   - **TODO-3 (`todo3_dms_su_kien_vs_frame`)**: Đối chiếu hai chiều giữa `events.csv` và `frames.csv` (`su_kien_vs_frame`, `frame_thieu_su_kien`), kiểm nhãn ngoài tập `GIA_TRI` (`gia_tri_khong_hop_le`) và sự kiện cùng loại chồng lấn (`chong_lan`).
   - **TODO-4 (`todo4_dms_ear`)**: Tính ngưỡng EAR theo từng clip/từng mắt dựa trên trung vị EAR ở các frame `eye=open`, cờ đoạn ≥ 5 frame có `eye=open` nhưng `EAR < 45%` mức mở (`ear_vs_nhan`), tránh cờ nhầm người đeo kính.
   - **TODO-5 (`todo5_bai3_cau_truc`)**: Kiểm tra cấu trúc 50 điểm Bài 3 theo `(clip, frame)` và gộp đoạn bằng `gop_frame()`: lặp `point_id` trong group (`trung_point_id`), thiếu hẳn skeleton (`thieu_skeleton`), `occluded=1 & outside=1` (`occ_va_out`), và đảo trái/phải theo ảnh (`dao_trai_phai`).
   - **Nâng cao (`tuychon_dms_mar_kich_ban`)**: Kiểm đoạn ≥ 10 frame có `MAR >= 0.55` nhưng `mouth != yawn` (`mar_vs_nhan`, không cờ nhầm nói chuyện) và đối chiếu số sự kiện với `kich_ban.csv` (`lech_kich_ban`).
   - **Kiểm chứng**: Bổ sung 4 unit test trong `tests/test_qc.py` (`12/12` pass); chấm thử `luyen/CAB-L01` đạt `8/8` loại lỗi DMS bắt buộc (100% recall DMS, 0 cờ nhầm).

2. **Kiểm tay cờ DMS trên lô `lo/CAB-B01`:**
   - Sinh `ket-qua/report_CAB-B01.csv` (19 cờ DMS) và xuất 16 ảnh/biểu đồ kiểm chứng bằng `src/xem.py` vào `ket-qua/issue/`.
   - Xác nhận 15 dòng issue DMS (`I-DMS-01` đến `I-DMS-15`) trong `ket-qua/issue_list.csv`, phân biệt rõ nguyên nhân và hành động sửa cho từng ca.

## Điều rút ra

- **Cờ đúng nhưng sửa khác chỗ (`I-DMS-05` — `cab_1003`, đoạn `154-171`, `ear_vs_nhan`):** Script gắn cờ đúng vì `EAR` của `mattrai` giảm sâu dưới 45% mức mở trong khi `eye=open`. Tuy nhiên, khi mở ảnh `ket-qua/issue/xem_cab_1003_f160.png`, mắt trái người lái vẫn mở rõ và có đốm lóa trắng ở góc tròng kính trái làm nhóm điểm Bài 3 (14–21) bị bẹp. Nếu sửa hàng loạt nhãn `eye=closed` theo cờ sẽ làm hỏng nhãn đúng; cách xử lý đúng là **giữ nguyên `eye=open` và đặt lại điểm `mattrai` (14–21)**.
- **Lỗi có thể bỏ lọt:** Quy tắc `mar_vs_nhan` dùng ngưỡng cứng `MAR >= 0.55` liên tục ≥ 10 frame để tránh cờ nhầm lúc nói chuyện (`talk` thường ≤ 0.30), nhưng nếu người lái ngáp khẽ/ngáp che tay (`mouth=occluded`) hoặc điểm môi trong bị `outside=1` thì script sẽ không tính được MAR và có thể bỏ lọt. Cách xử lý là kết hợp xem biểu đồ EAR/MAR (`xem.py ear`) và kiểm mẫu các clip có `mouth=occluded` hoặc `lech_kich_ban`.
