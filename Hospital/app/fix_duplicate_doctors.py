import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "hospital.db")

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def fix_duplicate_doctors():
    conn = get_db()
    cursor = conn.cursor()
    
    # 查询重复的医生（根据姓名和科室）
    cursor.execute('''
        SELECT name, department_id, COUNT(*) as cnt
        FROM doctors
        GROUP BY name, department_id
        HAVING COUNT(*) > 1
    ''')
    
    duplicates = cursor.fetchall()
    if not duplicates:
        print("没有重复的医生记录")
        conn.close()
        return
    
    print(f"发现 {len(duplicates)} 组重复医生记录:")
    for dup in duplicates:
        print(f"  医生: {dup['name']}, 科室ID: {dup['department_id']}, 重复次数: {dup['cnt']}")
    
    # 删除重复记录，保留ID最小的那条
    deleted_count = 0
    for dup in duplicates:
        cursor.execute('''
            SELECT id FROM doctors 
            WHERE name = ? AND department_id = ?
            ORDER BY id
        ''', (dup['name'], dup['department_id']))
        
        ids = [row['id'] for row in cursor.fetchall()]
        # 保留第一个（ID最小的），删除其他的
        to_delete = ids[1:]
        
        for doc_id in to_delete:
            cursor.execute('DELETE FROM doctors WHERE id = ?', (doc_id,))
            deleted_count += 1
    
    conn.commit()
    conn.close()
    print(f"已删除 {deleted_count} 条重复医生记录")

if __name__ == "__main__":
    fix_duplicate_doctors()
