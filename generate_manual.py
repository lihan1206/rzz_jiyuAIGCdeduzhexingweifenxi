# -*- coding: utf-8 -*-
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.style import WD_STYLE_TYPE
import os

project_root = r"g:\code\ruanzhu\1\4\jiyuAIGCdeduzhexingweifenxi"
output_file = os.path.join(project_root, "软件操作手册.docx")

doc = Document()

# Set document styles
style = doc.styles['Normal']
style.font.name = '微软雅黑'
style.font.size = Pt(10)
style._element.rPr.rFonts.set('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}eastAsia', '微软雅黑')

title_style = doc.styles['Heading 1']
title_style.font.name = '微软雅黑'
title_style.font.size = Pt(16)
title_style.font.bold = True
title_style.font.color.rgb = RGBColor(0, 51, 102)

heading2_style = doc.styles['Heading 2']
heading2_style.font.name = '微软雅黑'
heading2_style.font.size = Pt(13)
heading2_style.font.bold = True
heading2_style.font.color.rgb = RGBColor(0, 76, 153)

# Helper functions
def add_title(doc, text):
    p = doc.add_paragraph(text, style='Heading 1')
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    return p

def add_heading(doc, text, level=2):
    return doc.add_heading(text, level=level)

def add_para(doc, text):
    p = doc.add_paragraph(text)
    p.paragraph_format.space_after = Pt(6)
    return p

def add_short_para(doc, text):
    """Add a short paragraph, max 2 sentences"""
    p = doc.add_paragraph(text)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.15
    return p

def add_bullet(doc, text):
    p = doc.add_paragraph(text, style='List Bullet')
    p.paragraph_format.space_after = Pt(3)
    return p

# ========== 文档内容 ==========

# 封面标题
add_title(doc, "基于AIGC的读者行为分析与服务优化系统")
add_title(doc, "操作手册")

doc.add_paragraph()
add_para(doc, "软件版本：V1.0")
add_para(doc, "适用对象：内容运营人员、系统管理员")
add_para(doc, "发布日期：2026年6月")

doc.add_page_break()

# 一、软件概述
add_heading(doc, "一、软件概述", 1)

add_short_para(doc, "基于AIGC的读者行为分析与服务优化系统是一款面向内容资讯平台的数据分析工具。使用Python语言开发，采用了Flask微框架搭配SQLite数据库，支持在Windows操作系统环境下运行。")

add_short_para(doc, "系统解决了内容运营人员难以直观了解读者阅读偏好和行为的痛点问题，通过采集读者日志、AIGC智能分析、生成可视化报告，帮助运营人员优化内容推荐策略并提升读者的阅读体验。")

add_short_para(doc, "适用于科技、历史、教育等品类内容平台的数据分析场景。")

doc.add_paragraph()

# 二、部署与安装
add_heading(doc, "二、部署与安装", 1)

add_heading(doc, "系统要求", 2)
add_bullet(doc, "操作系统：Windows 10 或 Windows 11")
add_bullet(doc, "内存：8GB 及以上")
add_bullet(doc, "硬盘：256GB 及以上可用空间")
add_bullet(doc, "网络：需要访问互联网以下载依赖包")

add_heading(doc, "安装步骤", 2)

add_short_para(doc, "第一步：确保电脑上已安装Python 3.12或更高版本，打开命令提示符输入 python --version 确认。")

add_short_para(doc, "第二步：进入项目目录，执行 pip install -r requirements.txt 安装所需的Python依赖包。")

add_short_para(doc, "第三步：依赖安装完成后，在项目根目录下执行 python app.py 命令启动系统。")

add_short_para(doc, "第四步：打开浏览器访问 http://localhost:5055 即可看到登录页面。使用初始账号 admin 密码 admin123 登录系统。")

doc.add_paragraph()

# 三、登录与初始化
add_heading(doc, "三、登录与初始化", 1)

add_short_para(doc, "系统部署完成后首次使用时，需要使用管理员账号登录并进行基本配置。")

add_heading(doc, "登录操作", 2)

add_short_para(doc, "在浏览器地址栏输入 http://localhost:5055 打开系统登录页面。在账号输入框中填写 admin，在密码输入框中填写 admin123，然后点击登录按钮。登录成功后会自动跳转到数据看板页面。")

add_short_para(doc, "首次登录后建议先进入引擎设置页面配置API Key，以启用完整的AIGC智能分析功能。")

doc.add_paragraph()

# 四、核心功能操作
add_heading(doc, "四、核心功能操作", 1)

# 4.1 数据导入
add_heading(doc, "4.1 数据导入功能", 2)

add_short_para(doc, "数据导入功能支持批量导入读者阅读行为日志数据文件。")

add_heading(doc, "批量导入CSV文件", 2)

add_short_para(doc, "点击左侧菜单的数据导入选项进入上传页面。准备符合格式要求的CSV文件，文件需包含 reader_id、content_title、category、duration_seconds、bounce_rate 等字段。点击选择文件按钮选中CSV文件，然后点击开始导入按钮上传。系统解析完成后会显示成功导入的记录条数。")

add_heading(doc, "批量导入JSON文件", 2)

add_short_para(doc, "JSON格式文件的字段要求与CSV相同，为数组结构每个元素包含上述字段。上传成功后同样会显示导入条数提示。")

doc.add_paragraph()

# 4.2 日志管理
add_heading(doc, "4.2 日志管理功能", 2)

add_short_para(doc, "日志管理页面提供了读者行为数据的查询、筛选和手工录入功能。")

add_heading(doc, "查询和筛选日志", 2)

add_short_para(doc, "进入日志管理页面后，可在模糊检索输入框中填写读者ID或文章标题关键词进行搜索。选择频道品类下拉框可筛选特定分类的日志。设置好筛选条件后点击筛选数据按钮，下方表格会显示符合条件的结果，支持分页浏览。")

