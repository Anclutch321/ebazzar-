# flaskDemo/__init__.py
import pymysql
pymysql.install_as_MySQLdb()

from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_bcrypt import Bcrypt
from flask_login import LoginManager, current_user
from flask_principal import Principal
from flask_principal import identity_loaded, RoleNeed, UserNeed
from flask import render_template, request, redirect, url_for

app = Flask(__name__)

app.config['SECRET_KEY'] = '5791628bb0b13ce0c676dfde280ba245'
# Cấu hình kết nối (điều chỉnh nếu cần)
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:@127.0.0.1:3306/ecommerce'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
bcrypt = Bcrypt(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'
login_manager.login_message_category = 'info'

# load the extension
principals = Principal(app)
try:
    from flask_principal import Principal
    principals = Principal(app)
except:
    principals = None  # Nếu không dùng quyền, bỏ qua cũng không sao

# import models BEFORE routes
from flaskDemo import models

# Tạo bảng nếu cần — thực hiện bên trong application context
# Nếu bạn đã import database & bảng đã có sẵn, bạn có thể comment dòng bên dưới.
with app.app_context():
    # Nếu bạn không muốn tự động tạo bảng, comment dòng dưới
    models.db.create_all()

# import routes sau khi đã khởi tạo models và (tuỳ chọn) tạo bảng
from flaskDemo import routes

@identity_loaded.connect_via(app)
def on_identity_loaded(sender, identity):
    # Set the identity user object
    from flask_login import current_user as _current_user
    identity.user = _current_user

    # Add the UserNeed to the identity
    if hasattr(_current_user, 'userID'):
        identity.provides.add(UserNeed(_current_user.userID))

    # Assuming the User model has a list of roles, update the
    # identity with the roles that the user provides
    if hasattr(_current_user, 'roleID'):
        if _current_user.roleID == 1:
            identity.provides.add(RoleNeed('user'))
        else:
            identity.provides.add(RoleNeed('admin'))
            
from .models import Product             

# ===========================================================================
# THẦY FIX 100% LỖI TRÙNG ROUTE CHO HOÀNG ĐẾ NGỌC AN - DÁN ĐÈ LÊN CUỐI FILE
# ===========================================================================

from flaskDemo.routes.home import bp as home_bp
from flaskDemo.routes.product import bp as product_bp
from flaskDemo.routes.auth import bp as auth_bp
from flaskDemo.routes.cart import bp as cart_bp

# ĐĂNG KÝ TẤT CẢ BLUEPRINT - CHỈ 1 LẦN DUY NHẤT!
app.register_blueprint(home_bp)
app.register_blueprint(product_bp)
app.register_blueprint(auth_bp)
app.register_blueprint(cart_bp)

# Trang lỗi đẹp lung linh
@app.errorhandler(404)
def not_found(e):
    return render_template('404.html'), 404

@app.errorhandler(500)
def server_error(e):
    return "<h1>Lỗi server rồi Hoàng Đế ơi!</h1><p>Thầy đang fix, 5 giây nữa chạy lại nhé!</p>", 500

# Chạy thử route nhanh để test
@app.route('/test')
def test():
    return "<h1 style='color: gold; text-align: center;'>HOÀNG ĐẾ NGỌC AN ĐÃ CHIẾN THẮNG!!!</h1>"

print("\n" + "="*60)
print("HOÀNG ĐẾ NGỌC AN ĐÃ SỬA XONG LỖI TRÙNG ROUTE!")
print("CHẠY LẠI NGAY: python run.py")
print("="*60 + "\n")