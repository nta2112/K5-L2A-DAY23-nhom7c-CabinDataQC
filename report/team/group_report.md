# Hồ sơ gói dữ liệu cabin GĐ2 - Ô 4: QC tự động (lô CAB-B01)

Người lập: Nhóm nhom7c (K5 - L2A) | Ngày: 09/12/2026 | Guideline: Day21-DMS Gán nhãn và kiểm tra, Day22-OMS và kiểm tra

## 1. Máy quét gì
| Phần | Số mục quét | Số cờ | Cờ mức cao |
|---|---|---|---|
| Hồ sơ (manifest, phiếu, chia tập, ma trận) | 354 dòng | 29 | 26 |
| DMS (frame, sự kiện, Bài 3) | 8 clip / 2.880 frame | 22 | 15 |
| OMS (Bài 1, 2, 4) | 40 ảnh / 264 nhãn | 21 | 10 |
| Tổng cộng | 354 dòng, 8 clip, 40 ảnh | 72 | 51 |

Số liệu trên lấy trực tiếp từ ket-qua/report_CAB-B01.csv (chạy bằng src/kiem_cabin.py bản đã làm đủ TODO-1 đến TODO-7 và 4 phần nâng cao). Trong 72 cờ có 51 cờ mức cao, 14 cờ trung bình và 7 cờ mức thấp. Trước khi chạy trên CAB-B01, nhóm đã test script trên lô luyện CAB-L01, phần bắt buộc đạt precision 100% và recall 100% (26/26), phần nâng cao bắt được 5/5 lỗi.

## 2. Người xem gì
- Nhóm đã mở ảnh/video và đối chiếu bảng cho 43 cờ, ghi lại trong ket-qua/issue_list.csv. Cách chọn mẫu: mở hết toàn bộ 10/10 cờ OMS mức cao (gồm cả Bài 1, Bài 2 và Bài 4) cộng thêm 3 cờ OMS nâng cao mức trung bình (I-OMS-11 đến I-OMS-13), 18 cờ DMS/Bài 3 và 12 cờ Hồ sơ rải đều các loại lỗi danh tính, phiếu đồng ý, chia tập và ma trận. Ảnh xác nhận lưu ở thư mục ket-qua/issue/.
- Kết quả sau khi kiểm tay: 42 ca là lỗi thật, 1 ca hợp lệ là I-DMS-17 (clip cab_1006, đoạn 122-188 bị cờ thu_tu_doc mức thấp vì tài xế ngửa mặt head=up nên trên ảnh mũi nằm cao hơn mắt, mở ảnh ra thấy điểm vẫn bám đúng). Precision ước lượng đạt 97,7% (42/43), riêng các quy tắc bắt buộc là 100%. Ngoài ra có 1 ca cờ đúng nhưng chỗ cần sửa lại khác là I-DMS-05 (cab_1003, 154-171, ear_vs_nhan): mở frame lên thấy mắt tài xế vẫn mở, chỉ bị lóa kính làm lệch điểm Bài 3 nên cần sửa lại điểm mattrai (14-21) chứ không đổi nhãn eye=open.
- Kiểm tay ngoài cờ: nhóm có mở ngẫu nhiên thêm 3 ảnh OMS không bị báo cờ (oms_0001, oms_0002, oms_0004) và chưa thấy sót lỗi nào (ước lượng lỗi lọt khoảng 0% trên mẫu nhỏ này, nhưng vẫn cần để ý các lỗi script không bắt được ở mục dưới).

