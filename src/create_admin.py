from app import app
from models import db, AdminUser
from datetime import datetime

def create_admin_user(username, email, password, full_name):
    """Tạo admin user mới"""
    with app.app_context():
        # Kiểm tra xem user đã tồn tại chưa
        existing_user = AdminUser.query.filter_by(username=username).first()
        if existing_user:
            print(f"❌ User {username} đã tồn tại")
            return False
        
        admin_user = AdminUser(
            username=username,
            email=email,
            full_name=full_name,
            role='admin',
            is_active=True,
            created_at=datetime.utcnow()
        )
        admin_user.set_password(password)
        db.session.add(admin_user)
        db.session.commit()
        print(f"✅ Đã tạo admin user: {username}")
        return True

def change_admin_password(username, new_password):
    """Thay đổi mật khẩu admin"""
    with app.app_context():
        admin = AdminUser.query.filter_by(username=username).first()
        if admin:
            admin.set_password(new_password)
            db.session.commit()
            print(f"✅ Đã thay đổi mật khẩu cho {username}")
            return True
        else:
            print(f"❌ Không tìm thấy user {username}")
            return False

if __name__ == '__main__':
    # Ví dụ tạo admin user mới
    create_admin_user('newadmin', 'newadmin@zalopay.vn', 'secure123', 'New Administrator')
    
    # Ví dụ thay đổi mật khẩu
    # change_admin_password('admin', 'new_secure_password_123')
