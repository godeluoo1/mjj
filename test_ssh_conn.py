import paramiko
import sys

def test_ssh(ip, port, user, password):
    print(f"Testing SSH connection to {ip}:{port} with user {user}...")
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    try:
        client.connect(ip, port=port, username=user, password=password, timeout=10)
        stdin, stdout, stderr = client.exec_command('uname -a && cat /etc/os-release | grep PRETTY_NAME')
        output = stdout.read().decode('utf-8').strip()
        print(f"✅ Success connecting to {ip}!\nOS Info: {output}\n")
        client.close()
        return True
    except Exception as e:
        print(f"❌ Failed connecting to {ip}: {e}")
        client.close()
        return False

passwords = ["Huawei@123...", "Huawei@123"]
src_ip = "8.217.125.87"
dst_ip = "47.120.44.46"

print("--- Checking Source VPS ---")
for pw in passwords:
    if test_ssh(src_ip, 22, "root", pw):
        print(f"Source VPS password confirmed: '{pw}'")
        break

print("\n--- Checking Target VPS ---")
for pw in passwords:
    if test_ssh(dst_ip, 22, "root", pw):
        print(f"Target VPS password confirmed: '{pw}'")
        break
