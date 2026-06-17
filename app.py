from flask import Flask, render_template, request, jsonify, session, redirect, url_for
import os
import json
from datetime import datetime
from database import execute_query
from aigc_service import AIGCService
import csv
from io import StringIO

app = Flask(__name__)
app.secret_key = os.urandom(24)

aigc_service = AIGCService()

@app.before_request
def require_login():
    # 对核心业务路由实施鉴权拦截，保障系统数据安全
    allowed_routes = ['login', 'static']
    if request.endpoint not in allowed_routes and 'user_id' not in session:
        return redirect(url_for('login'))
        
    # 如果用户在会话中配置了自定义的 API Key，将其同步至 AIGC 服务实例中
    if 'api_key' in session:
        aigc_service.api_key = session['api_key']
    else:
        aigc_service.api_key = os.environ.get('DASHSCOPE_API_KEY', '')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        data = request.get_json()
        username = data.get('username')
        password = data.get('password')
        
        user = execute_query(
            "SELECT * FROM sys_user WHERE username = ? AND password = ?", 
            (username, password), 
            fetch_one=True
        )
        
        if user:
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['role'] = user['role']
            return jsonify({"status": "success"})
        else:
            return jsonify({"status": "error", "message": "用户名或密码错误"}), 401
            
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

@app.route('/')
def dashboard():
    # 汇总展示关键行为指标，供运营人员快速评估业务状态
    logs_raw = execute_query("SELECT * FROM reader_behavior ORDER BY visit_time DESC LIMIT 10", fetch_all=True)
    logs = [dict(log) for log in logs_raw]
    
    reports_raw = execute_query("SELECT * FROM analysis_report ORDER BY generation_time DESC", fetch_all=True)
    reports = [dict(r) for r in reports_raw]
    
    # 商业化升级：计算看板核心 KPI 指标
    kpi_total_logs = execute_query("SELECT COUNT(*) as total FROM reader_behavior", fetch_one=True)['total']
    
    kpi_avg_duration_row = execute_query("SELECT AVG(duration_seconds) as avg_d FROM reader_behavior", fetch_one=True)
    kpi_avg_duration = round(kpi_avg_duration_row['avg_d'], 1) if kpi_avg_duration_row and kpi_avg_duration_row['avg_d'] is not None else 0
    
    kpi_avg_bounce_row = execute_query("SELECT AVG(bounce_rate) as avg_b FROM reader_behavior", fetch_one=True)
    kpi_avg_bounce = round(kpi_avg_bounce_row['avg_b'] * 100, 1) if kpi_avg_bounce_row and kpi_avg_bounce_row['avg_b'] is not None else 0
    
    kpi_categories_row = execute_query("SELECT COUNT(DISTINCT category) as count_cat FROM reader_behavior", fetch_one=True)
    kpi_categories = kpi_categories_row['count_cat'] if kpi_categories_row else 0
    
    # 获取类别分布数据，供 Chart.js 绘制饼图
    cat_distribution_raw = execute_query("SELECT category, COUNT(*) as count FROM reader_behavior GROUP BY category", fetch_all=True)
    cat_distribution = {row['category']: row['count'] for row in cat_distribution_raw}
    
    # 获取各类别的平均停留时间，供 Chart.js 绘制柱状图
    cat_duration_raw = execute_query("SELECT category, AVG(duration_seconds) as avg_d FROM reader_behavior GROUP BY category", fetch_all=True)
    cat_duration = {row['category']: round(row['avg_d'], 1) for row in cat_duration_raw}
    
    return render_template(
        'dashboard.html', 
        logs=logs, 
        reports=reports,
        kpi_total_logs=kpi_total_logs,
        kpi_avg_duration=kpi_avg_duration,
        kpi_avg_bounce=kpi_avg_bounce,
        kpi_categories=kpi_categories,
        cat_distribution=json.dumps(cat_distribution, ensure_ascii=False),
        cat_duration=json.dumps(cat_duration, ensure_ascii=False)
    )

@app.route('/logs')
def view_logs():
    # 日志管理主页面
    return render_template('logs.html')

