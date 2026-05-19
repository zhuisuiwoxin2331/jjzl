
from app.core.security import get_password_hash

# 生成 admin123 的哈希值
hash_value = get_password_hash("admin123")
print(f"Password hash for 'admin123':")
print(hash_value)
