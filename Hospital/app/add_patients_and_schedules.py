import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "hospital.db")

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def add_patients():
    """添加30个三字名字的患者数据"""
    conn = get_db()
    cursor = conn.cursor()
    
    # 三字名字的患者数据 - 使用唯一的身份证号
    patients = [
        ("陈小芳", "320101199001011001", "13900139101", "女", "1990-01-01", "北京市朝阳区"),
        ("刘小军", "320101198505051002", "13900139102", "男", "1985-05-05", "北京市海淀区"),
        ("王小燕", "320101200003031003", "13900139103", "女", "2000-03-03", "北京市西城区"),
        ("赵小龙", "320101197808081004", "13900139104", "男", "1978-08-08", "北京市东城区"),
        ("孙小丽", "320101199510101005", "13900139105", "女", "1995-10-10", "北京市丰台区"),
        ("周小强", "320101198812121006", "13900139106", "男", "1988-12-12", "北京市朝阳区"),
        ("吴小美", "320101199203031007", "13900139107", "女", "1992-03-03", "北京市海淀区"),
        ("郑小华", "320101197506051008", "13900139108", "男", "1975-06-05", "北京市西城区"),
        ("冯小婷", "320101199808081009", "13900139109", "女", "1998-08-08", "北京市东城区"),
        ("杨小军", "320101198210101010", "13900139110", "男", "1982-10-10", "北京市丰台区"),
        ("黄小芳", "320101199511111011", "13900139111", "女", "1995-11-11", "北京市石景山区"),
        ("李小伟", "320101198704041012", "13900139112", "男", "1987-04-04", "北京市门头沟区"),
        ("张小丽", "320101199307071013", "13900139113", "女", "1993-07-07", "北京市房山区"),
        ("许小强", "320101198001011014", "13900139114", "男", "1980-01-01", "北京市通州区"),
        ("何小芳", "320101199602021015", "13900139115", "女", "1996-02-02", "北京市顺义区"),
        ("郭小明", "320101198909091016", "13900139116", "男", "1989-09-09", "北京市昌平区"),
        ("林小霞", "320101199404041017", "13900139117", "女", "1994-04-04", "北京市大兴区"),
        ("梁小华", "320101198312121018", "13900139118", "男", "1983-12-12", "北京市怀柔区"),
        ("谢小美", "320101199106061019", "13900139119", "女", "1991-06-06", "北京市平谷区"),
        ("宋小军", "320101197803031020", "13900139120", "男", "1978-03-03", "北京市密云区"),
        ("唐小芳", "320101199704041021", "13900139121", "女", "1997-04-04", "北京市延庆区"),
        ("邓小强", "320101198605051022", "13900139122", "男", "1986-05-05", "北京市朝阳区"),
        ("彭小丽", "320101199906061023", "13900139123", "女", "1999-06-06", "北京市海淀区"),
        ("曾小华", "320101198107071024", "13900139124", "男", "1981-07-07", "北京市西城区"),
        ("肖小美", "320101199408081025", "13900139125", "女", "1994-08-08", "北京市东城区"),
        ("田小军", "320101198409091026", "13900139126", "男", "1984-09-09", "北京市丰台区"),
        ("董小芳", "320101199210101027", "13900139127", "女", "1992-10-10", "北京市石景山区"),
        ("袁小强", "320101197911111028", "13900139128", "男", "1979-11-11", "北京市门头沟区"),
        ("潘小丽", "320101199812121029", "13900139129", "女", "1998-12-12", "北京市房山区"),
        ("于小华", "320101198501011030", "13900139130", "男", "1985-01-01", "北京市通州区"),
    ]
    
    cursor.executemany(
        """INSERT INTO patients (name, id_card, phone, gender, birthday, address, balance) 
           VALUES (?, ?, ?, ?, ?, ?, 100.0)""",
        patients
    )
    conn.commit()
    conn.close()
    print(f"成功添加 {len(patients)} 个患者数据")

