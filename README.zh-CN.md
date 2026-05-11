# qq-mail-mcp

基于 **Model Context Protocol（stdio）** 的邮件发送服务：通过 **`MAIL_*`** 环境变量连接 **SMTP**，默认适配 **QQ 邮箱**（`smtp.qq.com` + 授权码），也可用于其他兼容 SMTP 的服务（如 163）。

不便直接调用 SMTP 的对话模型或 Agent，可通过 MCP 工具 **`send_mail`** 代发邮件。

**English:** [README.md](README.md)

## 功能

- **send_mail**：指定收件人 `to`、主题 `subject`；可选纯文本 `body`、HTML `html_body`；可选抄送 `cc`、密送 `bcc`；可用 `from_address` 覆盖发件人
- 从项目根目录 **`.env`**（若存在）及进程环境变量加载配置
- **QQ 邮箱**：`MAIL_CODE` 填写 **SMTP 授权码**（非 QQ 登录密码）
- 也可用 **`MAIL_PASSWORD`** 作为 `MAIL_CODE` 的别名
- **465 端口**：走 `SMTP_SSL`；其他端口走 `STARTTLS`（见 `qq_mail_mcp/smtp_mail.py`）

## 安装

```bash
git clone <你的仓库地址> qq-mail-mcp-server
cd qq-mail-mcp-server
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e .
```

入口：`qq-mail-mcp` 或 `python -m qq_mail_mcp`。

## 配置

1. 复制 **`.env.example`** 为 **`.env`**，至少填写：

   | 变量 | 说明 |
   |------|------|
   | `MAIL_HOST` | 如 `smtp.qq.com` |
   | `MAIL_PORT` | 如 `465` |
   | `MAIL_USERNAME` | 完整邮箱地址（默认作发件人） |
   | `MAIL_CODE` 或 `MAIL_PASSWORD` | SMTP 授权码 / 密码 |

2. **切勿将 `.env` 提交到 Git**（已在 `.gitignore` 中）。

## 接入 MCP 客户端（stdio）

任意支持 **stdio MCP** 的客户端：配置 **启动命令**、`cwd`、可选 `env`，路径改为本机克隆目录。

```json
{
  "mcpServers": {
    "qq-mail-mcp": {
      "command": "/path/to/qq-mail-mcp-server/.venv/bin/python",
      "args": ["-m", "qq_mail_mcp"],
      "cwd": "/path/to/qq-mail-mcp-server",
      "env": {
        "PATH": "/path/to/qq-mail-mcp-server/.venv/bin:/usr/bin:/bin"
      }
    }
  }
}
```

修改配置后一般需要**重启宿主应用**。

## Docker

仓库提供 **`docker-compose.example.yml`**。复制为自用文件（默认 **`docker-compose.yml` 不入库**，避免个人收件人等被提交）：

```bash
cp docker-compose.example.yml docker-compose.yml
```

构建并运行 stdio 服务（MCP 需标准输入输出；Compose 请用 **`docker compose run`** 并加 **`-i`**）：

```bash
docker compose build
docker compose run --rm -it qq-mail-mcp
```

`send-once` 用于**一次性试发**：在 **`docker-compose.yml`** 中把收件人改成你的测试邮箱后执行：

```bash
docker compose --profile send run --rm send-once
```

## 命令行单次发信

```bash
python -m qq_mail_mcp.oneshot --to "a@example.com,b@example.com" --subject "测试" --body "正文"
```

## 开源前自检

- 勿提交 **`.env`** 或真实 SMTP 授权码。
- 仓库仅保留 **`docker-compose.example.yml`**；**`docker-compose.yml` 已加入 `.gitignore`**。若历史提交里曾包含 `docker-compose.yml`，可执行一次 `git rm --cached docker-compose.yml`，之后仅在本机保留私有配置。
- 推送前使用 **`git status`**、**`git diff`** 复核。

## 交流与作者

使用问题与反馈：**https://pjlab.top**

## 开源许可

本项目以 **MIT License** 开源，详见仓库根目录 [LICENSE](LICENSE) 文件。
