# Báo cáo cá nhân - Day 23

- MSSV: 2A202603110
- Họ và tên: Nguyễn Trường An
- Tên nhóm: nhom7c (K5 - L2A)

## Phần việc và bằng chứng

1. Cài đặt quy tắc QC mảng Hồ sơ trong src/kiem_cabin.py:
   - TODO-1 và bỏ lời gọi hoso_thieu_phieu_co_ban trong main(): chỉ kiểm phiếu đồng ý với các clip source=real (bỏ qua synthetic để tránh cờ nhầm), kiểm tra mã phiếu có tồn tại, đủ 6 ô tick (muc_dich, du_lieu, thoi_han, rut_lai, lien_he, don_vi), nguoi_tick=nguoi_tham_gia và trang_thai=hieu_luc.
   - TODO-2: kiểm tra dữ liệu synthetic không được nằm ở tập test (synth_trong_test), không để một person_id xuất hiện ở cả train và test (ro_ri_nguoi), và đếm clip thật theo cặp so với muc_tieu_moi_o trong muc_tieu.json.
   - Danh tính cơ bản và nâng cao: sửa regex để không bắt nhầm chuỗi GPS tắt, đồng thời bắt thêm tên chữ thường theo họ Việt Nam, tọa độ không ghi chữ GPS và biển số xe.
   - Kiểm chứng trên lô luyện luyen/CAB-L01: đạt 100% recall và 100% precision trên toàn bộ mảng Hồ sơ, không báo nhầm ảnh synthetic hay dòng ghi GPS tắt.

2. Tích hợp, đối chiếu và soát hồ sơ nộp nhóm:
   - Lập bảng phân công TEAM.md, ghép code của cả 4 thành viên vào src/kiem_cabin.py và chạy kiểm tra cuối trên luyen/CAB-L01 đạt precision 100%, recall 100% (26/26, 40/40 điểm script bắt buộc) và 5/5 lỗi điểm cộng, 13/13 unit test trong tests/test_qc.py đều pass.
   - Chạy tái tạo và đối chiếu khớp hoàn toàn với ket-qua/report_CAB-B01.csv, kiểm tra  đủ 43 issue gồm toàn bộ 10/10 cờ OMS mức cao , bổ sung xác nhận 3 cờ OMS nâng cao và cập nhật số liệu vào report/team/group_report.md.
   - Kiểm chéo mảng DMS và đối chiếu các issue Hồ sơ (I-HS-01 đến I-HS-12) trên bảng manifest.csv, phieu_dong_y.csv, chia_tap.csv.

## Điều rút ra

- Cờ cần kiểm tay: quy tắc kiểm danh tính theo từ khóa rất dễ báo nhầm nếu viết đơn giản. Ví dụ trong lô luyện CAB-L01 có dòng cab_2019.mp4 ghi chú "GPS tắt", bản starter bắt theo chữ GPS nên báo nhầm là lộ vị trí, trong khi thực tế không hề có tọa độ.
- Lỗi có thể bỏ lọt: phần kiểm tên thật chữ thường (danh_tinh_ten_nang_cao) chỉ đối chiếu theo danh sách họ phổ biến có dấu phân cách như dấu chấm hoặc gạch dưới, nên nếu người thu thập viết liền không dấu hoặc dùng họ hiếm thì script sẽ bỏ lọt. Ngoài ra script chỉ kiểm tra bảng phieu_dong_y.csv trên file CSV, không kiểm được ảnh chụp chữ ký thật có khớp người tham gia hay không.