add_heading(doc, "手工录入单条日志", 2)

add_short_para(doc, "点击页面右上角的手动录入行为数据按钮打开录入弹窗。依次填写读者识别号、阅读文章标题、归属频道品类、访问停留时长、页面跳出情况等字段。注意停留时长单位为秒，跳出率填写0到1之间的小数。填写完成后点击确认提交入库按钮。提交成功后会关闭弹窗并刷新列表数据。")

doc.add_paragraph()

# 4.3 数据看板
add_heading(doc, "4.3 数据看板功能", 2)

add_short_para(doc, "数据看板是系统的主页面，展示了关键业务指标和可视化图表。")

add_heading(doc, "查看KPI指标卡片", 2)

add_short_para(doc, "页面顶部展示了四张指标卡片，分别是累计采集日志条数、平均停留时长、平台平均跳出率、覆盖内容分区数。这些数据实时从数据库统计而来，反映了平台当前的业务状态。")

add_heading(doc, "查看分类图表", 2)

add_short_para(doc, "指标卡片下方有两张图表。左侧是读者兴趣类别分布的环形图，展示了不同频道的日志数量占比。右侧是各频道平均停留时长的柱状图，展示了不同品类的读者平均阅读时长。看板下方还列出了最近10条读者访问的原始记录。")

doc.add_paragraph()

# 4.4 AIGC智能分析
add_heading(doc, "4.4 AIGC智能分析功能", 2)

add_short_para(doc, "这是系统的核心功能，通过AIGC对读者行为数据进行深度语义分析并生成优化建议报告。")

add_heading(doc, "启动分析任务", 2)

add_short_para(doc, "点击页面右上角的配置AIGC分析引擎按钮打开参数配置弹窗。首先选择模型引擎版本，推荐使用标准版的通义千问。然后选择分析调优侧重点：综合运营画像会综合诊断内容策略和页面指标，内容优化偏向会侧重推荐流和品类吸引策略，阅读体验偏向会侧重跳出控制和排版改进。也可以在附加个性化约束指令框中输入特定的调优要求。设置完成后点击启动AIGC分析按钮。")

add_short_para(doc, "系统会调用通义千问API对最近100条行为数据进行语义分析，分析完成后自动跳转到报告详情页面。如果未配置API Key，系统会自动使用内置的离线分析引擎进行分析。")

add_heading(doc, "查看分析报告", 2)

add_short_para(doc, "报告页面展示了AIGC生成的分析结果，包括读者核心兴趣画像标签、情绪倾向与阅读偏好、以及3条运营决策辅助与改进建议。点击页面右上角的导出JSON归档按钮可将报告下载到本地。点击打印报告视图按钮可调用浏览器打印功能。")

doc.add_paragraph()

# 4.5 系统设置
add_heading(doc, "4.5 系统设置功能", 2)

add_short_para(doc, "系统设置页面提供了AIGC API配置和数据库运维管理功能。")

add_heading(doc, "配置API Key", 2)

add_short_para(doc, "进入引擎设置页面，滚动到AIGC大语言模型对接配置区域。在阿里云DashScope API Key输入框中粘贴您的API Key密钥，然后点击保存配置按钮。保存成功后页面会自动刷新，连接状态会显示为已连接。API Key仅保存在当前浏览器会话中，关闭浏览器后需要重新配置。")

add_heading(doc, "重置数据库", 2)

add_short_para(doc, "点击系统诊断与运维控制台区域的一键重置业务数据库按钮会弹出确认提示。确认重置后会清空所有手动录入的日志和生成的报告，恢复为出厂的演示数据。这个操作不可逆，重置前请确认已备份重要数据。")

doc.add_paragraph()

# 五、常见问题
add_heading(doc, "五、常见问题", 1)

add_heading(doc, "Q: 登录时提示用户名或密码错误？", 2)
add_short_para(doc, "A: 请确认使用的是初始账号 admin 和密码 admin123。如果密码已修改过，请使用正确的账号密码登录。如遗忘密码可联系系统管理员重置。")

add_heading(doc, "Q: 点击启动AIGC分析后提示分析失败？", 2)
add_short_para(doc, "A: 这通常是因为未配置API Key或API Key已过期。请进入引擎设置页面配置有效的DashScope API Key。配置后会显示已连接状态，此时重新发起分析即可。")

add_heading(doc, "Q: 导入CSV文件后显示导入0条记录？", 2)
add_short_para(doc, "A: 请检查CSV文件的字段名称是否完全匹配要求的 reader_id、content_title、category、duration_seconds、bounce_rate 等字段名。如果文件包含表头但数据行为空行，需要删除空行后重新上传。")

add_heading(doc, "Q: 页面图表不显示数据？", 2)
add_short_para(doc, "A: 这是因为数据库中没有读者行为日志。请先通过手工录入或批量导入功能添加一些日志数据，然后再查看数据看板，图表就会正常渲染展示了。")

add_heading(doc, "Q: 系统运行缓慢或页面加载超时？", 2)
add_short_para(doc, "A: 可能是数据库中积累了较多数据导致查询变慢。请进入引擎设置页面使用一键重置功能恢复初始状态，或检查服务器内存和CPU使用情况是否正常。")

doc.add_paragraph()

# 六、退出系统
add_heading(doc, "六、退出系统", 1)

add_short_para(doc, "点击页面右上角的用户名旁边的退出系统链接即可安全退出系统。退出后会清除当前会话信息并返回登录页面。退出系统前建议确认数据已正确保存。")

# 保存文档
doc.save(output_file)
print(f"操作手册已生成: {output_file}")