## 3. Rủi ro đã biết (nói thật phần còn lọt)
- Các lỗi script không tự thấy được:
  - Những lỗi phải nhìn bằng mắt như box vẽ hơi lỏng hoặc cắt mất một phần người/ghế, quên không vẽ nhãn cho đối tượng, hay người ngáp khẽ/che miệng (mouth=occluded) nên không tính được MAR. Với landmark Bài 3, nếu chỉ 1 điểm lệch nhẹ dưới 10% chiều rộng mặt thì quy tắc nhay_diem cũng sẽ bỏ qua.
  - Ở Bài 2 OMS, mat_na_phu_tay hiện chỉ kiểm đúng tọa độ điểm cổ tay (10, 11) khi Visible. Nếu mặt nạ tô lẹm sang bàn tay nhưng điểm cổ tay nằm sát mép ngoài dây hoặc bị đánh occluded thì script không bắt được. Còn thieu_mat_na đang bỏ qua ca hai vai bị che nên nếu ngực bị che nhưng vẫn thấy một đoạn dây thì cần người kiểm tay thêm.
- Các quy tắc hay báo nhầm hoặc dễ hiểu sai:
  - ghe_tre_khong_tre (mức thấp, 6 cờ): nhìn dữ liệu nhãn không thể biết đó là ghế trẻ em trống thật hay người gán quên box person child, bắt buộc phải mở ảnh mới quyết được.
  - thu_tu_doc (mức thấp, 1 cờ): dễ báo nhầm khi tài xế ngửa đầu trước camera táp-lô như ca I-DMS-17, nên nhóm để mức thấp để mở kiểm chứ không sửa theo máy.
  - ear_vs_nhan: có thể do sai nhãn eye (I-DMS-07) hoặc do lệch điểm landmark vì lóa kính (I-DMS-05), lúc nào cũng phải xem frame trước khi sửa.
  - lech_kich_ban: là cờ báo ở cấp clip nên hay đi kèm các cờ chi tiết hơn (frame_thieu_su_kien, su_kien_qua_ngan, chong_lan), khi đếm lỗi cần nhìn chéo để khỏi tính đúp.

## 4. Quyết định lô: Release / Hold / Rework
- Quyết định: Rework
- Lý do (dẫn mã issue):
  - Hồ sơ đang dính nhiều lỗi không thể bỏ qua về quyền riêng tư và phiếu đồng ý.
  - Phần chia tập và độ phủ cũng có vấn đề: 3 ảnh synthetic nằm trong tập test (I-HS-10), P002 bị chia vào cả train lẫn test (I-HS-11), và 3 ô ma trận chưa đủ 10 clip thật.
  - Nhãn DMS và OMS còn nhiều lỗi mức cao: sự kiện bị đặt lệch, gõ ngược start/end, quá ngắn, chồng lấn hoặc thiếu hẳn (I-DMS-01 đến I-DMS-03, I-DMS-06 đến I-DMS-09, I-DMS-13, I-DMS-14); landmark Bài 3 bị đảo trái/phải, trùng ID, thiếu skeleton, vừa occluded vừa outside, điểm nhảy hoặc văng ngoài hộp mặt (I-DMS-04, I-DMS-05, I-DMS-10 đến I-DMS-12, I-DMS-16, I-DMS-18); bên OMS có 10 lỗi mức cao.
- Việc phải xong trước khi gửi khách:
  1. Dọn sạch phần hồ sơ: xóa 5 clip và nhãn của P021 (C021), đổi tên file ẩn danh và xóa GPS/biển số trong manifest.csv, tạm giữ các clip lỗi phiếu (I-HS-05, I-HS-07 đến I-HS-09), rút ảnh synthetic khỏi tập test, gom hết clip của P002 về một tập và thu bù cho 3 ô ma trận đang thiếu.
  2. Sửa toàn bộ nhãn DMS/Bài 3 bị lỗi thật (I-DMS-01 đến I-DMS-16, I-DMS-18), giữ nguyên ca hợp lệ I-DMS-17.
  3. Sửa hết 10 lỗi OMS mức cao (I-OMS-01 đến I-OMS-10) và 3 lỗi OMS nâng cao đã xác nhận (I-OMS-11 đến I-OMS-13), rà nốt các cờ mức thấp (ghe_tre_khong_tre), sau đó chạy lại src/kiem_cabin.py đảm bảo không còn cờ mức cao rồi mới cho Release.