@app.route('/api/logs')
def get_logs_api():
    # 日志管理页异步查询，支持搜索、品类筛选与分页
    page = int(request.args.get('page', 1))
    limit = int(request.args.get('limit', 10))
    search = request.args.get('search', '').strip()
    category = request.args.get('category', '').strip()
    offset = (page - 1) * limit
    
    where_clauses = []
    params = []
    
    if search:
        where_clauses.append("(reader_id LIKE ? OR content_title LIKE ?)")
        params.extend([f"%{search}%", f"%{search}%"])
        
    if category:
        where_clauses.append("category = ?")
        params.append(category)
        
    where_sql = ""
    if where_clauses:
        where_sql = "WHERE " + " AND ".join(where_clauses)
        
    count_query = f"SELECT COUNT(*) as total FROM reader_behavior {where_sql}"
    total_row = execute_query(count_query, params, fetch_one=True)
    total = total_row['total'] if total_row else 0
    
    data_query = f"SELECT * FROM reader_behavior {where_sql} ORDER BY visit_time DESC LIMIT ? OFFSET ?"
    data_params = params + [limit, offset]
    logs_raw = execute_query(data_query, data_params, fetch_all=True)
    logs = [dict(log) for log in logs_raw]
    
    return jsonify({
        "status": "success",
        "data": logs,
        "pagination": {
            "total": total,
            "page": page,
            "limit": limit,
            "pages": (total + limit - 1) // limit if total > 0 else 0
        }
    })

@app.route('/api/logs/add', methods=['POST'])
def add_log_api():
    # 手动单条录入读者日志数据，利于进行针对性效果演练
    data = request.get_json() or {}
    reader_id = data.get('reader_id', '').strip()
    content_title = data.get('content_title', '').strip()
    category = data.get('category', '').strip()
    duration = data.get('duration_seconds')
    bounce = data.get('bounce_rate')
    
    if not (reader_id and content_title and category and duration is not None and bounce is not None):
        return jsonify({"status": "error", "message": "请将所有表单字段填写完整"}), 400
        
    try:
        duration = int(duration)
        bounce = float(bounce)
    except ValueError:
        return jsonify({"status": "error", "message": "输入数值格式不正确"}), 400
        
    visit_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    
    execute_query(
        "INSERT INTO reader_behavior (reader_id, content_title, category, visit_time, duration_seconds, bounce_rate) VALUES (?, ?, ?, ?, ?, ?)",
        (reader_id, content_title, category, visit_time, duration, bounce),
        commit=True
    )
    return jsonify({"status": "success", "message": "读者行为数据录入成功！"})

@app.route('/upload', methods=['GET', 'POST'])
def upload_data():
    if request.method == 'POST':
        if 'file' not in request.files:
            return jsonify({"status": "error", "message": "未检测到上传文件"}), 400
            
        file = request.files['file']
        if file.filename == '':
            return jsonify({"status": "error", "message": "未选择文件"}), 400
            
        if file.filename.endswith('.csv'):
            stream = StringIO(file.stream.read().decode("UTF8"), newline=None)
            csv_input = csv.DictReader(stream)
            logs = []
            for row in csv_input:
                # 兼容不同来源日志字段映射
                logs.append((
                    row.get('reader_id', ''),
                    row.get('content_title', ''),
                    row.get('category', '未知'),
                    row.get('visit_time', datetime.now().strftime('%Y-%m-%d %H:%M:%S')),
                    int(row.get('duration_seconds', 0)),
                    float(row.get('bounce_rate', 0.0))
                ))
            if logs:
                execute_query(
                    "INSERT INTO reader_behavior (reader_id, content_title, category, visit_time, duration_seconds, bounce_rate) VALUES (?, ?, ?, ?, ?, ?)",
                    logs,
                    commit=True
                )
            return jsonify({"status": "success", "message": f"成功导入 {len(logs)} 条阅读行为记录"})
            
        elif file.filename.endswith('.json'):
            data = json.load(file)
            logs = []
            for item in data:
                logs.append((
                    item.get('reader_id', ''),
                    item.get('content_title', ''),
                    item.get('category', '未知'),
                    item.get('visit_time', datetime.now().strftime('%Y-%m-%d %H:%M:%S')),
                    item.get('duration_seconds', 0),
                    item.get('bounce_rate', 0.0)
                ))
            if logs:
                execute_query(
                    "INSERT INTO reader_behavior (reader_id, content_title, category, visit_time, duration_seconds, bounce_rate) VALUES (?, ?, ?, ?, ?, ?)",
                    logs,
                    commit=True
                )
            return jsonify({"status": "success", "message": f"成功导入 {len(logs)} 条阅读行为记录"})
        else:
            return jsonify({"status": "error", "message": "仅支持CSV或JSON格式"}), 400

    return render_template('upload.html')

