# qq-mail-mcp

A **stdio MCP server** that sends email over **SMTP** using `MAIL_*` environment variables. It targets **QQ Mail** (`smtp.qq.com` + app password) and works with any compatible provider (e.g. NetEase 163).

LLM clients that cannot talk SMTP directly can call the **`send_mail`** tool instead.

**Languages:** [中文说明](README.zh-CN.md)

## Features

- **send_mail**: recipients (`to`), subject, optional plain **`body`** and/or **`html_body`**, optional **cc** / **bcc**, optional **`from_address`** override
- Credentials from **`.env`** (loaded from the project root) or the process environment
- **QQ Mail**: use an [SMTP authorization code](https://wx.mail.qq.com/list/readtemplate?name=app_intro.html#/!) as `MAIL_CODE`, not your QQ password
- **`MAIL_PASSWORD`**: accepted as an alias for `MAIL_CODE`
- **Port 465**: SMTP_SSL; other ports: STARTTLS (see `smtp_mail.py`)

## Install

```bash
git clone <your-repo-url> qq-mail-mcp-server
cd qq-mail-mcp-server
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e .
```

Entry points: `qq-mail-mcp` or `python -m qq_mail_mcp`.

## Configuration

1. Copy **`.env.example`** to **`.env`** and set at least:

   | Variable | Description |
   |----------|-------------|
   | `MAIL_HOST` | e.g. `smtp.qq.com` |
   | `MAIL_PORT` | e.g. `465` |
   | `MAIL_USERNAME` | Full mailbox address (sender default) |
   | `MAIL_CODE` or `MAIL_PASSWORD` | SMTP / authorization code |

2. **Never commit `.env`** (it is gitignored).

## MCP client (stdio)

Use your client’s MCP config with `command`, `cwd`, and optional `env`. Replace paths with your checkout.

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

Restart the host application after changing MCP settings.

## Docker

Copy the example compose file (the repo does **not** track `docker-compose.yml` so local overrides stay private):

```bash
cp docker-compose.example.yml docker-compose.yml
```

Build and run the stdio server (typical for MCP: attach stdin/out; for Compose use **`run`** with **`-i`**, not long-lived `up` unless you know you need it):

```bash
docker compose build
docker compose run --rm -it qq-mail-mcp
```

The `send-once` profile runs a one-off test send; **edit the recipient in your `docker-compose.yml`** (or override `command`) before running:

```bash
docker compose --profile send run --rm send-once
```

## CLI: one-shot send

```bash
python -m qq_mail_mcp.oneshot --to "a@example.com,b@example.com" --subject "Hi" --body "Plain text"
```

## Before you push to a public repo

- Do not commit **`.env`** or real SMTP passwords.
- The repo ships **`docker-compose.example.yml`** only; **`docker-compose.yml` is gitignored**. If you ever committed a local compose file before, run `git rm --cached docker-compose.yml` once, then keep using your private copy locally.
- Run **`git diff`** and **`git status`** before publishing.

## Community & author

Feedback and discussion: **https://pjlab.top**

## License

This project is licensed under the **MIT License** — see the [LICENSE](LICENSE) file.