def update_schedules():
    """调整排班数据：设置部分医生号源为7/20等，部分医生设置为停诊状态"""
    conn = get_db()
    cursor = conn.cursor()
    
    # 获取所有医生ID
    cursor.execute("SELECT id, name FROM doctors")
    doctors = {row["id"]: row["name"] for row in cursor.fetchall()}
    
    print("医生列表:", doctors)
    
    # 设置部分医生的排班号源
    # 张伟（内科）- 设置一些号源为7/20
    if 1 in doctors:
        cursor.execute("""
            UPDATE schedules 
            SET current_num = 7 
            WHERE doctor_id = 1 AND session_type = 'morning' AND work_date >= DATE('now') AND current_num = 0
        """)
        conn.commit()
        print(f"已更新医生 {doctors[1]} 的排班号源为7/20")
    
    # 李娜（内科）- 设置一些号源为12/15
    if 2 in doctors:
        cursor.execute("""
            UPDATE schedules 
            SET current_num = 12 
            WHERE doctor_id = 2 AND session_type = 'afternoon' AND work_date >= DATE('now') AND current_num = 0
        """)
        conn.commit()
        print(f"已更新医生 {doctors[2]} 的排班号源为12/15")
    
    # 王强（外科）- 设置一些号源为15/20
    if 3 in doctors:
        cursor.execute("""
            UPDATE schedules 
            SET current_num = 15 
            WHERE doctor_id = 3 AND session_type = 'morning' AND work_date >= DATE('now') AND current_num = 0
        """)
        conn.commit()
        print(f"已更新医生 {doctors[3]} 的排班号源为15/20")
    
    # 赵敏（妇产科）- 设置部分停诊
    if 4 in doctors:
        cursor.execute("""
            UPDATE schedules 
            SET status = 'suspended' 
            WHERE doctor_id = 4 AND work_date = DATE('now', '+2 days')
        """)
        conn.commit()
        print(f"已设置医生 {doctors[4]} 部分排班为停诊")
    
    # 刘洋（儿科）- 设置一些号源为5/20
    if 5 in doctors:
        cursor.execute("""
            UPDATE schedules 
            SET current_num = 5 
            WHERE doctor_id = 5 AND session_type = 'morning' AND work_date >= DATE('now') AND current_num = 0
        """)
        conn.commit()
        print(f"已更新医生 {doctors[5]} 的排班号源为5/20")
    
    # 陈静（骨科）- 设置部分停诊
    if 6 in doctors:
        cursor.execute("""
            UPDATE schedules 
            SET status = 'suspended' 
            WHERE doctor_id = 6 AND work_date = DATE('now', '+3 days')
        """)
        conn.commit()
        print(f"已设置医生 {doctors[6]} 部分排班为停诊")
    
    # 杨波（眼科）- 设置一些号源为18/20（即将满）
    if 7 in doctors:
        cursor.execute("""
            UPDATE schedules 
            SET current_num = 18 
            WHERE doctor_id = 7 AND session_type = 'afternoon' AND work_date >= DATE('now') AND current_num = 0
        """)
        conn.commit()
        print(f"已更新医生 {doctors[7]} 的排班号源为18/20")
    
    conn.close()
    print("排班数据调整完成")

def verify_data():
    """验证数据"""
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute("SELECT COUNT(*) FROM patients")
    patient_count = cursor.fetchone()[0]
    print(f"\n患者总数: {patient_count}")
    
    cursor.execute("SELECT COUNT(*) FROM schedules WHERE status = 'suspended'")
    suspended_count = cursor.fetchone()[0]
    print(f"停诊排班数: {suspended_count}")
    
    cursor.execute("SELECT doctor_id, current_num, max_num, status FROM schedules WHERE current_num > 0 LIMIT 10")
    print("\n部分非零号源的排班:")
    for row in cursor.fetchall():
        print(f"  医生ID:{row['doctor_id']}, 当前号源:{row['current_num']}/{row['max_num']}, 状态:{row['status']}")
    
    conn.close()

if __name__ == "__main__":
    print("=" * 50)
    print("添加患者数据和调整排班")
    print("=" * 50)
    
    # 只执行排班更新，患者已添加
    update_schedules()
    verify_data()
    
    print("\n" + "=" * 50)
    print("操作完成！")
    print("=" * 50)