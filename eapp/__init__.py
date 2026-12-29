from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
import cloudinary

# Khởi tạo một thực thể ứng dụng Flask
# Biến đặc biệt __name__ giúp Flask xác định vị trí thư mục gốc của project
app = Flask(__name__)
app.secret_key = 'jakjfijnsajdfipanfasnsdijfasdnfedsa'
app.config["SQLALCHEMY_DATABASE_URI"] ="mysql+pymysql://root:root@localhost/cafedb?charset=utf8mb4"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["PAGE_SIZE"] = 8

db = SQLAlchemy(app=app)
login = LoginManager(app=app)

cloudinary.config(
    cloud_name='zezjptui',
    api_key='397657834669244',
    api_secret='boj9UnpWMvWEDns81i-PHDFINH4'
)