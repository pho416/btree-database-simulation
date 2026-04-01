"""
Web server Flask cho ứng dụng quản lý sinh viên với B-Tree index
Chạy: python app.py
Mở trình duyệt: http://localhost:5000
"""

from flask import Flask, request, jsonify, send_from_directory
import os
import json

from student_db import StudentDB

app = Flask(__name__, static_folder="static")
db = StudentDB()

# ──────────────────────────────────────────────────────
#  KHỞI TẠO DỮ LIỆU MẪU
# ──────────────────────────────────────────────────────
@app.route("/api/seed", methods=["POST"])
def seed():
    results = db.seed_sample_data()
    return jsonify({"results": results, "state": db.get_state()})

# ──────────────────────────────────────────────────────
#  LẤY TRẠNG THÁI HIỆN TẠI
# ──────────────────────────────────────────────────────
@app.route("/api/state", methods=["GET"])
def get_state():
    return jsonify(db.get_state())

# ──────────────────────────────────────────────────────
#  THÊM SINH VIÊN
# ──────────────────────────────────────────────────────
@app.route("/api/students", methods=["POST"])
def add_student():
    data = request.json
    ma_sv = data.get("ma_sv", "").strip()
    ho_ten = data.get("ho_ten", "").strip()
    gioi_tinh = data.get("gioi_tinh", "Nam").strip()
    
    if not ma_sv or not ho_ten:
        return jsonify({"success": False, "message": "Vui lòng nhập đầy đủ Mã SV và Họ Tên"}), 400
    
    result = db.add_student(ma_sv, ho_ten, gioi_tinh)
    return jsonify(result)

# ──────────────────────────────────────────────────────
#  XÓA SINH VIÊN
# ──────────────────────────────────────────────────────
@app.route("/api/students/<ma_sv>", methods=["DELETE"])
def delete_student(ma_sv):
    result = db.delete_student(ma_sv)
    return jsonify(result)

# ──────────────────────────────────────────────────────
#  TÌM THEO MÃ SV
# ──────────────────────────────────────────────────────
@app.route("/api/search/id/<ma_sv>", methods=["GET"])
def search_by_id(ma_sv):
    result = db.search_by_id(ma_sv)
    return jsonify(result)

# ──────────────────────────────────────────────────────
#  TÌM THEO HỌ TÊN
# ──────────────────────────────────────────────────────
@app.route("/api/search/name", methods=["GET"])
def search_by_name():
    ho_ten = request.args.get("q", "").strip()
    if not ho_ten:
        return jsonify({"success": False, "message": "Vui lòng nhập tên cần tìm"}), 400
    result = db.search_by_name(ho_ten)
    return jsonify(result)

# ──────────────────────────────────────────────────────
#  SERVE FRONTEND
# ──────────────────────────────────────────────────────
@app.route("/")
def index():
    return send_from_directory("static", "index.html")

if __name__ == "__main__":
    print("=" * 50)
    print("  Ứng dụng Quản lý Sinh viên với B-Tree Index")
    print("  Mở trình duyệt: http://localhost:5000")
    print("=" * 50)
    app.run(debug=True, port=5000)
