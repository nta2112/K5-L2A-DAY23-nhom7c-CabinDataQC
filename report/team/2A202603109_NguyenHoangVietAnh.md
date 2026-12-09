# Báo cáo cá nhân · Day 23

- MSSV: `2A202603109`
- Họ và tên: Nguyễn Hoàng Việt Anh
- Tên nhóm: `nhom7c` (K5 - L2A)

## Phần việc và bằng chứng

1. **Cài đặt quy tắc QC OMS trong `src/kiem_cabin.py`:**
   - **TODO-6 (`todo6_bai2_mat_na`, Bài 2 mặt nạ dây):** vẽ polygon `seatbelt` ra ảnh nhị phân (PIL + numpy) rồi kiểm:
     - `thieu_mat_na`: person `belt=fastened` mà ghế không có mặt nạ `part=diagonal`. Bỏ qua khi có mặt nạ chéo nằm trong box người (seat của người sai, để `seat_theo_hong` xử lý) hoặc khi hai vai 6/7 không Visible (ngực bị che, không có pixel dây để tô, để `belt_khong_can_cu` xử lý).
     - `mat_na_phu_tay`: cổ tay 10/11 Visible rơi vào pixel của mặt nạ dây chéo cùng ghế.
     - `mat_na_trung`: hai mặt nạ giao nhau > 30% diện tích mặt nạ nhỏ hơn.
   - **TODO-7 (`todo7_bai4_pose`, Bài 4 pose 17 điểm):** `thieu_pose` (person không có dòng nào trong `pose_points.csv`), `pose_occ_out` (điểm vừa `occluded=1` vừa `outside=1`), `pose_thieu_scope` (< 6 điểm Visible, còn mốc đầu 1–5, scope khác `UNCERTAIN_SCOPE`), `pose_dao_lr` (`x(7) >= x(6)` hoặc `x(13) >= x(12)`). Không kiểm cổ tay vì khoanh tay là hợp lệ.
   - **Nâng cao (`tuychon_oms_nang_cao`):** `seat_theo_hong` (trung điểm hông 12–13 nằm trong vùng ghế khác theo `so_do_ghe.json`), `belt_khong_can_cu` (`belt=fastened` mà hai vai không Visible), `ghe_tre_lech` (tâm box person nằm trong box `child_seat` khác seat), `ghe_tre_khong_tre` (mức `thap`: ghế trẻ em không có person child, phải mở ảnh).
   - **Kiểm chứng trên lô luyện `luyen/CAB-L01`:** trước khi làm, phần bắt buộc đạt precision 100%, recall 84.6% (thiếu 4 lỗi Bài 2/Bài 4). Sau khi làm: **precision 100%, recall 100% (26/26), 40/40 điểm script**. Điểm cộng bắt được 5/5 lỗi. `tests/test_qc.py` vẫn pass 13/13.

2. **Kiểm tay toàn bộ cờ OMS mức cao trên `lo/CAB-B01`:**
   - Chạy lại `ket-qua/report_CAB-B01.csv` (72 cờ, 10 cờ OMS mức `cao`), mở từng ảnh bằng `python src/xem.py oms lo/CAB-B01 <id>` và lưu vào `ket-qua/issue/xem_oms_<id>.png`.
   - Xác nhận 7 cờ mới là lỗi thật, ghi vào `ket-qua/issue_list.csv` từ `I-OMS-04` đến `I-OMS-10`:

     | Issue | Ảnh | Quy tắc | Kết luận |
     | --- | --- | --- | --- |
     | I-OMS-04 | 17 | `thieu_mat_na` | Thấy rõ dây chéo của person #117 ở S2 nhưng chỉ có mặt nạ lap |
     | I-OMS-05 | 19 | `mat_na_trung` | Hai mặt nạ lap S1 (#131, #132) nhân bản, cùng bbox |
     | I-OMS-06 | 21 | `mat_na_phu_tay` | Mặt nạ chéo #146 tô liền qua cổ tay 10 |
     | I-OMS-07 | 23 | `pose_dao_lr` | Pose S2 #160 đảo L/R theo ảnh |
     | I-OMS-08 | 26 | `pose_occ_out` | Cổ chân 14 của #180 bị ghế che nhưng gán cả outside |
     | I-OMS-09 | 28 | `pose_thieu_scope` | #194 chỉ 5/17 điểm Visible mà scope trống |
     | I-OMS-10 | 31 | `thieu_pose` | Person #206 ở S3 không có skeleton |

## Điều rút ra

- **Cờ cần kiểm tay:** `ghe_tre_khong_tre` không thể tự quyết từ nhãn. Trên lô luyện, ảnh 15 là trẻ ngồi trong ghế trẻ em nhưng thiếu nhãn person (lỗi thật), còn ảnh 16 là ghế trẻ em trống (hợp lệ), nhưng hai ảnh có annotation giống hệt nhau. Vì vậy quy tắc để mức `thap` và chỉ là hàng chờ mở ảnh. Đây cũng là lý do precision điểm cộng chỉ khoảng 50%.
- **Lỗi có thể bỏ lọt:** `mat_na_phu_tay` chỉ thử đúng một pixel tại toạ độ cổ tay. Nếu mặt nạ phủ bàn tay nhưng điểm cổ tay nằm ngay mép ngoài dây, hoặc cổ tay bị đánh `occluded`, script sẽ bỏ lọt. Ngoài ra `thieu_mat_na` cố ý bỏ qua người có hai vai bị che, nên ca "ngực bị che mà vẫn thấy dây" chỉ được bắt khi kiểm tay. Cách xử lý: mở thêm mẫu ảnh có `belt=fastened` không bị cờ, và nếu cần thì mở rộng kiểm tra thành một vùng bán kính quanh cổ tay.
