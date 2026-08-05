# 🚀 MJJ 极客专属 · 无密码在线极速迁移平台 (VpsRelay)

> **Zero-Trust Ephemeral Key Architecture for VPS Migration**  
> 专为 **Hostloc / NodeSeek** 社区极客打造的无密码、零信任、点对点 Linux 极速在线迁移平台。

---

## 🌟 核心特性 (Features)

1. **🔑 零信任与免密码授权**
   - 动态生成一次性 `Ed25519` 临时密钥。网页端生成 Shell 引导命令，用完秒级在目标 VPS 上自动物理擦除 `authorized_keys`，无任何后门残留。

2. **🌐 三大网络模式自适应**
   - **公网 IP 模式**：两台具有独立 IP 的小鸡点对点 P2P 极速对刷。
   - **NAT 小鸡模式**：支持共享公网 IP 与自定义映射 SSH 端口。
   - **CF Tunnel 穿透模式 (无公网 IP / 家里云)**：家里云 NAS 或软路由无需公网 IP，单向出站管道穿透防火墙搬迁。

3. **🔥 整机全量无损迁移 (全迁移 · 智能剔除镜像垃圾)**
   - 全量对刷系统环境、配置文件、Web 源码与数据库。
   - **自动智能剔除 `/var/lib/docker/overlay2/` 镜像缓存**与系统垃圾，节省 80% 无用带宽，新小鸡满血复刻且盘体极净。

4. **🎯 模块化精确萃取 (脱离宝塔 / 1Panel)**
   - 打勾式单独提取 Docker Volume 挂载卷、特定 Web 站点源码与 MySQL/SQLite 数据库 Dump。

5. **🐳 Docker 容器智能扫描 (Auto-Discovery)**
   - 节点上报时自动检测源小鸡正在运行的容器列表，前端可打勾自选搬迁。

6. **📡 WebSocket 真实流式控制台 (xterm.js)**
   - 接入 WebSocket 协议（`ws://`），实时流式推送传输速度（MB/s）、进度百分比与终端 Logs。

---

## 🛠️ 快速启动 (Quick Start)

### 本地部署 / 线上部署

```bash
git clone https://github.com/godeluoo1/mjj.git
cd mjj

# 启动引擎 (默认端口 8654)
PORT=8654 node server.js
```

访问：`http://your-server-ip:8654/`

---

## 🛡️ 安全承诺 (Zero-Trust Guarantee)

- 本平台**绝不要求用户输入任何 Root 密码**。
- 传输过程采用 P2P 密钥直连，数据不经过中转第三方服务器。
- 传输结束后，引导脚本自动执行 `sed -i '/vpsrelay/d' ~/.ssh/authorized_keys` 擦除临时 Key。

---

## 📄 开源协议 (License)

[MIT License](LICENSE) © 2026 Designed for Hostloc & NodeSeek.
