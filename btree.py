"""
B-Tree bậc 3 (order=3, tức là mỗi node có tối đa 2 keys và 3 children)
Dùng làm chỉ mục cho hệ thống quản lý sinh viên.
"""

class BTreeNode:
    def __init__(self, leaf=True):
        self.keys = []       # Danh sách các key (mã SV hoặc tên)
        self.values = []     # Danh sách các giá trị tương ứng (mã SV)
        self.children = []   # Danh sách các node con
        self.leaf = leaf     # True nếu là node lá

    def to_dict(self):
        return {
            "keys": self.keys[:],
            "values": self.values[:],
            "leaf": self.leaf,
            "children": [c.to_dict() for c in self.children]
        }


class BTree:
    """B-Tree bậc 3: mỗi node tối đa 2 keys, tối thiểu 1 key (trừ root)"""
    
    ORDER = 3  # Bậc của cây (t = 2, mỗi node có tối đa 2t-1 = 3... thực ra ORDER=3 => max 2 keys)
    
    def __init__(self):
        self.root = BTreeNode(leaf=True)
        self.t = 2  # minimum degree: mỗi node có [t-1, 2t-1] keys => [1, 3] keys
        # Với ORDER=3 (cây bậc 3): mỗi node tối đa 2 keys (= ORDER-1)
        self.max_keys = self.ORDER - 1  # = 2

    def search(self, key, node=None):
        """Tìm key trong cây, trả về (node, index) hoặc None"""
        if node is None:
            node = self.root
        
        i = 0
        while i < len(node.keys) and key > node.keys[i]:
            i += 1
        
        if i < len(node.keys) and key == node.keys[i]:
            return (node, i)
        
        if node.leaf:
            return None
        
        return self.search(key, node.children[i])

    def insert(self, key, value):
        """Chèn (key, value) vào B-Tree"""
        root = self.root
        
        if len(root.keys) == self.max_keys:
            # Root đầy, cần split
            new_root = BTreeNode(leaf=False)
            new_root.children.append(self.root)
            self._split_child(new_root, 0)
            self.root = new_root
        
        self._insert_non_full(self.root, key, value)

    def _insert_non_full(self, node, key, value):
        i = len(node.keys) - 1
        
        if node.leaf:
            # Chèn vào đúng vị trí để giữ thứ tự
            node.keys.append(None)
            node.values.append(None)
            while i >= 0 and key < node.keys[i]:
                node.keys[i + 1] = node.keys[i]
                node.values[i + 1] = node.values[i]
                i -= 1
            node.keys[i + 1] = key
            node.values[i + 1] = value
        else:
            while i >= 0 and key < node.keys[i]:
                i -= 1
            i += 1
            
            if len(node.children[i].keys) == self.max_keys:
                self._split_child(node, i)
                if key > node.keys[i]:
                    i += 1
            
            self._insert_non_full(node.children[i], key, value)

    def _split_child(self, parent, i):
        """Tách node con thứ i của parent"""
        t = self.t
        child = parent.children[i]
        new_node = BTreeNode(leaf=child.leaf)
        
        # Key giữa lên parent
        mid = len(child.keys) // 2
        mid_key = child.keys[mid]
        mid_val = child.values[mid]
        
        # Node mới nhận nửa sau
        new_node.keys = child.keys[mid + 1:]
        new_node.values = child.values[mid + 1:]
        
        if not child.leaf:
            new_node.children = child.children[mid + 1:]
            child.children = child.children[:mid + 1]
        
        # Node cũ giữ nửa trước
        child.keys = child.keys[:mid]
        child.values = child.values[:mid]
        
        # Chèn key giữa vào parent
        parent.keys.insert(i, mid_key)
        parent.values.insert(i, mid_val)
        parent.children.insert(i + 1, new_node)

    def delete(self, key):
        """Xóa key khỏi B-Tree"""
        self._delete(self.root, key)
        
        # Nếu root rỗng, hạ cấp
        if len(self.root.keys) == 0 and not self.root.leaf:
            self.root = self.root.children[0]

    def _delete(self, node, key):
        idx = self._find_key(node, key)
        
        if idx < len(node.keys) and node.keys[idx] == key:
            # Key tìm thấy tại node này
            if node.leaf:
                node.keys.pop(idx)
                node.values.pop(idx)
            else:
                self._delete_internal(node, idx)
        else:
            if node.leaf:
                return  # Không tìm thấy
            
            flag = (idx == len(node.keys))
            
            if len(node.children[idx].keys) < self.t:
                self._fill(node, idx)
            
            if flag and idx > len(node.keys):
                self._delete(node.children[idx - 1], key)
            else:
                self._delete(node.children[idx], key)

    def _delete_internal(self, node, idx):
        key = node.keys[idx]
        
        if len(node.children[idx].keys) >= self.t:
            # Lấy predecessor
            pred_key, pred_val = self._get_predecessor(node.children[idx])
            node.keys[idx] = pred_key
            node.values[idx] = pred_val
            self._delete(node.children[idx], pred_key)
        elif len(node.children[idx + 1].keys) >= self.t:
            # Lấy successor
            succ_key, succ_val = self._get_successor(node.children[idx + 1])
            node.keys[idx] = succ_key
            node.values[idx] = succ_val
            self._delete(node.children[idx + 1], succ_key)
        else:
            self._merge(node, idx)
            self._delete(node.children[idx], key)

    def _get_predecessor(self, node):
        while not node.leaf:
            node = node.children[-1]
        return node.keys[-1], node.values[-1]

    def _get_successor(self, node):
        while not node.leaf:
            node = node.children[0]
        return node.keys[0], node.values[0]

    def _fill(self, node, idx):
        if idx != 0 and len(node.children[idx - 1].keys) >= self.t:
            self._borrow_from_prev(node, idx)
        elif idx != len(node.keys) and len(node.children[idx + 1].keys) >= self.t:
            self._borrow_from_next(node, idx)
        else:
            if idx != len(node.keys):
                self._merge(node, idx)
            else:
                self._merge(node, idx - 1)

    def _borrow_from_prev(self, node, idx):
        child = node.children[idx]
        sibling = node.children[idx - 1]
        
        child.keys.insert(0, node.keys[idx - 1])
        child.values.insert(0, node.values[idx - 1])
        
        if not child.leaf:
            child.children.insert(0, sibling.children.pop())
        
        node.keys[idx - 1] = sibling.keys.pop()
        node.values[idx - 1] = sibling.values.pop()

    def _borrow_from_next(self, node, idx):
        child = node.children[idx]
        sibling = node.children[idx + 1]
        
        child.keys.append(node.keys[idx])
        child.values.append(node.values[idx])
        
        if not child.leaf:
            child.children.append(sibling.children.pop(0))
        
        node.keys[idx] = sibling.keys.pop(0)
        node.values[idx] = sibling.values.pop(0)

    def _merge(self, node, idx):
        child = node.children[idx]
        sibling = node.children[idx + 1]
        
        child.keys.append(node.keys[idx])
        child.values.append(node.values[idx])
        child.keys.extend(sibling.keys)
        child.values.extend(sibling.values)
        
        if not child.leaf:
            child.children.extend(sibling.children)
        
        node.keys.pop(idx)
        node.values.pop(idx)
        node.children.pop(idx + 1)

    def _find_key(self, node, key):
        idx = 0
        while idx < len(node.keys) and node.keys[idx] < key:
            idx += 1
        return idx

    def to_dict(self):
        return self.root.to_dict()

    def get_all_values(self):
        """Lấy tất cả values theo thứ tự key"""
        result = []
        self._inorder(self.root, result)
        return result

    def _inorder(self, node, result):
        if node.leaf:
            result.extend(zip(node.keys, node.values))
        else:
            for i in range(len(node.keys)):
                self._inorder(node.children[i], result)
                result.append((node.keys[i], node.values[i]))
            self._inorder(node.children[-1], result)
