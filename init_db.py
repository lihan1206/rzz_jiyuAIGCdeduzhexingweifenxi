import os
import sqlite3
import json
from database import DATABASE_PATH, execute_query

def initialize_database():
    if os.path.exists(DATABASE_PATH):
        os.remove(DATABASE_PATH)
        
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    
    # 用户表，用于登录鉴权
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS sys_user (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL,
            role TEXT NOT NULL
        )
    ''')
    
    # 读者行为记录表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS reader_behavior (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            reader_id TEXT NOT NULL,
            content_title TEXT NOT NULL,
            category TEXT NOT NULL,
            visit_time TEXT NOT NULL,
            duration_seconds INTEGER NOT NULL,
            bounce_rate REAL NOT NULL
        )
    ''')
    
    # 平台分析报告表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS analysis_report (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            report_name TEXT NOT NULL,
            generation_time TEXT NOT NULL,
            interest_tags TEXT NOT NULL,
            emotion_tendency TEXT NOT NULL,
            optimization_suggestions TEXT NOT NULL
        )
    ''')
    
    # 插入初始管理员数据
    cursor.execute("INSERT INTO sys_user (username, password, role) VALUES ('admin', 'admin123', 'operator')")
    
    # 插入真实场景的阅读行为日志以供演示和逻辑验证
    sample_logs = [
        ('U-10021', '人工智能时代的内容创作范式转换', '科技', '2026-06-08 10:15:22', 320, 0.1),
        ('U-10022', '人类简史：从动物到上帝', '历史', '2026-06-08 10:20:05', 45, 0.9),
        ('U-10023', 'AIGC在教育行业的深度应用探索', '科技', '2026-06-08 11:05:10', 480, 0.05),
        ('U-10024', '晚清民国的社会文化变迁', '历史', '2026-06-08 14:12:33', 120, 0.6),
        ('U-10025', '基于Python的深度学习实践', '教育', '2026-06-08 15:40:11', 850, 0.0),
        ('U-10026', '未来简史：数据主义的崛起', '科技', '2026-06-08 16:22:45', 210, 0.4),
        ('U-10027', '通识教育的价值与挑战', '教育', '2026-06-09 09:10:00', 300, 0.2),
        ('U-10021', '图解大模型微调技术', '科技', '2026-06-09 09:45:12', 600, 0.0)
    ]
    
    cursor.executemany('''
        INSERT INTO reader_behavior (reader_id, content_title, category, visit_time, duration_seconds, bounce_rate)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', sample_logs)
    
    # 插入一份历史分析报告记录
    historical_tags = json.dumps(["前沿科技", "深度学习", "教育创新"])
    historical_suggestions = json.dumps([
        "针对【科技】类内容的深度阅读特征，建议在首页增加硬核科技文章的推荐比重。",
        "【历史】类文章的平均跳出率较高，建议优化排版设计，在文章开头增加核心摘要以吸引读者继续阅读。",
        "监测到用户对AIGC和教育结合的话题表现出浓厚兴趣，可策划相关专题进行集中推送。"
    ])
    
    cursor.execute('''
        INSERT INTO analysis_report (report_name, generation_time, interest_tags, emotion_tendency, optimization_suggestions)
        VALUES (?, ?, ?, ?, ?)
    ''', ('6月第一周读者行为洞察报告', '2026-06-07 18:00:00', historical_tags, '积极求知、深度思考', historical_suggestions))
    
    conn.commit()
    conn.close()
    print("数据库初始化完成，已载入基础业务数据。")

if __name__ == '__main__':
    initialize_database()
