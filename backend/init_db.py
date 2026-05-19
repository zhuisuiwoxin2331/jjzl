
from app.core.database import SessionLocal, engine, Base
from app.models.models import User, HabitTemplate
from datetime import datetime

def init_db():
    # 创建所有表
    Base.metadata.create_all(bind=engine)
    print("Database tables created successfully")
    
    db = SessionLocal()
    try:
        # 检查是否已有管理员用户
        admin_user = db.query(User).filter(User.phone == "13800138000").first()
        if not admin_user:
            # 创建管理员用户 - 使用预计算的 bcrypt 哈希 (密码: admin123)
            admin = User(
                phone="13800138000",
                nickname="管理员",
                password_hash="$pbkdf2-sha256$29000$V6p1jhHifC9FqFUKwZiTMg$svFzOGgBP4ZbNw6sC1CdOMYBvvcYg3dPOTPl.oRDQCM",
                role="admin",
                is_active=True,
                created_at=datetime.now(),
                updated_at=datetime.now()
            )
            db.add(admin)
            db.commit()
            print("Default admin created: 13800138000 / admin123")
        else:
            print("Admin already exists")
        
        # 检查是否已有习惯模板
        template_count = db.query(HabitTemplate).count()
        if template_count == 0:
            # 创建默认习惯模板
            templates = [
                HabitTemplate(name="早起", icon="🌅", color="#FF9800", frequency="daily", is_active=True),
                HabitTemplate(name="喝水", icon="💧", color="#2196F3", frequency="daily", is_active=True),
                HabitTemplate(name="运动", icon="🏃", color="#4CAF50", frequency="daily", is_active=True),
                HabitTemplate(name="阅读", icon="📚", color="#9C27B0", frequency="daily", is_active=True),
                HabitTemplate(name="早睡", icon="🌙", color="#673AB7", frequency="daily", is_active=True),
            ]
            db.add_all(templates)
            db.commit()
            print(f"Inserted {len(templates)} habit templates")
        else:
            print(f"Already {template_count} habit templates")
            
    except Exception as e:
        db.rollback()
        print(f"Initialization failed: {e}")
        raise
    finally:
        db.close()
    
    print("Database initialized!")

if __name__ == "__main__":
    init_db()
