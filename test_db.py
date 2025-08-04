from app import app, db
from models import AdminUser

def init_db():
    with app.app_context():
        # Tạo tất cả các bảng
        db.create_all()
        
        # Kiểm tra xem đã có admin nào chưa
        admin = AdminUser.query.filter_by(username='admin').first()
        if not admin:
            # Tạo admin mặc định
            admin = AdminUser(
                username='admin',
                email='admin@example.com',
                full_name='System Administrator',
                role='admin',
                is_active=True
            )
            admin.set_password('admin123')
            db.session.add(admin)
            db.session.commit()
            print("✅ Đã tạo admin user mặc định: admin/admin123")
        else:
            print("ℹ️ Admin user đã tồn tại")

if __name__ == '__main__':
    init_db()
