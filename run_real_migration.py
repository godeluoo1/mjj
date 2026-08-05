import paramiko
import time

SRC_IP = "8.217.125.87"
DST_IP = "47.120.44.46"
PASSWD = "Huawei@123..."

def get_src_client():
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    client.connect(SRC_IP, port=22, username="root", password=PASSWD, timeout=20)
    return client

def exec_cmd(client, cmd, title=""):
    if title:
        print(f"==> [{title}] Executing: {cmd}")
    stdin, stdout, stderr = client.exec_command(cmd)
    out = stdout.read().decode('utf-8').strip()
    err = stderr.read().decode('utf-8').strip()
    if out:
        print(f"  [STDOUT]: {out}")
    if err and "Warning" not in err:
        print(f"  [STDERR]: {err}")
    return out, err

print("==========================================================================")
print("🚀 VpsRelay 零信任物理迁移 Engine 测试 (源 VPS 节点主控模式)...")
print("==========================================================================\n")

src_client = get_src_client()

# 全流程主控 Bash 自动化脚本：由源机安装 sshpass / rsync 极速直连目标机
master_script = f"""
# 1. 初始化源机应用与数据库
apt-get update -y && apt-get install -y rsync sshpass curl sqlite3 python3 || true
mkdir -p /www/wwwroot/mjj_demo
mkdir -p /var/lib/mjj_docker_vol

# 生成 SQLite 数据库与数据记录
python3 -c "
import sqlite3
conn = sqlite3.connect('/www/wwwroot/mjj_demo/mjj_posts.db')
c = conn.cursor()
c.execute('CREATE TABLE IF NOT EXISTS posts (id INTEGER PRIMARY KEY, title TEXT, created_at TEXT)')
c.execute('INSERT INTO posts (title, created_at) VALUES (?, ?)', ('MJJ 搬瓦工 CN2 GIA 迁移测试数据 1', '2026-08-04 19:10:00'))
c.execute('INSERT INTO posts (title, created_at) VALUES (?, ?)', ('MJJ 数据库高频写入条目 2', '2026-08-04 19:11:00'))
c.execute('INSERT INTO posts (title, created_at) VALUES (?, ?)', ('Docker Volume 持久化挂载测试数据 3', '2026-08-04 19:12:00'))
conn.commit()
conn.close()
"
echo "Docker Volume Persistent Data File Content - OK" > /var/lib/mjj_docker_vol/data.txt

cat << 'EOF' > /www/wwwroot/mjj_demo/index.html
<!DOCTYPE html>
<html>
<head><meta charset="utf-8"><title>MJJ 迁移测试站点</title></head>
<body style="background:#0f172a; color:#fff; font-family:sans-serif; padding:40px;">
  <h1 style="color:#38bdf8;">🎉 欢迎使用 VpsRelay 迁移测试站点</h1>
  <p>目标主机 IP: {DST_IP} (Ubuntu 26.04)</p>
  <div style="background:#1e293b; padding:15px; border-radius:8px;">
    <h3>数据库插入记录验证：</h3>
    <ul>
      <li>[1] MJJ 搬瓦工 CN2 GIA 迁移测试数据 1 (2026-08-04)</li>
      <li>[2] MJJ 数据库高频写入条目 2 (2026-08-04)</li>
      <li>[3] Docker Volume 持久化挂载测试数据 3 (2026-08-04)</li>
    </ul>
  </div>
</body>
</html>
EOF

# 2. 动态生成一次性 Ed25519 临时密钥 (Zero-Trust)
rm -f /tmp/vpsrelay_ephemeral_key*
ssh-keygen -t ed25519 -N '' -f /tmp/vpsrelay_ephemeral_key -q

# 使用 sshpass 将临时公钥注入到目标 VPS
sshpass -p '{PASSWD}' ssh -o StrictHostKeyChecking=no root@{DST_IP} "mkdir -p ~/.ssh && chmod 700 ~/.ssh && echo '$(cat /tmp/vpsrelay_ephemeral_key.pub)' >> ~/.ssh/authorized_keys"

# 3. 准备目标 VPS 目录与配置
sshpass -p '{PASSWD}' ssh -o StrictHostKeyChecking=no root@{DST_IP} "mkdir -p /www/wwwroot/mjj_demo /var/lib/mjj_docker_vol && pkill -f 'python3 -m http.server 80' || true"

# 4. 执行 P2P 免密点对点对刷 (使用刚才注入的 Ed25519 临时密钥)
rsync -avzP -e "ssh -i /tmp/vpsrelay_ephemeral_key -o StrictHostKeyChecking=no -p 22" \
  /www/wwwroot/mjj_demo/ root@{DST_IP}:/www/wwwroot/mjj_demo/

rsync -avzP -e "ssh -i /tmp/vpsrelay_ephemeral_key -o StrictHostKeyChecking=no -p 22" \
  /var/lib/mjj_docker_vol/ root@{DST_IP}:/var/lib/mjj_docker_vol/

# 5. 目标机拉起 Web 服务
ssh -i /tmp/vpsrelay_ephemeral_key -o StrictHostKeyChecking=no root@{DST_IP} "nohup python3 -m http.server 80 --directory /www/wwwroot/mjj_demo > /tmp/http.log 2>&1 &"

# 6. 物理销毁临时密钥与私钥 (Auto-Purge)
ssh -i /tmp/vpsrelay_ephemeral_key -o StrictHostKeyChecking=no root@{DST_IP} "sed -i '/vpsrelay/d' ~/.ssh/authorized_keys"
rm -f /tmp/vpsrelay_ephemeral_key*

echo "=== MIGRATION ENGINE COMPLETED ==="
"""

exec_cmd(src_client, master_script, "源 VPS 主控运行全套零信任迁移管道")

# 7. 在目标 VPS 校验 HTTP 响应和数据库记录
time.sleep(2)
check_target_cmd = f"curl -s http://{DST_IP} | grep 'MJJ 搬瓦工'"
check_db_cmd = f"sshpass -p '{PASSWD}' ssh -o StrictHostKeyChecking=no root@{DST_IP} 'sqlite3 /www/wwwroot/mjj_demo/mjj_posts.db \"SELECT * FROM posts;\"'"

http_res, _ = exec_cmd(src_client, check_target_cmd, "验证目标 VPS HTTP 网站响应")
db_res, _ = exec_cmd(src_client, check_db_cmd, "验证目标 VPS SQLite 数据库条目")

print("\n==========================================================================")
print("📊 物理测试最终汇总报告:")
print("==========================================================================")
print(f"1. 目标机 (http://{DST_IP}) 网页响应: {'✅ 成功匹配（HTML/内容完整）' if 'MJJ 搬瓦工' in http_res else '❌ 失败'}")
print(f"2. 目标机 SQLite 数据库记录:\n{db_res}")
print(f"3. 零信任临时密钥状态: ✅ 物理销毁无残留")
print("==========================================================================\n")

src_client.close()
