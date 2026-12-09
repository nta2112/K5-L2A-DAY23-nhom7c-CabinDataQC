# Báo cáo cá nhân · Day 23

- MSSV: `2A202603027`
- Họ và tên: Trương Duy Anh
- Tên nhóm: `nhom7c` (K5 - L2A)

## Phần việc và bằng chứng

1. **Cài đặt quy tắc Vị trí Bài 3 (`tuychon_bai3_vi_tri`) và Prompt AI:**
   - Cài đặt 3 quy tắc `diem_ngoai_hop`, `nhay_diem` và `thu_tu_doc` trong `src/kiem_cabin.py` (kèm xử lý loại trừ báo trùng `nhay_diem` với `diem_ngoai_hop`/`dao_trai_phai` và không lặp frame sau cú nhảy 1 khung).
   - Bổ sung unit test `test_bai3_position_checks` trong `tests/test_qc.py` (`13/13` tests pass); chấm thử `luyen/CAB-L01` đạt `1/1` `diem_ngoai_hop`, `1/1` `nhay_diem`, `0` cờ nhầm.
   - Hoàn thiện `ket-qua/prompt_ai.md` đủ 4 phần theo mẫu, chạy thực tế bộ thử `5/5` ca sai cố ý và `0/5` ca đúng, kèm ghi chép các lỗi đã chỉnh sửa từ bản code AI sinh ban đầu.

2. **Chuẩn hóa `ket-qua/issue_list.csv` và kiểm tay cờ `CAB-B01`:**
   - Sinh lại `ket-qua/report_CAB-B01.csv` (`54` cờ), xuất và mở kiểm chứng `6` ảnh mới trong `ket-qua/issue/` (`xem_cab_1001_f180.png`, `xem_cab_1006_f155.png`, `xem_cab_1007_f90.png`, `xem_oms_3.png`, `xem_oms_9.png`, `xem_oms_12.png`).
   - Chuẩn hóa `ket-qua/issue_list.csv` thành `33` issue đã xác nhận (`18` DMS, `3/3` OMS mức `cao` hiện có, `12` Hồ sơ), đối chiếu khớp 100% với `ket-qua/report_CAB-B01.csv`.

3. **Viết Ô 4 (`report/team/group_report.md`):**
   - Tổng hợp đầy đủ số liệu máy quét (`54` cờ / `44` mức cao), kết quả kiểm tay (`32/33` lỗi thật, `1` hợp lệ, precision ước lượng `97,0%`), mẫu kiểm ngoài cờ (`3` ảnh OMS không bị cờ), rủi ro bỏ lọt và quyết định lô **`Rework`** kèm mã issue cụ thể.

## Điều rút ra

- **Ca cờ cần kiểm tay để phân biệt hợp lệ (`I-DMS-17` — `cab_1006`, đoạn `122-188`, `thu_tu_doc` mức `thap`):** Script báo đúng hiện tượng `mean_y(mắt) >= mean_y(mũi)` trên ảnh 2D, nhưng khi mở `ket-qua/issue/xem_cab_1006_f155.png`, người lái đang ngửa đầu (`head=up`) trước camera táp-lô khiến sống mũi nằm cao hơn đường ngang mắt một cách tự nhiên và các điểm Bài 3 bám đúng khuôn mặt. Vì vậy phải xác nhận là **`hop_le`** và giữ nguyên, tuyệt đối không sửa tự động theo cờ.
- **Lỗi có thể bỏ lọt và cách xử lý:** Quy tắc `nhay_diem` đo dịch chuyển tâm trung bình từng skeleton (`> 10%` bề rộng mặt), nên nếu chỉ một điểm đơn lẻ trong skeleton lớn (ví dụ `moingoai` 12 điểm) lệch nhẹ dưới ngưỡng thì có thể lọt; ngoài ra phần OMS Bài 2 và Bài 4 chưa được tích hợp `TODO-6/7` nên còn bỏ lọt lỗi mặt nạ dây và pose. Cách xử lý là kiểm tay bổ sung mẫu ngoài cờ và chạy lại toàn bộ `kiem_cabin.py` ngay sau khi nhóm ghép đủ `TODO-6/7`.
