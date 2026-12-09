"""kiem_cabin.py — script QC lô cabin, Day 23 · GĐ2 (bản học viên).

Chạy:   python src/kiem_cabin.py lo/CAB-B01 --out report.csv
Chấm thử trên lô luyện:  python src/kiem_cabin.py luyen/CAB-L01 --out r.csv
                         python src/cham_report.py r.csv luyen/dap_an_CAB-L01.csv

Mỗi dòng report là MỘT CÂU HỎI cho người kiểm, chưa phải kết luận (Day 21).
Cột report: phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet
  phan      : hoso | dms | oms
  doi_tuong : hoso -> tên file / consent_id / person_id / "ma_tran"
              dms  -> mã clip        oms -> image_id
  vi_tri    : dms  -> "start-end" (frame, tính cả hai đầu), để trống nếu cấp clip
              oms  -> "ann=<id>[;<id>...]"
              hoso -> tên cột liên quan: file | ghi_chu | consent_id | split; ô ma trận: "<phu_kien>|<light>"
  muc       : cao | tb | thap

Đã có sẵn (lấy từ script trong video Day 21, 22, 23):
  hoso_danh_tinh_co_ban, hoso_thieu_phieu_co_ban, dms_bang_su_kien, oms_bai1_co_ban
Phần TODO-1 … TODO-7 là phần bắt buộc của Lab. Phần TUỲ CHỌN (+) có điểm cộng.
Được nhờ trợ lý AI viết code, nhưng: quy tắc lấy từ guideline, không để AI đoán;
chạy thử trên dòng sai cố ý và dòng đúng trước khi tin; không dán ảnh mặt vào AI.
"""
import argparse, csv, json, math, os, re, statistics
from collections import Counter, defaultdict

from cabin_chuan import (GIA_TRI, SU_KIEN, SO_FRAME_TOI_THIEU, SKELETON, EAR_DIEM, GHE,
                         THUOC_TINH_PERSON, CAP_POSE, MOC_DAU, NGUONG_POSE_VISIBLE,
                         doc_csv, ear_mat, mar, runs, doc_coco)

FLAGS = []
def flag(phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet):
    FLAGS.append(dict(phan=phan, doi_tuong=str(doi_tuong), vi_tri=vi_tri, quy_tac=quy_tac,
                      muc=muc, bai=bai, chi_tiet=chi_tiet))

def gop_frame(frames, gap=1):
    """[3,4,5,9,10] -> [[3,5],[9,10]]: gộp frame liền nhau để báo theo đoạn."""
    out = []
    for f in sorted(set(frames)):
        if out and f - out[-1][1] <= gap: out[-1][1] = f
        else: out.append([f, f])
    return out

