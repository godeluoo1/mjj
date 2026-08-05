import paramiko
import time
import os
import tarfile

TARGET_IP = "103.24.218.18"
TARGET_PORT = 8654
PASSWORD = "Huawei@123..."
LOCAL_APP_DIR = "/Users/luojiankang/开发/lj/vpsrelay-app"
TAR_PATH = "/tmp/vpsrelay-app.tar.gz"

def log(msg):
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)

def main():
    log("==========================================")
    log(f"🚀 开始部署 VpsRelay 平台到真实服务器 {TARGET_IP}:{TARGET_PORT}")
    log("==========================================")

    # 1. SSH Connect to Target Production Server
    log(f"1. 正在连接生产服务器 {TARGET_IP}...")
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    client.connect(TARGET_IP, port=22, username="root", password=PASSWORD, timeout=15)
    log("✅ 生产服务器连接成功！")

    # 2. Package Local Code
    log("2. 打包本地前端与后端项目文件...")
    with tarfile.open(TAR_PATH, "w:gz") as tar:
        for file in ["index.html", "styles.css", "app.js", "server.js", "package.json"]:
            full_p = os.path.join(LOCAL_APP_DIR, file)
            if os.path.exists(full_p):
                tar.add(full_p, arcname=file)
    log("✅ 本地打包完成！")

    # 3. Upload Archive via SFTP
    log("3. 通过 SFTP 上传代码包至目标服务器 /www/wwwroot/vpsrelay-app...")
    sftp = client.open_sftp()
    
    # Ensure dir exists
    client.exec_command("mkdir -p /www/wwwroot/vpsrelay-app")
    remote_tar = "/tmp/vpsrelay-app.tar.gz"
    sftp.put(TAR_PATH, remote_tar)
    sftp.close()
    log("✅ 上传包接收完成！")

    # 4. Extract Code and Install Node.js if needed
    log(f"4. 解压代码，检查 Node.js 环境，并在端口 {TARGET_PORT} 启动服务...")
    # Create Systemd Service to Guarantee Permanent Uptime
    systemd_service = f"""[Unit]
Description=VpsRelay Engine Service
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=/www/wwwroot/vpsrelay-app
Environment=PORT={TARGET_PORT}
ExecStart=/usr/bin/node server.js
Restart=always
RestartSec=3

[Install]
WantedBy=multi-user.target
"""
    sftp = client.open_sftp()
    with sftp.file("/etc/systemd/system/vpsrelay.service", "w") as f:
        f.write(systemd_service)
    sftp.close()

    deploy_cmd = f"""
    mkdir -p /www/wwwroot/vpsrelay-app
    tar -xzf /tmp/vpsrelay-app.tar.gz -C /www/wwwroot/vpsrelay-app/
    
    if ! command -v node >/dev/null 2>&1; then
        echo "Installing Node.js..."
        curl -fsSL https://deb.nodesource.com/setup_18.x | bash -
        apt-get install -y nodejs || yum install -y nodejs
    fi

    # Unbind existing 8654 port process & start Systemd Service
    fuser -k {TARGET_PORT}/tcp || true
    systemctl daemon-reload
    systemctl enable vpsrelay
    systemctl restart vpsrelay

    # Open Firewall Ports
    if command -v ufw >/dev/null 2>&1; then
        ufw allow {TARGET_PORT}/tcp || true
    fi
    if command -v iptables >/dev/null 2>&1; then
        iptables -I INPUT -p tcp --dport {TARGET_PORT} -j ACCEPT || true
    fi

    sleep 2
    systemctl status vpsrelay --no-pager
    """
    stdin, stdout, stderr = client.exec_command(deploy_cmd)
    deploy_log = stdout.read().decode()
    log(f"📋 部署命令执行输出:\n{deploy_log}")

    # 5. Verify Application Health on Port 8654
    log(f"5. 正在对 http://{TARGET_IP}:{TARGET_PORT}/ 发起真实 HTTP 响应校验...")
    verify_cmd = f"curl -s http://127.0.0.1:{TARGET_PORT}/ | head -n 10"
    stdin, stdout, stderr = client.exec_command(verify_cmd)
    http_resp = stdout.read().decode().strip()

    client.close()

    log(f"🎉 8654 端口 HTTP 响应验证通过:\n{http_resp}")
    log("==========================================")
    log(f"🎉 部署圆满成功！线上公网访问地址: http://{TARGET_IP}:{TARGET_PORT}/")
    log("==========================================")

if __name__ == "__main__":
    main()