@app.route('/api/analyze', methods=['POST'])
def trigger_analysis():
    # 提取最近的阅读行为数据进行分析计算，扩展支持前台选择的参数约束
    logs_raw = execute_query("SELECT * FROM reader_behavior ORDER BY visit_time DESC LIMIT 100", fetch_all=True)
    logs = [dict(log) for log in logs_raw]
    
    if not logs:
        return jsonify({"status": "error", "message": "暂无行为数据可供分析"}), 400
        
    options = {}
    if request.is_json:
        options = request.get_json() or {}
        
    # 调用AIGC服务进行深度语义挖掘
    analysis_result = aigc_service.analyze_behavior(logs, options)
    
    focus_name = "综合分析"
    focus_area = options.get('focus_area', 'comprehensive')
    if focus_area == 'content':
        focus_name = "内容推荐侧重"
    elif focus_area == 'experience':
        focus_name = "排版体验侧重"
        
    report_name = f"AIGC智能洞察报告_{focus_name}_{datetime.now().strftime('%Y%m%d%H%M')}"
    
    report_id = execute_query(
        """INSERT INTO analysis_report 
           (report_name, generation_time, interest_tags, emotion_tendency, optimization_suggestions)
           VALUES (?, ?, ?, ?, ?)""",
        (
            report_name, 
            datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            json.dumps(analysis_result.get('interest_tags', []), ensure_ascii=False),
            analysis_result.get('emotion_tendency', ''),
            json.dumps(analysis_result.get('optimization_suggestions', []), ensure_ascii=False)
        ),
        commit=True
    )
    
    return jsonify({"status": "success", "report_id": report_id})

@app.route('/report/<int:report_id>')
def view_report(report_id):
    report = execute_query("SELECT * FROM analysis_report WHERE id = ?", (report_id,), fetch_one=True)
    if not report:
        return "报告不存在", 404
        
    report_dict = dict(report)
    report_dict['interest_tags'] = json.loads(report_dict['interest_tags'])
    report_dict['optimization_suggestions'] = json.loads(report_dict['optimization_suggestions'])
    
    return render_template('analysis.html', report=report_dict)

@app.route('/api/report/export/<int:report_id>')
def export_report_json(report_id):
    # 将指定分析报告导出为 JSON 文件
    report = execute_query("SELECT * FROM analysis_report WHERE id = ?", (report_id,), fetch_one=True)
    if not report:
        return jsonify({"status": "error", "message": "该报告不存在"}), 404
        
    report_dict = dict(report)
    try:
        report_dict['interest_tags'] = json.loads(report_dict['interest_tags'])
        report_dict['optimization_suggestions'] = json.loads(report_dict['optimization_suggestions'])
    except Exception:
        pass
        
    # 构造响应返回
    response_data = json.dumps(report_dict, ensure_ascii=False, indent=4)
    return response_data, 200, {
        'Content-Type': 'application/json; charset=utf-8',
        'Content-Disposition': f'attachment; filename=report_{report_id}.json'
    }

@app.route('/settings')
def view_settings():
    # 配置中心：展示当前系统的数据库存储大小及 AIGC API 的挂载连接状态
    user_count = execute_query("SELECT COUNT(*) as total FROM sys_user", fetch_one=True)['total']
    log_count = execute_query("SELECT COUNT(*) as total FROM reader_behavior", fetch_one=True)['total']
    report_count = execute_query("SELECT COUNT(*) as total FROM analysis_report", fetch_one=True)['total']
    
    api_key_configured = bool(session.get('api_key') or os.environ.get('DASHSCOPE_API_KEY'))
    api_key_masked = ""
    configured_key = session.get('api_key') or os.environ.get('DASHSCOPE_API_KEY')
    if configured_key:
        api_key_masked = configured_key[:4] + "*" * (len(configured_key) - 8) + configured_key[-4:] if len(configured_key) > 8 else "****"
        
    return render_template(
        'settings.html', 
        user_count=user_count, 
        log_count=log_count, 
        report_count=report_count,
        api_key_configured=api_key_configured,
        api_key_masked=api_key_masked
    )

@app.route('/api/settings', methods=['POST'])
def save_settings():
    # 动态在会话端配置大模型 API 访问密钥，实现无损热拔插
    data = request.get_json() or {}
    api_key = data.get('api_key', '').strip()
    
    if api_key:
        session['api_key'] = api_key
        aigc_service.api_key = api_key
    else:
        session.pop('api_key', None)
        aigc_service.api_key = os.environ.get('DASHSCOPE_API_KEY', '')
        
    return jsonify({"status": "success", "message": "AIGC 引擎配置已成功生效！"})

@app.route('/api/settings/reset-db', methods=['POST'])
def reset_database_api():
    # 一键清空并重置测试环境，便于快捷演示
    try:
        from init_db import initialize_database
        initialize_database()
        return jsonify({"status": "success", "message": "系统环境数据库重置成功！"})
    except Exception as e:
        return jsonify({"status": "error", "message": f"重置发生异常: {str(e)}"}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5055, debug=False)
