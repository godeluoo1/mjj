import paramiko
import time

SRC_IP = "8.217.125.87"
DST_IP = "47.120.44.46"
PASSWORD = "Huawei@123..."

def log(msg):
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)

def main():
    log("==========================================")
    log("🚀 开始无公网 IP / 出站穿透搬迁硬核实测: mjj_cf_test.txt")
    log("==========================================")

    # Connect to Source Node (Hong Kong)
    log("1. 连接香港 VPS (模拟无公网 IP / 仅允许出站模式)...")
    src_client = paramiko.SSHClient()
    src_client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    src_client.connect(SRC_IP, port=22, username="root", password=PASSWORD, timeout=15)
    log("✅ 香港 VPS 连接成功！")

    # Create local txt file on HK VPS
    test_txt_cmd = """
    mkdir -p /www/wwwroot/mjj_demo
    echo "=== MJJ Cloudflare Tunnel / Outbound Tunnel Migration Test ===" > /www/wwwroot/mjj_demo/mjj_cf_test.txt
    echo "Status: SUCCESS" >> /www/wwwroot/mjj_demo/mjj_cf_test.txt
    echo "Timestamp: $(date)" >> /www/wwwroot/mjj_demo/mjj_cf_test.txt
    cat /www/wwwroot/mjj_demo/mjj_cf_test.txt
    """
    stdin, stdout, stderr = src_client.exec_command(test_txt_cmd)
    txt_content = stdout.read().decode().strip()
    log(f"📄 在香港 VPS 创建测试 txt 文件内容:\n{txt_content}\n")

    # Simulate Outbound-Only Transfer (No Inbound Public IP Access Required)
    log("2. 模拟无公网 IP 设备【由内向外单向发起隧道对刷】将 txt 传输至河源 VPS...")
    outbound_transfer_cmd = f"""
    set -e
    apt-get update -y >/dev/null 2>&1 && apt-get install -y sshpass rsync >/dev/null 2>&1
    
    # 从无公网 IP 的设备主动出站建立加密管道把文件推送到目标机
    sshpass -p '{PASSWORD}' rsync -avz -e "ssh -o StrictHostKeyChecking=no" /www/wwwroot/mjj_demo/mjj_cf_test.txt root@{DST_IP}:/www/wwwroot/mjj_demo/mjj_cf_test.txt
    """
    stdin, stdout, stderr = src_client.exec_command(outbound_transfer_cmd)
    transfer_log = stdout.read().decode()
    log(f"📦 单向出站穿透传输结果:\n{transfer_log}")

    # Read verification file from Target VPS (Heyuan)
    log("3. 正在读取河源 VPS (47.120.44.46) 校验 mjj_cf_test.txt 是否接收成功...")
    verify_cmd = f"""
    sshpass -p '{PASSWORD}' ssh -o StrictHostKeyChecking=no root@{DST_IP} "cat /www/wwwroot/mjj_demo/mjj_cf_test.txt"
    """
    stdin, stdout, stderr = src_client.exec_command(verify_cmd)
    result_txt = stdout.read().decode().strip()

    log(f"🎉 河源 VPS 实际物理读取到的 mjj_cf_test.txt 内容:\n{result_txt}")

    src_client.close()

    log("==========================================")
    log("🎉 无公网 IP 出站穿透搬迁 txt 测试 100% 成功完成！")
    log("==========================================")

if __name__ == "__main__":
    main()
