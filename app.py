from flask import Flask, request, render_template_string, redirect
import os

app = Flask(__name__)

FILE_PATH = "messages.txt"
MAX_SIZE = 100 * 1024 * 1024  # 100 MB

# HTML 模板（简单内联模板）
TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
  <meta charset="utf-8">
  <title>Public Message Board</title>
  <style>
    body { font-family: Arial, sans-serif; margin: 40px; background:#f6f7fb; color:#222; }
    .container { max-width:800px; margin:auto; background:white; padding:20px; border-radius:8px; box-shadow:0 2px 10px rgba(0,0,0,0.06); }
    textarea { width:100%; height:90px; padding:8px; border-radius:6px; border:1px solid #ddd; resize:vertical; }
    input[type=text] { width:100%; padding:8px; border-radius:6px; border:1px solid #ddd; }
    button { background:#0d6efd; color:white; border:none; padding:10px 16px; border-radius:6px; cursor:pointer; }
    .msg { border-bottom:1px solid #eee; padding:10px 0; }
    .meta { color:#666; font-size:13px; margin-bottom:6px; }
    .note { color:#777; font-size:13px; margin-bottom:12px; }
  </style>
</head>
<body>
  <div class="container">
    <h2>📢 Public Message Board</h2>
    <p class="note">⚠️ All messages are public. Do not post private information. Messages are limited by file size (oldest messages removed when >100MB).</p >

    <form method="post" action="/">
      <input type="text" name="name" placeholder="Your name (optional)"><br><br>
      <textarea name="message" placeholder="Write your message..." required></textarea><br><br>
      <button type="submit">Post Message</button>
    </form>

    <hr>
    <h3>Messages (newest first)</h3>
    {% for m in messages %}
      <div class="msg">
        <div class="meta">{{ m.name }}</div>
        <div>{{ m.text }}</div>
      </div>
    {% else %}
      <p>No messages yet. Be the first to post!</p >
    {% endfor %}
  </div>
</body>
</html>
"""

def check_and_trim_file():
    """如果 messages.txt 超过 MAX_SIZE，删除最早的 10% 行以释放空间。"""
    if os.path.exists(FILE_PATH) and os.path.getsize(FILE_PATH) > MAX_SIZE:
        # 读所有行
        with open(FILE_PATH, "r", encoding="utf-8") as f:
            lines = f.readlines()
        # 删除最早 10% 的行（至少 1 行）
        keep_from = max(1, int(len(lines) * 0.1))
        new_lines = lines[keep_from:]
        with open(FILE_PATH, "w", encoding="utf-8") as f:
            f.writelines(new_lines)

def load_messages():
    """读取 messages.txt，返回最近的若干条（默认显示全部）"""
    if not os.path.exists(FILE_PATH):
        return []
    with open(FILE_PATH, "r", encoding="utf-8") as f:
        lines = f.read().splitlines()
    # 每行格式："name\tmessage"（name 可能为空）
    messages = []
    for line in lines:
        if "\t" in line:
            name, text = line.split("\t", 1)
        else:
            name, text = "Anonymous", line
        messages.append({"name": name or "Anonymous", "text": text})
    return messages

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        name = request.form.get("name", "").strip() or "Anonymous"
        text = request.form.get("message", "").strip()
        # 简单长度限制（避免单条巨长）
        if len(text) > 5000:
            text = text[:5000]
        # 保存为一行：name \t message \n
        with open(FILE_PATH, "a", encoding="utf-8") as f:
            f.write(f"{name}\t{text}\n")
        # 检查并按需清理文件
        check_and_trim_file()
        return redirect("/")  # POST-Redirect-GET 防止重复提交

    messages = load_messages()
    # 倒序显示：最新的在最前
    messages = list(reversed(messages))
    return render_template_string(TEMPLATE, messages=messages)

if __name__ == "__main__":
    # 在本地开发时开启 debug；部署到 Render 时会用 gunicorn 启动（无需 debug）
    app.run(host="0.0.0.0", port=5000, debug=True)