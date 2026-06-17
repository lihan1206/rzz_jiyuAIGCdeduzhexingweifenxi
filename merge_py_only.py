# -*- coding: utf-8 -*-
import os

project_root = r"g:\code\ruanzhu\1\4\jiyuAIGCdeduzhexingweifenxi"
output_file = os.path.join(project_root, "源代码.md")

# 仅包含.py后端核心代码
py_files = [
    ("app.py", 1),
    ("aigc_service.py", 2),
    ("database.py", 3),
    ("init_db.py", 4),
]

py_files.sort(key=lambda x: x[1])

with open(output_file, 'w', encoding='utf-8') as out:
    for filename, order in py_files:
        filepath = os.path.join(project_root, filename)
        if os.path.exists(filepath):
            print(f"Merging: {filename}")
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()
            out.write(content)
            out.write("\n\n")

print(f"Done! Output: {output_file}")
with open(output_file, 'r', encoding='utf-8') as f:
    lines = len(f.readlines())
print(f"Total lines: {lines}")
