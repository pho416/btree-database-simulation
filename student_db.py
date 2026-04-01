"""
Cơ sở dữ liệu sinh viên với chỉ mục B-Tree bậc 3
Hỗ trợ: thêm, xóa, tìm theo mã SV, tìm theo họ tên
"""

from btree import BTree


class Student:
    def __init__(self, ma_sv, ho_ten, gioi_tinh):
        self.ma_sv = ma_sv.upper().strip()
        self.ho_ten = ho_ten.strip()
        self.gioi_tinh = gioi_tinh.strip()

    def to_dict(self):
        return {
            "ma_sv": self.ma_sv,
            "ho_ten": self.ho_ten,
            "gioi_tinh": self.gioi_tinh
        }

    def __repr__(self):
        return f"Student({self.ma_sv}, {self.ho_ten}, {self.gioi_tinh})"


class StudentDB:
    def __init__(self):
        # Bảng gốc: dict {ma_sv -> Student}
        self.table: dict[str, Student] = {}
        
        # Chỉ mục B-Tree theo mã SV
        self.index_by_id = BTree()
        
        # Chỉ mục B-Tree theo họ tên (key = ho_ten, value = ma_sv)
        self.index_by_name = BTree()
        
        # Log lịch sử thao tác
        self.operation_log = []

    # ─────────────────────────────────────────────
    #  THÊM SINH VIÊN
    # ─────────────────────────────────────────────
    def add_student(self, ma_sv, ho_ten, gioi_tinh):
        ma_sv = ma_sv.upper().strip()
        
        if ma_sv in self.table:
            return {
                "success": False,
                "message": f"Mã SV '{ma_sv}' đã tồn tại trong hệ thống.",
                "operation": "add"
            }
        
        sv = Student(ma_sv, ho_ten, gioi_tinh)
        
        # Cập nhật bảng gốc
        self.table[ma_sv] = sv
        
        # Cập nhật chỉ mục
        self.index_by_id.insert(ma_sv, ma_sv)
        self.index_by_name.insert(ho_ten.lower(), ma_sv)
        
        log = {
            "success": True,
            "operation": "add",
            "message": f"Đã thêm sinh viên '{ho_ten}' (Mã: {ma_sv})",
            "student": sv.to_dict(),
            "table_snapshot": self._get_table_snapshot(),
            "index_id_snapshot": self.index_by_id.to_dict(),
            "index_name_snapshot": self.index_by_name.to_dict(),
        }
        self.operation_log.append(log)
        return log

    # ─────────────────────────────────────────────
    #  XÓA SINH VIÊN
    # ─────────────────────────────────────────────
    def delete_student(self, ma_sv):
        ma_sv = ma_sv.upper().strip()
        
        if ma_sv not in self.table:
            return {
                "success": False,
                "message": f"Không tìm thấy mã SV '{ma_sv}' trong hệ thống.",
                "operation": "delete"
            }
        
        sv = self.table[ma_sv]
        
        # Xóa khỏi bảng gốc
        del self.table[ma_sv]
        
        # Xóa khỏi chỉ mục
        self.index_by_id.delete(ma_sv)
        self.index_by_name.delete(sv.ho_ten.lower())
        
        log = {
            "success": True,
            "operation": "delete",
            "message": f"Đã xóa sinh viên '{sv.ho_ten}' (Mã: {ma_sv})",
            "student": sv.to_dict(),
            "table_snapshot": self._get_table_snapshot(),
            "index_id_snapshot": self.index_by_id.to_dict(),
            "index_name_snapshot": self.index_by_name.to_dict(),
        }
        self.operation_log.append(log)
        return log

    # ─────────────────────────────────────────────
    #  TÌM THEO MÃ SV
    # ─────────────────────────────────────────────
    def search_by_id(self, ma_sv):
        ma_sv = ma_sv.upper().strip()
        
        # Tìm trong B-Tree index
        result = self.index_by_id.search(ma_sv)
        
        if result is None:
            return {
                "success": False,
                "message": f"Không tìm thấy sinh viên với mã '{ma_sv}'",
                "operation": "search_id",
                "query": ma_sv,
                "found": [],
                "index_id_snapshot": self.index_by_id.to_dict(),
            }
        
        sv = self.table.get(ma_sv)
        log = {
            "success": True,
            "operation": "search_id",
            "message": f"Tìm thấy sinh viên với mã '{ma_sv}'",
            "query": ma_sv,
            "found": [sv.to_dict()] if sv else [],
            "index_id_snapshot": self.index_by_id.to_dict(),
            "table_snapshot": self._get_table_snapshot(),
            "highlight_key": ma_sv,
        }
        return log

    # ─────────────────────────────────────────────
    #  TÌM THEO HỌ TÊN
    # ─────────────────────────────────────────────
    def search_by_name(self, ho_ten):
        query_lower = ho_ten.strip().lower()
        
        # Tìm trong B-Tree index (tìm chính xác)
        result = self.index_by_name.search(query_lower)
        
        found_students = []
        highlight_key = None
        
        if result:
            node, idx = result
            ma_sv = node.values[idx]
            sv = self.table.get(ma_sv)
            if sv:
                found_students.append(sv.to_dict())
            highlight_key = query_lower
        else:
            # Tìm gần đúng (contains) trong bảng gốc
            for sv in self.table.values():
                if query_lower in sv.ho_ten.lower():
                    found_students.append(sv.to_dict())
        
        log = {
            "success": len(found_students) > 0,
            "operation": "search_name",
            "message": f"Tìm thấy {len(found_students)} sinh viên với tên '{ho_ten}'" if found_students
                       else f"Không tìm thấy sinh viên với tên '{ho_ten}'",
            "query": ho_ten,
            "found": found_students,
            "index_name_snapshot": self.index_by_name.to_dict(),
            "table_snapshot": self._get_table_snapshot(),
            "highlight_key": highlight_key,
        }
        return log

    # ─────────────────────────────────────────────
    #  TIỆN ÍCH
    # ─────────────────────────────────────────────
    def _get_table_snapshot(self):
        return [sv.to_dict() for sv in self.table.values()]

    def get_all_students(self):
        return self._get_table_snapshot()

    def get_state(self):
        return {
            "table": self._get_table_snapshot(),
            "index_id": self.index_by_id.to_dict(),
            "index_name": self.index_by_name.to_dict(),
            "count": len(self.table)
        }

    def seed_sample_data(self):
        """Thêm dữ liệu mẫu để demo"""
        samples = [
            ("SV001", "Nguyễn Văn An", "Nam"),
            ("SV002", "Trần Thị Bình", "Nữ"),
            ("SV003", "Lê Minh Cường", "Nam"),
            ("SV004", "Phạm Thu Hà", "Nữ"),
            ("SV005", "Hoàng Đức Thành", "Nam"),
        ]
        results = []
        for ma, ten, gt in samples:
            r = self.add_student(ma, ten, gt)
            results.append(r)
        return results