# =====================================================================
# Nạp lô — đã viết sẵn, không cần sửa
# =====================================================================
def nap_lo(lo):
    L = {}
    hd, dd, od = (os.path.join(lo, x) for x in ("hoso", "dms", "oms"))
    L["manifest"] = doc_csv(os.path.join(hd, "manifest.csv"))
    L["nguoi"] = {r["person_id"]: r for r in doc_csv(os.path.join(hd, "nguoi_tham_gia.csv"))}
    L["phieu"] = {r["consent_id"]: r for r in doc_csv(os.path.join(hd, "phieu_dong_y.csv"))}
    L["chia_tap"] = {r["file"]: r["split"] for r in doc_csv(os.path.join(hd, "chia_tap.csv"))}
    L["kich_ban"] = {r["scenario"]: r for r in doc_csv(os.path.join(hd, "kich_ban.csv"))}
    L["muc_tieu"] = json.load(open(os.path.join(hd, "muc_tieu.json"), encoding="utf-8"))
    # DMS
    L["frames"] = defaultdict(list)                    # clip -> list dòng frames.csv (đã sắp theo frame)
    for r in doc_csv(os.path.join(dd, "frames.csv")):
        L["frames"][r["clip"]].append(r)
    for c in L["frames"]:
        L["frames"][c].sort(key=lambda r: int(r["frame"]))
    L["events"] = defaultdict(list)                    # clip -> list dòng events.csv
    for r in doc_csv(os.path.join(dd, "events.csv")):
        L["events"][r["clip"]].append(r)
    L["diem"] = defaultdict(list)                      # (clip, frame) -> list dòng face_points.csv
    with open(os.path.join(dd, "face_points.csv"), newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            L["diem"][(r["clip"], int(r["frame"]))].append(r)
    # OMS
    L["coco"], L["ten_lop"] = doc_coco(os.path.join(od, "instances_default.json"))
    L["anh"] = defaultdict(list)                       # image_id -> list annotation
    for a in L["coco"]["annotations"]:
        L["anh"][a["image_id"]].append(a)
    L["pose"] = defaultdict(dict)                      # person_ann_id -> {point: dòng pose_points.csv}
    for r in doc_csv(os.path.join(od, "pose_points.csv")):
        L["pose"][int(r["person_ann_id"])][int(r["point"])] = r
    L["vung_ghe"] = json.load(open(os.path.join(od, "so_do_ghe.json"), encoding="utf-8"))["vung"]
    return L

def diem_dung_duoc(L, clip, frame):
    """dict point_id -> (x, y) cho các điểm có toạ độ và không Outside."""
    return {int(p["point_id"]): (float(p["x"]), float(p["y"]))
            for p in L["diem"][(clip, frame)] if p["x"] != "" and p["outside"] == "0"}

# =====================================================================
# ĐÃ CÓ SẴN — bản cơ bản theo video
# =====================================================================
def hoso_danh_tinh_co_ban(L):
    """Kiểm danh tính cơ bản: tên dạng Ho_Ten và GPS kèm toạ độ (không cờ 'GPS tắt')."""
    bt_ten = re.compile(r"[A-Z][a-z]+_[A-Z][a-z]+")
    bt_gps = re.compile(r"(?i)gps[^\d-]{0,10}-?\d{1,2}\.\d{3,}")
    for r in L["manifest"]:
        for cot in ("file", "ghi_chu"):
            val = r.get(cot, "")
            if bt_ten.search(val):
                flag("hoso", r["file"], cot, "danh_tinh_ten", "cao", "Ô 2", f"tên thật trong {cot}: {val}")
            if bt_gps.search(val):
                flag("hoso", r["file"], cot, "danh_tinh_gps", "cao", "Ô 2", f"toạ độ GPS trong {cot}: {val}")

def hoso_thieu_phieu_co_ban(L):
    """Video: ai chưa có mã phiếu thì in THIEU PHIEU. (Bản này còn ngây thơ — xem TODO-1.)"""
    for r in L["manifest"]:
        if not r["consent_id"]:
            flag("hoso", r["file"], "consent_id", "thieu_phieu", "cao", "Ô 2", "THIEU PHIEU")

def dms_bang_su_kien(L):
    """Video Day 21 · chặng 5: check_events.py (đã sửa: nhắm mắt <= 15 frame là quá ngắn)."""
    for clip, evs in L["events"].items():
        for e in evs:
            s, t, ten = int(e["start"]), int(e["end"]), e["event"]
            if t < s:
                flag("dms", clip, f"{t}-{s}", "end_nho_hon_start", "cao", "DMS", f"dòng {e['row']}: end < start")
                continue
            if t - s + 1 < SO_FRAME_TOI_THIEU.get(ten, 1):
                flag("dms", clip, f"{s}-{t}", "su_kien_qua_ngan", "cao", "DMS", f"dòng {e['row']}: {ten} {t-s+1} frame")

def oms_bai1_co_ban(L):
    """Video Day 22 (kiem_oms.py) + Day 23 (check_oms.py đã sửa: chỉ đếm person, trừ 1 người lớn + 1 trẻ)."""
    ten = L["ten_lop"]
    for img, anns in L["anh"].items():
        ghe = defaultdict(list)
        for a in anns:
            if ten[a["category_id"]] != "person":
                continue
            at = a.get("attributes", {})
            thieu = [k for k in ("seat", "age", "belt") if not at.get(k)]
            if thieu:
                flag("oms", img, f"ann={a['id']}", "thieu_thuoc_tinh", "cao", "Bài 1", "THIEU " + ",".join(thieu))
            if at.get("age") == "child" and at.get("seat") == "S1":
                flag("oms", img, f"ann={a['id']}", "tre_ghe_lai", "cao", "Bài 1", "TRE O GHE LAI")
            if at.get("seat"):
                ghe[at["seat"]].append(a)
        for s, ps in ghe.items():
            tuoi = [p.get("attributes", {}).get("age") or "chua_gan" for p in ps]
            if len(ps) > 1 and not (len(ps) == 2 and {"adult", "child"} == set(tuoi)):
                flag("oms", img, "ann=" + ";".join(str(p["id"]) for p in ps), "trung_ghe", "cao", "Bài 1", f"ghế {s}: {tuoi}")

# =====================================================================
# TODO — BẮT BUỘC
# =====================================================================
def todo1_hoso_phieu(L):
    """TODO-1 (Ô 2). Thay hoso_thieu_phieu_co_ban bằng kiểm phiếu thật sự:
    - chỉ clip source=real mới cần phiếu (synthetic không có người thật);
    - consent_id phải có trong phieu_dong_y.csv và đúng person_id của clip;
    - phiếu hợp lệ: đủ 6 ô tick (muc_dich, du_lieu, thoi_han, rut_lai, lien_he, don_vi),
      nguoi_tick = nguoi_tham_gia (tự nguyện), trang_thai khác da_rut.
    Gợi ý: báo theo từng file của manifest, doi_tuong = tên file.
    """
    cac_o_tick = ("muc_dich", "du_lieu", "thoi_han", "rut_lai", "lien_he", "don_vi")
    for r in L["manifest"]:
        if r.get("source") != "real":
            continue
        cid = (r.get("consent_id") or "").strip()
        if not cid:
            flag("hoso", r["file"], "consent_id", "thieu_phieu", "cao", "Ô 2", "clip thật thiếu consent_id")
            continue
        p = L["phieu"].get(cid)
        if not p:
            flag("hoso", r["file"], "consent_id", "phieu_khong_ton_tai", "cao", "Ô 2", f"không có phiếu {cid}")
            continue
        if p.get("person_id") != r.get("person_id"):
            flag("hoso", r["file"], "consent_id", "phieu_sai_nguoi", "cao", "Ô 2",
                 f"phiếu {cid} của {p.get('person_id')}, clip của {r.get('person_id')}")
        ly_do = []
        thieu_o = [k for k in cac_o_tick if p.get(k) != "1"]
        if thieu_o:
            ly_do.append("thiếu tick " + ",".join(thieu_o))
        if p.get("nguoi_tick") != "nguoi_tham_gia":
            ly_do.append(f"nguoi_tick={p.get('nguoi_tick')}")
        if p.get("trang_thai") == "da_rut" or p.get("trang_thai") != "hieu_luc":
            ly_do.append(f"trang_thai={p.get('trang_thai')}")
        if ly_do:
            flag("hoso", r["file"], "consent_id", "phieu_khong_hop_le", "cao", "Ô 2",
                 f"phiếu {cid}: " + "; ".join(ly_do))

def todo2_hoso_chia_tap_ma_tran(L):
    """TODO-2 (Ô 1, Ô 3).
    a) chia_tap.csv: synthetic không được nằm ở test; một person_id không được có clip ở cả train và test
       (báo doi_tuong = person_id).
    b) Ma trận phủ: đếm clip THẬT theo (phu_kien của người, light). Phụ kiện lấy từ nguoi_tham_gia.csv
       qua person_id. Ô nào < muc_tieu.json["muc_tieu_moi_o"] -> flag("hoso", "ma_tran", "kinh|ham", "o_thieu", ...).
    """
    tap_cua_nguoi = defaultdict(set)
    dem_o = Counter()
    for r in L["manifest"]:
        fname = r["file"]
        split = L["chia_tap"].get(fname, "")
        src = r.get("source", "")
        pid = r.get("person_id", "")
        if src != "real" and split == "test":
            flag("hoso", fname, "split", "synth_trong_test", "cao", "Ô 3",
                 f"dữ liệu {src} nằm ở tập test")
        if pid and split in ("train", "test"):
            tap_cua_nguoi[pid].add(split)
        if src == "real":
            nguoi = L["nguoi"].get(pid)
            if nguoi:
                dem_o[(nguoi.get("phu_kien", ""), r.get("light", ""))] += 1

    for pid, splits in sorted(tap_cua_nguoi.items()):
        if "train" in splits and "test" in splits:
            flag("hoso", pid, "split", "ro_ri_nguoi", "cao", "Ô 3",
                 f"{pid} có clip ở cả train và test")

    muc_tieu = L["muc_tieu"]["muc_tieu_moi_o"]
    for pk in L["muc_tieu"]["hang"]:
        for lt in L["muc_tieu"]["cot"]:
            n = dem_o[(pk, lt)]
            if n < muc_tieu:
                flag("hoso", "ma_tran", f"{pk}|{lt}", "o_thieu", "tb", "Ô 1",
                     f"ô {pk}|{lt}: {n} clip thật < mục tiêu {muc_tieu}")

def todo3_dms_su_kien_vs_frame(L):
    """TODO-3 (DMS). Đối chiếu hai chiều giữa events.csv và nhãn từng frame:
    a) trong một sự kiện eyes_closed không được có frame eye=open; sự kiện yawn/phone phải có
       ít nhất một nửa số frame mouth=yawn / gaze=phone;
    b) đoạn eye=closed liên tục >= 16 frame, mouth=yawn >= 30, gaze=phone >= 30 mà không có
       sự kiện cùng loại phủ ít nhất một nửa -> thiếu sự kiện.
    Hàm runs() trong cabin_chuan trả về các đoạn liên tiếp.
    Sau giờ thực hành, bổ sung nhãn frame ngoài GIA_TRI và hai sự kiện cùng loại chồng nhau.
    Dùng các mã quy tắc trong bảng mã QC để report được chấm đúng loại lỗi.
    """
    anh_xa_sk = {
        "eyes_closed": ("eye", "closed"),
        "yawn": ("mouth", "yawn"),
        "phone": ("gaze", "phone"),
    }
    for clip, frs in L["frames"].items():
        frame_map = {int(r["frame"]): r for r in frs}

        # 1. Nhãn frame ngoài GIA_TRI
        for cot, hop_le in GIA_TRI.items():
            sai = [int(r["frame"]) for r in frs if r.get(cot, "") not in hop_le]
            for s, t in gop_frame(sai):
                flag("dms", clip, f"{s}-{t}", "gia_tri_khong_hop_le", "cao", "DMS",
                     f"cột {cot} có giá trị ngoài GIA_TRI")

        # 2. Sự kiện cùng loại chồng lấn
        evs = L["events"].get(clip, [])
        theo_loai = defaultdict(list)
        theo_loai_phu = defaultdict(list)
        for e in evs:
            s, t = int(e["start"]), int(e["end"])
            theo_loai_phu[e["event"]].append((min(s, t), max(s, t)))
            if t >= s:
                theo_loai[e["event"]].append((s, t, e["row"]))
        for ten, ds in theo_loai.items():
            ds.sort()
            for i in range(len(ds) - 1):
                s1, t1, r1 = ds[i]
                s2, t2, r2 = ds[i + 1]
                if s2 <= t1:
                    flag("dms", clip, f"{s2}-{min(t1, t2)}", "chong_lan", "cao", "DMS",
                         f"{ten} dòng {r1} ({s1}-{t1}) chồng dòng {r2} ({s2}-{t2})")

        # 3. Chiều sự kiện -> frame (bỏ qua sự kiện đã lỗi end < start hoặc quá ngắn)
        for e in evs:
            s, t, ten = int(e["start"]), int(e["end"]), e["event"]
            if ten not in anh_xa_sk or t < s or t - s + 1 < SO_FRAME_TOI_THIEU[ten]:
                continue
            seg = [(f, frame_map[f]) for f in range(s, t + 1) if f in frame_map]
            if not seg:
                continue
            if ten == "eyes_closed":
                mo = [f for f, r in seg if r.get("eye") == "open"]
                for a, b in gop_frame(mo):
                    flag("dms", clip, f"{a}-{b}", "su_kien_vs_frame", "cao", "DMS",
                         f"sự kiện eyes_closed (dòng {e['row']}) có frame eye=open")
            else:
                cot, gt = anh_xa_sk[ten]
                khop = sum(1 for _, r in seg if r.get(cot) == gt)
                if khop * 2 < len(seg):
                    flag("dms", clip, f"{s}-{t}", "su_kien_vs_frame", "cao", "DMS",
                         f"sự kiện {ten} (dòng {e['row']}) chỉ có {khop}/{len(seg)} frame {cot}={gt}")

        # 4. Chiều frame -> sự kiện
        for ten, (cot, gt) in anh_xa_sk.items():
            nguong = SO_FRAME_TOI_THIEU[ten]
            for i0, i1 in runs([r.get(cot) == gt for r in frs]):
                dai = i1 - i0 + 1
                if dai < nguong:
                    continue
                fs, ft = int(frs[i0]["frame"]), int(frs[i1]["frame"])
                phu = any(max(0, min(ft, t) - max(fs, s) + 1) * 2 >= dai
                          for s, t in theo_loai_phu.get(ten, ()))
                if not phu:
                    flag("dms", clip, f"{fs}-{ft}", "frame_thieu_su_kien", "cao", "DMS",
                         f"đoạn {cot}={gt} ({dai} frame) thiếu sự kiện {ten}")

def todo4_dms_ear(L):
    """TODO-4 (DMS × Bài 3). EAR đối chiếu nhãn eye — NGƯỠNG THEO TỪNG CLIP.
    - EAR mỗi mắt: ear_mat(diem, "mattrai") / ear_mat(diem, "matphai") (6 trên 8 điểm, xem cabin_chuan).
    - Mức "mắt mở" của clip = trung vị EAR ở các frame eye=open của chính clip đó.
    - Cờ đoạn >= 5 frame: eye=open mà EAR < 45% mức mở (mỗi mắt xét riêng).
    Đừng dùng một ngưỡng chung 0,2 cho mọi người: thử rồi xem clip đeo kính trong lô luyện.
    Mỗi cờ là câu hỏi: nhãn sai (mắt nhắm thật) hay điểm Bài 3 sai (lóa kính)? -> mở video.
    """
    for clip, frs in L["frames"].items():
        ear_by_eye = {"mattrai": [], "matphai": []}
        open_vals = {"mattrai": [], "matphai": []}
        for r in frs:
            f = int(r["frame"])
            d = diem_dung_duoc(L, clip, f)
            is_open = r.get("eye") == "open"
            for mat in ("mattrai", "matphai"):
                v = ear_mat(d, mat)
                ear_by_eye[mat].append((f, is_open, v))
                if is_open and v is not None:
                    open_vals[mat].append(v)

        bad_frames = defaultdict(set)
        meds = {}
        for mat in ("mattrai", "matphai"):
            if not open_vals[mat]:
                continue
            med = statistics.median(open_vals[mat])
            meds[mat] = med
            nguong = 0.45 * med
            cond = [is_open and v is not None and v < nguong for _, is_open, v in ear_by_eye[mat]]
            for i0, i1 in runs(cond):
                if i1 - i0 + 1 >= 5:
                    for i in range(i0, i1 + 1):
                        bad_frames[ear_by_eye[mat][i][0]].add(mat)

        for s, t in gop_frame(bad_frames.keys()):
            mats = sorted({m for f in range(s, t + 1) for m in bad_frames.get(f, ())})
            mo_ta = ", ".join(f"{m} (med={meds[m]:.3f})" for m in mats)
            flag("dms", clip, f"{s}-{t}", "ear_vs_nhan", "cao", "DMS × Bài 3",
                 f"eye=open nhưng EAR < 45% mức mở: {mo_ta}")

def todo5_bai3_cau_truc(L):
    """TODO-5 (Bài 3, Facial Landmark 50). Với mỗi (clip, frame):
    - Point ID lặp trong group; skeleton thiếu hẳn (mọi điểm của skeleton không có dòng nào);
    - điểm vừa occluded=1 vừa outside=1;
    - trái/phải THEO ẢNH: trung bình x của mattrai (14–21) phải nhỏ hơn matphai (22–29);
      longmaytrai (0–4) nhỏ hơn longmayphai (5–9).
    Gộp các frame liền nhau bằng gop_frame() để báo theo đoạn.
    """
    tat_ca_skel = set(SKELETON)
    for clip, frs in L["frames"].items():
        trung_f, thieu_f, occ_out_f, dao_f = [], [], [], []
        for r in frs:
            f = int(r["frame"])
            rows = L["diem"].get((clip, f), [])

            # 1. Trùng point_id trong cùng group
            seen = set()
            if any((p["group"], p["point_id"]) in seen or seen.add((p["group"], p["point_id"])) for p in rows):
                trung_f.append(f)

            # 2. Thiếu hẳn skeleton
            co_skel = {p["skeleton"] for p in rows}
            if tat_ca_skel - co_skel:
                thieu_f.append(f)

            # 3. Điểm vừa occluded=1 vừa outside=1
            if any(p["occluded"] == "1" and p["outside"] == "1" for p in rows):
                occ_out_f.append(f)

            # 4. Đảo trái/phải theo ảnh
            d = diem_dung_duoc(L, clip, f)
            for trai, phai in (("mattrai", "matphai"), ("longmaytrai", "longmayphai")):
                xl = [d[p][0] for p in SKELETON[trai] if p in d]
                xr = [d[p][0] for p in SKELETON[phai] if p in d]
                if xl and xr and statistics.fmean(xl) >= statistics.fmean(xr):
                    dao_f.append(f)
                    break

        for ds, ma, ct in (
            (trung_f, "trung_point_id", "lặp point_id trong group"),
            (thieu_f, "thieu_skeleton", "thiếu hẳn skeleton"),
            (occ_out_f, "occ_va_out", "điểm vừa occluded=1 vừa outside=1"),
            (dao_f, "dao_trai_phai", "trung bình x bên trái ảnh >= bên phải ảnh"),
        ):
            for s, t in gop_frame(ds):
                flag("dms", clip, f"{s}-{t}", ma, "cao", "Bài 3", ct)

def todo6_bai2_mat_na(L):
    """TODO-6 (Bài 2, mặt nạ dây an toàn; category 'seatbelt', attributes part/seat).
    - person belt=fastened mà ghế đó không có mặt nạ part=diagonal;
    - cổ tay (pose 10, 11) Visible nằm trong mặt nạ dây chéo -> mặt nạ phủ tay (chỉ tô pixel nhìn thấy);
    - hai mặt nạ trùng nhau > 30% diện tích mặt nạ nhỏ hơn.
    Gợi ý: vẽ polygon ra ảnh nhị phân bằng PIL.ImageDraw.polygon rồi so pixel (numpy).
    """
    pass

def todo7_bai4_pose(L):
    """TODO-7 (Bài 4, pose 17 điểm, L = trái ảnh = số lẻ).
    - person không có skeleton nào;
    - điểm vừa occluded=1 vừa outside=1;
    - dưới 6 điểm Visible mà scope khác UNCERTAIN_SCOPE (khi còn mốc đầu 1–5);
    - L/R theo ảnh: x(7) < x(6) và x(13) < x(12). KHÔNG kiểm cổ tay: khoanh tay là hợp lệ.
    """
    pass

# =====================================================================
# TUỲ CHỌN (+)
# =====================================================================
def tuychon_danh_tinh_nang_cao(L):
    """(+) Bắt cả 'tran.thi.binh_...' (họ phổ biến, chữ thường), toạ độ không có chữ GPS,
    biển số kiểu 30A-512.34. Và đừng cờ 'GPS tắt' — không có toạ độ thì không lộ vị trí."""
    ho_vn = (r"(?:nguyen|tran|le|pham|hoang|huynh|phan|vu|vo|dang|bui|do|ho|ngo|duong|ly|"
             r"dinh|truong|cao|trinh|luong|mai|doan|dao|ta|chu|tang|quach|thai|ha|to|la)")
    bt_ten_thuong = re.compile(rf"(?:^|[^a-zA-Z]){ho_vn}[._][a-z]{{2,}}(?:[._][a-z]{{2,}})+")
    bt_ten_co_ban = re.compile(r"[A-Z][a-z]+_[A-Z][a-z]+")
    bt_gps_co_ban = re.compile(r"(?i)gps[^\d-]{0,10}-?\d{1,2}\.\d{3,}")
    bt_toa_do = re.compile(r"(?<!\d)-?\d{1,2}\.\d{3,}\s*[,;/ ]\s*-?\d{1,3}\.\d{3,}(?!\d)")
    bt_bien_so = re.compile(r"\b\d{2}[A-Z]{1,2}\d?-\d{3}(?:\.\d{2}|\d{1,2})\b")
    for r in L["manifest"]:
        for cot in ("file", "ghi_chu"):
            val = r.get(cot, "")
            if bt_ten_thuong.search(val) and not bt_ten_co_ban.search(val):
                flag("hoso", r["file"], cot, "danh_tinh_ten_nang_cao", "cao", "Ô 2",
                     f"tên chữ thường trong {cot}: {val}")
            if bt_toa_do.search(val) and not bt_gps_co_ban.search(val):
                flag("hoso", r["file"], cot, "danh_tinh_gps_nang_cao", "cao", "Ô 2",
                     f"toạ độ không có chữ GPS trong {cot}: {val}")
            if bt_bien_so.search(val):
                flag("hoso", r["file"], cot, "danh_tinh_bien_so", "cao", "Ô 2",
                     f"biển số trong {cot}: {val}")

def tuychon_dms_mar_kich_ban(L):
    """(+) MAR (môi trong 42/46, 44/48) cao >= 10 frame mà mouth không phải yawn; số sự kiện
    theo kich_ban.csv (cột su_kien_ky_vong) khác số sự kiện đã gán -> cờ cấp clip (vi_tri trống)."""
    mar_nguong = 0.55  # talk thông thường <= 0.30, yawn thực tế >= 0.58
    for clip, frs in L["frames"].items():
        mar_cao = []
        for r in frs:
            f = int(r["frame"])
            m = mar(diem_dung_duoc(L, clip, f))
            mar_cao.append(r.get("mouth") != "yawn" and m is not None and m >= mar_nguong)
        for i0, i1 in runs(mar_cao):
            if i1 - i0 + 1 >= 10:
                fs, ft = int(frs[i0]["frame"]), int(frs[i1]["frame"])
                flag("dms", clip, f"{fs}-{ft}", "mar_vs_nhan", "tb", "DMS × Bài 3",
                     f"MAR >= {mar_nguong} liên tục {i1 - i0 + 1} frame nhưng mouth != yawn")

    kb_theo_clip = {}
    for r in L["manifest"]:
        clip = os.path.splitext(r["file"])[0]
        if clip in L["frames"]:
            kb_theo_clip[clip] = r.get("scenario", "")

    for clip in sorted(L["frames"]):
        sc = kb_theo_clip.get(clip, "")
        kb = L["kich_ban"].get(sc)
        if not kb:
            continue
        raw = (kb.get("su_kien_ky_vong") or "").strip()
        ky_vong = {}
        if raw and raw != "-":
            for muc in raw.split(";"):
                if "=" in muc:
                    k, v = muc.split("=", 1)
                    ky_vong[k.strip()] = int(v.strip())
        thuc_te = dict(Counter(e["event"] for e in L["events"].get(clip, [])))
        if thuc_te != ky_vong:
            flag("dms", clip, "", "lech_kich_ban", "tb", "DMS × Ô 1",
                 f"kịch bản {sc} kỳ vọng {ky_vong or 'không có'}, thực tế {thuc_te or 'không có'}")

def tuychon_oms_nang_cao(L):
    """(+) seat theo hông (trung điểm pose 12–13 nằm trong vùng ghế nào, so_do_ghe.json);
    belt=fastened mà hai vai không Visible; person nằm trong box child_seat nhưng khác seat;
    child_seat không có trẻ -> ứng viên 'ghế trống hay thiếu nhãn trẻ' (mức thấp, phải mở ảnh)."""
    pass

def tuychon_bai3_vi_tri(L):
    """(+) điểm ngoài hộp mặt; skeleton nhảy > 10% bề rộng mặt giữa hai frame;
    thứ tự dọc mắt < mũi < miệng (mức thấp: mặt ngửa với camera táp-lô là hợp lệ)."""
    mat_ids = SKELETON["mattrai"] + SKELETON["matphai"]
    mui_ids = SKELETON["songmui"]
    mieng_ids = SKELETON["moingoai"] + SKELETON["moitrong"]
    cap_lr = (("mattrai", "matphai"), ("longmaytrai", "longmayphai"))
    for clip, frs in L["frames"].items():
        ngoai_f, nhay_f, doc_f = [], [], []
        prev_f = None
        prev_tam = {}
        prev_dao = False
        for r in frs:
            f = int(r["frame"])
            x1, y1 = float(r["face_x1"]), float(r["face_y1"])
            x2, y2 = float(r["face_x2"]), float(r["face_y2"])
            rong = x2 - x1
            d = diem_dung_duoc(L, clip, f)

            # 1. Điểm ngoài hộp mặt
            ngoai_pids = {pid for pid, (x, y) in d.items() if x < x1 or x > x2 or y < y1 or y > y2}
            if ngoai_pids:
                ngoai_f.append(f)

            # Kiểm xem frame có đang bị đảo trái/phải không (đã do todo5 bắt)
            dang_dao = any(
                (xl := [d[p][0] for p in SKELETON[tr] if p in d])
                and (xr := [d[p][0] for p in SKELETON[ph] if p in d])
                and statistics.fmean(xl) >= statistics.fmean(xr)
                for tr, ph in cap_lr
            )

            # 2. Skeleton nhảy > 10% bề rộng mặt giữa hai frame liên tiếp
            # Bỏ qua skeleton có điểm ngoài hộp (đã báo diem_ngoai_hop) hoặc khi đảo L/R (dao_trai_phai)
            cur_tam = {}
            for skel, pids in SKELETON.items():
                if any(p in ngoai_pids for p in pids):
                    continue
                pts = [d[p] for p in pids if p in d]
                if pts:
                    cur_tam[skel] = (statistics.fmean(p[0] for p in pts),
                                     statistics.fmean(p[1] for p in pts))
            jumped = False
            if prev_f is not None and f == prev_f + 1 and rong > 0 and not dang_dao and not prev_dao:
                nguong = 0.10 * rong
                for skel, (cx, cy) in cur_tam.items():
                    if skel in prev_tam:
                        px, py = prev_tam[skel]
                        if math.hypot(cx - px, cy - py) > nguong:
                            jumped = True
                            break
                if jumped:
                    nhay_f.append(f)

            # 3. Thứ tự dọc mắt < mũi < miệng
            ymat = [d[p][1] for p in mat_ids if p in d]
            ymui = [d[p][1] for p in mui_ids if p in d]
            ymieng = [d[p][1] for p in mieng_ids if p in d]
            if ((ymat and ymui and statistics.fmean(ymat) >= statistics.fmean(ymui))
                    or (ymui and ymieng and statistics.fmean(ymui) >= statistics.fmean(ymieng))
                    or (ymat and ymieng and statistics.fmean(ymat) >= statistics.fmean(ymieng))):
                doc_f.append(f)

            prev_f = f
            prev_dao = dang_dao
            if not jumped:
                prev_tam = cur_tam

        for ds, ma, muc, ct in (
            (ngoai_f, "diem_ngoai_hop", "tb", "có điểm Bài 3 nằm ngoài hộp mặt"),
            (nhay_f, "nhay_diem", "tb", "skeleton nhảy > 10% bề rộng mặt giữa hai frame"),
            (doc_f, "thu_tu_doc", "thap", "thứ tự dọc mắt < mũi < miệng không thoả (cần mở ảnh kiểm mặt ngửa)"),
        ):
            for s, t in gop_frame(ds):
                flag("dms", clip, f"{s}-{t}", ma, muc, "Bài 3", ct)

# =====================================================================
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("lo"); ap.add_argument("--out", default="report.csv")
    a = ap.parse_args()
    L = nap_lo(a.lo)
    for fn in (hoso_danh_tinh_co_ban, dms_bang_su_kien, oms_bai1_co_ban,
               todo1_hoso_phieu, todo2_hoso_chia_tap_ma_tran, todo3_dms_su_kien_vs_frame, todo4_dms_ear,
               todo5_bai3_cau_truc, todo6_bai2_mat_na, todo7_bai4_pose,
               tuychon_danh_tinh_nang_cao, tuychon_dms_mar_kich_ban, tuychon_oms_nang_cao, tuychon_bai3_vi_tri):
        fn(L)
    with open(a.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["phan", "doi_tuong", "vi_tri", "quy_tac", "muc", "bai", "chi_tiet"])
        w.writeheader(); w.writerows(FLAGS)
    c = Counter((x["phan"], x["quy_tac"]) for x in FLAGS)
    print(f"{len(FLAGS)} cờ -> {a.out}")
    for (p, q), n in sorted(c.items()):
        print(f"  {p:5s} {q:22s} {n}")

if __name__ == "__main__":
    main()
