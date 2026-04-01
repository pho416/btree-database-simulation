from btree import BTree

class Student:
    def __init__(self, student_id, name, gender):
        self.student_id = student_id
        self.name = name
        self.gender = gender

    def __str__(self):
        return f"Mã SV: {self.student_id} | Tên: {self.name} | Giới tính: {self.gender}"

class StudentDB:
    def __init__(self):
        self.table = {} # Bảng dữ liệu gốc
        self.id_index = BTree(order=3)   # Index theo Mã SV
        self.name_index = BTree(order=3) # Index theo Tên SV

    def add_student(self, student_id, name, gender):
        if self.id_index.search(student_id) is not None:
            print(f"Lỗi: Sinh viên {student_id} đã tồn tại!")
            return

        # 1. Thêm vào bảng gốc
        student = Student(student_id, name, gender)
        self.table[student_id] = student
        
        # 2. Cập nhật Index Mã SV (Unique)
        self.id_index.insert(student_id, student_id)
        
        # 3. Cập nhật Index Tên SV (Xử lý trùng tên bằng cách lưu List các ID)
        existing_ids = self.name_index.search(name)
        if existing_ids is not None:
            existing_ids.append(student_id)
        else:
            self.name_index.insert(name, [student_id])

    def delete_student(self, student_id):
        if student_id not in self.table:
            print("Lỗi: Không tìm thấy sinh viên!")
            return

        student = self.table[student_id]
        
        # 1. Xóa khỏi Index Mã SV
        self.id_index.delete(student_id)
        
        # 2. Xóa khỏi Index Tên SV
        existing_ids = self.name_index.search(student.name)
        if existing_ids and student_id in existing_ids:
            existing_ids.remove(student_id)
            if len(existing_ids) == 0: # Nếu không còn ai tên này, xóa hẳn node
                self.name_index.delete(student.name)

        # 3. Xóa khỏi bảng gốc
        del self.table[student_id]

    def search_by_id(self, student_id):
        res = self.id_index.search(student_id)
        if res:
            return self.table[res]
        return None

    def search_by_name(self, name):
        res = self.name_index.search(name)
        if res:
            return [self.table[sid] for sid in res]
        return []