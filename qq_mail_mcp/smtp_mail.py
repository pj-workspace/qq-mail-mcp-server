"""SMTP 发信（QQ 等），供 MCP 与 CLI 复用。"""

from __future__ import annotations

import os
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from pathlib import Path

from dotenv import load_dotenv


def load_env() -> None:
    repo = Path(__file__).resolve().parent.parent
    env_path = repo / ".env"
    if env_path.is_file():
        load_dotenv(env_path)
    load_dotenv(override=False)


def smtp_password() -> str | None:
    return os.environ.get("MAIL_CODE") or os.environ.get("MAIL_PASSWORD")


def normalize_addrs(raw: str) -> list[str]:
    parts = []
    for x in raw.replace(";", ",").split(","):
        x = x.strip()
        if x:
            parts.append(x)
    return parts


def send_mail_sync(
    *,
    mail_from: str,
    to_addrs: list[str],
    cc_addrs: list[str],
    bcc_addrs: list[str],
    subject: str,
    plain: str | None,
    html: str | None,
) -> None:
    host = os.environ["MAIL_HOST"]
    port = int(os.environ.get("MAIL_PORT", "465"))
    user = os.environ["MAIL_USERNAME"]
    password = smtp_password()
    if not password:
        raise ValueError("缺少 SMTP 密码：请设置 MAIL_CODE（QQ 授权码）或 MAIL_PASSWORD")

    plain = plain or ""
    html = html or ""
    if not plain.strip() and not html.strip():
        raise ValueError("body 与 html_body 至少需要填写一个且有内容")

    if html.strip() and plain.strip():
        msg = MIMEMultipart("alternative")
        msg.attach(MIMEText(plain, "plain", "utf-8"))
        msg.attach(MIMEText(html, "html", "utf-8"))
    elif html.strip():
        msg = MIMEText(html, "html", "utf-8")
    else:
        msg = MIMEText(plain, "plain", "utf-8")

    msg["Subject"] = subject
    msg["From"] = mail_from
    msg["To"] = ", ".join(to_addrs)
    if cc_addrs:
        msg["Cc"] = ", ".join(cc_addrs)

    recipients = list(dict.fromkeys([*to_addrs, *cc_addrs, *bcc_addrs]))

    if port == 465:
        with smtplib.SMTP_SSL(host, port, timeout=60) as smtp:
            smtp.login(user, password)
            smtp.sendmail(mail_from, recipients, msg.as_string())
    else:
        with smtplib.SMTP(host, port, timeout=60) as smtp:
            smtp.starttls()
            smtp.login(user, password)
            smtp.sendmail(mail_from, recipients, msg.as_string())
