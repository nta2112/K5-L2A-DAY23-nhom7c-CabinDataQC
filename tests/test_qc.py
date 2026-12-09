"""Tests for the Day 23 grading and viewer regressions."""

import csv
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import cham_report as grade
import kiem_cabin as qc
import xem


class GradingTest(unittest.TestCase):
    def setUp(self):
        self.truth = [
            {"ma": "a", "phan": "dms", "doi_tuong": "test", "vi_tri": "12-16",
             "loai": "nhan_mat_sai", "la_loi": "1", "mo_ta": "test"},
            {"ma": "b", "phan": "dms", "doi_tuong": "test", "vi_tri": "13-18",
             "loai": "trung_point_id", "la_loi": "1", "mo_ta": "test"},
        ]

    def flag(self, rule, position="14"):
        return {"phan": "dms", "doi_tuong": "test", "vi_tri": position, "quy_tac": rule}

    def test_overlapping_location_does_not_match_other_type(self):
        result = grade.cham([self.flag("unknown")], self.truth)
        self.assertFalse(result[2])
        self.assertEqual(result[5][grade.BAT_BUOC], 1)
        result = grade.cham([self.flag("ear_vs_nhan")], self.truth)
        self.assertEqual(result[4][grade.BAT_BUOC], 1)

    def test_duplicate_and_clip_warning_do_not_increase_recall(self):
        result = grade.cham([self.flag("ear_vs_nhan"), self.flag("ear_vs_nhan"), self.flag("ear_vs_nhan", "")],
                            self.truth)
        self.assertEqual(result[4][grade.BAT_BUOC], 1)
        self.assertEqual(result[5][grade.BAT_BUOC], 1)
        self.assertEqual(result[-1], 1)

    def test_optional_false_positive_does_not_lower_required_precision(self):
        result = grade.cham([self.flag("ear_vs_nhan"), {"phan": "oms", "doi_tuong": "99", "vi_tri": "ann=99", "quy_tac": "ghe_tre_khong_tre"},
                             self.flag("mar_vs_nhan", "99")], self.truth)
        self.assertEqual(result[5][grade.BAT_BUOC], 0)
        self.assertEqual(result[5][grade.DIEM_CONG], 2)

    def test_csv_bom_and_invalid_position(self):
        with tempfile.TemporaryDirectory() as directory:
            file = Path(directory) / "report.csv"
            with file.open("w", encoding="utf-8-sig", newline="") as stream:
                writer = csv.DictWriter(stream, fieldnames=sorted(grade.COT_REPORT))
                writer.writeheader()
                writer.writerow(self.flag("ear_vs_nhan"))
            self.assertEqual(grade.doc_bang(file, grade.COT_REPORT), [self.flag("ear_vs_nhan")])
            file.write_text("phan,doi_tuong,vi_tri,quy_tac\ndms,test,bad,ear_vs_nhan\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "khoảng a-b"):
                grade.doc_bang(file, grade.COT_REPORT)

    def test_report_comparison_ignores_order_and_preserves_counts_and_evidence(self):
        a = {**self.flag("ear_vs_nhan"), "muc": "cao", "bai": "Day 23", "chi_tiet": "a"}
        b = {**a, "vi_tri": "16"}
        self.assertEqual(grade.doi_chieu_report([a, b], [b, a]), (0, 0))
        self.assertEqual(grade.doi_chieu_report([a, b], [a, a]), (1, 1))
        self.assertEqual(grade.doi_chieu_report([a], [{**a, "muc": "tb"}]), (1, 1))

    def test_thresholds_are_closed_at_lower_bound(self):
        for recall, precision, points in ((.85, .75, 40), (.7, .6, 28), (.5, .4, 15), (.499, .399, 0)):
            self.assertEqual(grade.diem_script(recall, precision), points)


class StudentToolsTest(unittest.TestCase):
    def test_missing_age_can_be_reported_alongside_duplicate_seat(self):
        with patch.object(qc, "FLAGS", []):
            qc.oms_bai1_co_ban({"ten_lop": {1: "person"}, "anh": {1: [
                {"id": 1, "category_id": 1, "attributes": {"seat": "S1", "belt": "fastened"}},
                {"id": 2, "category_id": 1, "attributes": {"seat": "S1", "age": "adult", "belt": "fastened"}},
            ]}})
            self.assertEqual({flag["quy_tac"] for flag in qc.FLAGS}, {"thieu_thuoc_tinh", "trung_ghe"})

    def test_ffmpeg_no_output_is_an_error(self):
        with patch.dict(sys.modules, {"cv2": None}), patch.object(
            xem.subprocess, "run", return_value=SimpleNamespace(returncode=0, stdout=b"", stderr=b"")
        ):
            with self.assertRaisesRegex(ValueError, "Không đọc được frame 9999"):
                xem.doc_frame("test.mp4", 9999)


class DmsChecksTest(unittest.TestCase):
    def _make_frames(self, n, **overrides):
        rows = []
        for f in range(n):
            r = {"clip": "c1", "frame": str(f), "eye": "open", "mouth": "closed",
                 "head": "front", "gaze": "road", "can_review": "0"}
            for col, fn in overrides.items():
                r[col] = fn(f)
            rows.append(r)
        return {"c1": rows}

    def test_todo3_flags_invalid_overlap_and_two_way_mismatch(self):
        frames = self._make_frames(
            70,
            eye=lambda f: "closed" if 0 <= f <= 19 else ("bad" if f == 65 else "open"),
            mouth=lambda f: "yawn" if 25 <= f <= 59 else "closed",
        )
        events = {"c1": [
            {"row": "2", "clip": "c1", "event": "yawn", "start": "25", "end": "55"},
            {"row": "3", "clip": "c1", "event": "yawn", "start": "50", "end": "69"},
        ]}
        with patch.object(qc, "FLAGS", []):
            qc.todo3_dms_su_kien_vs_frame({"frames": frames, "events": events})
            got = {(f["quy_tac"], f["vi_tri"]) for f in qc.FLAGS}
            self.assertIn(("gia_tri_khong_hop_le", "65-65"), got)
            self.assertIn(("chong_lan", "50-55"), got)
            self.assertIn(("frame_thieu_su_kien", "0-19"), got)

    def test_todo4_ear_per_clip_ignores_glasses_and_catches_drop(self):
        def eye_pts(y_gap):
            pts = []
            # mattrai 14..21 (width 20), matphai 22..29 (width 20)
            for base, x0 in ((14, 100), (22, 200)):
                coords = {
                    base: (x0, 50), base + 1: (x0 + 5, 50 - y_gap), base + 2: (x0 + 10, 50 - y_gap),
                    base + 3: (x0 + 15, 50 - y_gap), base + 4: (x0 + 20, 50),
                    base + 5: (x0 + 15, 50 + y_gap), base + 6: (x0 + 10, 50 + y_gap),
                    base + 7: (x0 + 5, 50 + y_gap),
                }
                for pid, (x, y) in coords.items():
                    pts.append({"point_id": str(pid), "x": str(x), "y": str(y), "outside": "0"})
            return pts

        frames = self._make_frames(20)
        # Glasses clip: open EAR = 0.20 (y_gap=2), drops to 0.04 (y_gap=0.4) on frames 10..15
        diem = {("c1", f): eye_pts(0.4 if 10 <= f <= 15 else 2.0) for f in range(20)}
        with patch.object(qc, "FLAGS", []):
            qc.todo4_dms_ear({"frames": frames, "diem": diem})
            self.assertEqual([(f["quy_tac"], f["vi_tri"]) for f in qc.FLAGS], [("ear_vs_nhan", "10-15")])

    def test_todo5_structure_checks(self):
        frames = self._make_frames(2)
        base_rows = []
        for skel, pids in qc.SKELETON.items():
            for pid in pids:
                x = 200 if skel.endswith("trai") else 100  # swapped L/R on frame 0
                base_rows.append({"group": "F1", "skeleton": skel, "point_id": str(pid),
                                  "x": str(x), "y": "50", "occluded": "0", "outside": "0"})
        f1_rows = [dict(r, x="100" if r["skeleton"].endswith("trai") else "200")
                   for r in base_rows if r["skeleton"] != "songmui"]
        f1_rows.append(dict(f1_rows[0]))  # duplicate point_id
        f1_rows[1] = dict(f1_rows[1], occluded="1", outside="1")
        with patch.object(qc, "FLAGS", []):
            qc.todo5_bai3_cau_truc({"frames": frames, "diem": {("c1", 0): base_rows, ("c1", 1): f1_rows}})
            got = {(f["quy_tac"], f["vi_tri"]) for f in qc.FLAGS}
            self.assertEqual(got, {
                ("dao_trai_phai", "0-0"),
                ("thieu_skeleton", "1-1"),
                ("trung_point_id", "1-1"),
                ("occ_va_out", "1-1"),
            })

    def test_mar_and_scenario_checks(self):
        def mouth_pts(gap):
            return [
                {"point_id": "42", "x": "100", "y": "50", "outside": "0"},
                {"point_id": "46", "x": "120", "y": "50", "outside": "0"},
                {"point_id": "44", "x": "110", "y": str(50 - gap / 2), "outside": "0"},
                {"point_id": "48", "x": "110", "y": str(50 + gap / 2), "outside": "0"},
            ]

        frames = self._make_frames(25, mouth=lambda f: "talk" if f < 12 else "closed")
        # frames 0..11: talking MAR=0.25 (not flagged); frames 12..23: yawn MAR=0.80 (flagged)
        diem = {("c1", f): mouth_pts(5.0 if f < 12 else 16.0) for f in range(25)}
        L = {
            "frames": frames,
            "diem": diem,
            "manifest": [{"file": "c1.mp4", "scenario": "DMS-01"}],
            "kich_ban": {"DMS-01": {"su_kien_ky_vong": "yawn=1"}},
            "events": {"c1": []},
        }
        with patch.object(qc, "FLAGS", []):
            qc.tuychon_dms_mar_kich_ban(L)
            got = {(f["quy_tac"], f["vi_tri"]) for f in qc.FLAGS}
            self.assertEqual(got, {("mar_vs_nhan", "12-24"), ("lech_kich_ban", "")})

    def test_bai3_position_checks(self):
        def make_face(eye_y=120.0, nose_y=150.0, mouth_y=180.0, eye_shift_x=0.0, extra_pt=None):
            pts = []
            for pid in qc.SKELETON["mattrai"]:
                pts.append({"point_id": str(pid), "skeleton": "mattrai",
                            "x": str(130.0 + eye_shift_x), "y": str(eye_y), "outside": "0"})
            for pid in qc.SKELETON["matphai"]:
                pts.append({"point_id": str(pid), "skeleton": "matphai",
                            "x": "170.0", "y": str(eye_y), "outside": "0"})
            for pid in qc.SKELETON["songmui"]:
                x = extra_pt[0] if (extra_pt and pid == 12) else 150.0
                y = extra_pt[1] if (extra_pt and pid == 12) else nose_y
                pts.append({"point_id": str(pid), "skeleton": "songmui",
                            "x": str(x), "y": str(y), "outside": "0"})
            for pid in qc.SKELETON["moingoai"]:
                pts.append({"point_id": str(pid), "skeleton": "moingoai",
                            "x": "150.0", "y": str(mouth_y), "outside": "0"})
            return pts

        frames = self._make_frames(
            5,
            face_x1=lambda f: "100.0",
            face_y1=lambda f: "100.0",
            face_x2=lambda f: "200.0",  # width = 100 -> 10% = 10 px
            face_y2=lambda f: "200.0",
        )
        # f0: normal
        # f1: mattrai jumps +20 px (> 10% width) -> nhay_diem
        # f2: returns to normal (should NOT be flagged as nhay_diem)
        # f3: point 12 at (250, 150) outside face box [100, 200] -> diem_ngoai_hop (not nhay_diem)
        # f4 (clip c2): eye_y=160 >= nose_y=150 -> thu_tu_doc (muc="thap")
        frames_c2 = [{"clip": "c2", "frame": "0", "face_x1": "100.0", "face_y1": "100.0",
                      "face_x2": "200.0", "face_y2": "200.0", "eye": "open", "mouth": "closed",
                      "head": "up", "gaze": "road", "can_review": "0"}]
        frames["c2"] = frames_c2
        frames["c1"] = frames["c1"][:4]
        diem = {
            ("c1", 0): make_face(),
            ("c1", 1): make_face(eye_shift_x=20.0),
            ("c1", 2): make_face(),
            ("c1", 3): make_face(extra_pt=(250.0, 150.0)),
            ("c2", 0): make_face(eye_y=160.0, nose_y=150.0, mouth_y=180.0),
        }
        with patch.object(qc, "FLAGS", []):
            qc.tuychon_bai3_vi_tri({"frames": frames, "diem": diem})
            got = {(f["doi_tuong"], f["quy_tac"], f["vi_tri"], f["muc"]) for f in qc.FLAGS}
            self.assertEqual(got, {
                ("c1", "nhay_diem", "1-1", "tb"),
                ("c1", "diem_ngoai_hop", "3-3", "tb"),
                ("c2", "thu_tu_doc", "0-0", "thap"),
            })


if __name__ == "__main__":
    unittest.main()
