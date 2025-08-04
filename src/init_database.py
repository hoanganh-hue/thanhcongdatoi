from app import app
from models import db, AdminUser, BusinessTypeEnum, IndustryEnum
from datetime import datetime

def init_database():
    """Khởi tạo cơ sở dữ liệu và tạo dữ liệu mẫu"""
    with app.app_context():
        print("Đang tạo các bảng database...")
        db.create_all()
        
        # Tạo admin user mặc định
        admin_user = AdminUser.query.filter_by(username='admin').first()
        if not admin_user:
            admin_user = AdminUser(
                username='admin',
                email='admin@zalopay.vn',
                full_name='System Administrator',
                role='super_admin',
                is_active=True,
                created_at=datetime.utcnow()
            )
            admin_user.set_password('admin123')
            db.session.add(admin_user)
            db.session.commit()
            print("✅ Đã tạo admin user mặc định: admin/admin123")
        else:
            print("ℹ️ Admin user đã tồn tại")
        
        print("✅ Database đã được khởi tạo thành công!")
        print(f"📊 Số lượng bảng: {len(db.metadata.tables)}")
        print("📋 Danh sách bảng:")
        for table_name in db.metadata.tables.keys():
            print(f"   - {table_name}")

if __name__ == '__main__':
    init_database()
