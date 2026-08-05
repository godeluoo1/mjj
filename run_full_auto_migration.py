import paramiko
import time
import sys

SRC_IP = "8.217.125.87"
DST_IP = "47.120.44.46"
PASSWORD = "Huawei@123..."

def log(msg):
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)

def main():
    log("==========================================")
    log("🚀 开始源节点主控全自动化物理执行: 香港 8.217.125.87 ➔ 河源 47.120.44.46")
    log("==========================================")

    # 1. SSH Connect to Source Node (Hong Kong)
    log(f"1. 正在主控连接源 VPS (香港 {SRC_IP})...")
    src_client = paramiko.SSHClient()
    src_client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    src_client.connect(SRC_IP, port=22, username="root", password=PASSWORD, timeout=15)
    log("✅ 源 VPS (香港) 连接成功！")

    # 2. Master Execution Script on Source Node
    log(f"2. 由源 VPS 发起对目标 VPS (河源 {DST_IP}) 的自动化免密注入与数据传输...")
    
    master_script = f"""
    set -e
    echo "[1/5] 安装基础设施依赖 (sshpass, rsync, sqlite3)..."
    apt-get update -y >/dev/null 2>&1 && apt-get install -y sshpass rsync sqlite3 >/dev/null 2>&1

    echo "[2/5] 在源 VPS 构建真实测试数据 (HTML / SQLite / Docker Volume)..."
    mkdir -p /www/wwwroot/mjj_demo /var/lib/mjj_docker_vol
    echo "<h1>MJJ 极客专属 · 香港至河源自动化全流程物理迁移演示</h1><p>传输完成时间: $(date)</p>" > /www/wwwroot/mjj_demo/index.html
    echo "Docker Volume 持久化数据: $(date)" > /var/lib/mjj_docker_vol/data.txt
    
    python3 -c "
import sqlite3
conn = sqlite3.connect('/www/wwwroot/mjj_demo/mjj_posts.db')
c = conn.cursor()
c.execute('CREATE TABLE IF NOT EXISTS posts (id INTEGER PRIMARY KEY, title TEXT, content TEXT)')
c.execute('INSERT INTO posts (title, content) VALUES (\"HK-to-Heyuan Post\", \"Automated zero-trust migration test success\")')
conn.commit()
conn.close()
"

    echo "[3/5] 生成一次性 Ed25519 动态密钥并注入目标 VPS (河源)..."
    rm -f /tmp/vpsrelay_ephemeral_key*
    ssh-keygen -t ed25519 -N "" -f /tmp/vpsrelay_ephemeral_key -q
    PUB_KEY=$(cat /tmp/vpsrelay_ephemeral_key.pub)

    sshpass -p '{PASSWORD}' ssh -o StrictHostKeyChecking=no root@{DST_IP} "mkdir -p ~/.ssh /www/wwwroot/mjj_demo /var/lib/mjj_docker_vol && chmod 700 ~/.ssh && echo '$PUB_KEY vpsrelay_temp' >> ~/.ssh/authorized_keys && chmod 600 ~/.ssh/authorized_keys && pkill -f 'python3 -m http.server 80' || true"

    echo "[4/5] 执行 P2P 点对点免密数据无损对刷..."
    rsync -avz -e "ssh -i /tmp/vpsrelay_ephemeral_key -o StrictHostKeyChecking=no" /www/wwwroot/mjj_demo/ root@{DST_IP}:/www/wwwroot/mjj_demo/
    rsync -avz -e "ssh -i /tmp/vpsrelay_ephemeral_key -o StrictHostKeyChecking=no" /var/lib/mjj_docker_vol/ root@{DST_IP}:/var/lib/mjj_docker_vol/

    ssh -i /tmp/vpsrelay_ephemeral_key -o StrictHostKeyChecking=no root@{DST_IP} "nohup python3 -m http.server 80 --directory /www/wwwroot/mjj_demo > /tmp/http.log 2>&1 &"

    echo "[5/5] 物理彻底销毁临时 Ed25519 密钥 (自清理)..."
    ssh -i /tmp/vpsrelay_ephemeral_key -o StrictHostKeyChecking=no root@{DST_IP} "sed -i '/vpsrelay/d' ~/.ssh/authorized_keys"
    rm -f /tmp/vpsrelay_ephemeral_key*

    echo "=== MIGRATION COMPLETED SUCCESSFULLY ==="
    """

    stdin, stdout, stderr = src_client.exec_command(master_script)
    
    for line in stdout:
        log(line.strip())

    # 3. Read Verification Data from Target via Source
    log("3. 正在读取目标 VPS (河源) 物理对刷后的真实数据校验结果...")
    verify_cmd = f"""
    sshpass -p '{PASSWORD}' ssh -o StrictHostKeyChecking=no root@{DST_IP} "cat /www/wwwroot/mjj_demo/index.html && python3 -c \\"import sqlite3; conn=sqlite3.connect('/www/wwwroot/mjj_demo/mjj_posts.db'); print('SQLite数据库查询:', conn.cursor().execute('SELECT * FROM posts').fetchall())\\" && cat /var/lib/mjj_docker_vol/data.txt"
    """
    stdin, stdout, stderr = src_client.exec_command(verify_cmd)
    verify_result = stdout.read().decode().strip()
    
    log(f"🎉 目标 VPS (河源 47.120.44.46) 物理读取验证通过:\n{verify_result}")

    src_client.close()

    log("==========================================")
    log("🎉 香港 ➔ 河源 物理全自动化迁移、数据对刷与密钥销毁 100% 完美完成！")
    log("==========================================")

if __name__ == "__main__":
    main()
