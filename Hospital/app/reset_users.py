from models.db import get_db
from models.user import UserModel

def reset_users():
    conn = get_db()
    cursor = conn.cursor()
    
    # 删除所有用户（保留管理员）
    cursor.execute("DELETE FROM users WHERE id != 1")
    conn.commit()
    
    # 创建医生账号
    doctor = UserModel.create("doctor", "123456", "张医生", "13800138001", 3)
    print(f"创建医生账号: {doctor.username}")
    
    # 创建护士账号
    nurse = UserModel.create("nurse", "123456", "李护士", "13900139001", 2)
    print(f"创建护士账号: {nurse.username}")
    
    conn.close()
    print("用户重置完成，当前有3个账号：")
    print("1. admin / 123456 (系统管理员)")
    print("2. doctor / 123456 (医生)")
    print("3. nurse / 123456 (护士)")

if __name__ == "__main__":
    reset_users()