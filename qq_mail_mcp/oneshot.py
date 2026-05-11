"""一次性发信入口：docker compose run send-once — ..."""

from __future__ import annotations

import argparse
import os
import sys

from qq_mail_mcp.smtp_mail import load_env, normalize_addrs, send_mail_sync


def main() -> int:
    p = argparse.ArgumentParser(description="通过 MAIL_* 环境变量发一封 SMTP 邮件")
    p.add_argument("--to", required=True, help="收件人，逗号/分号分隔")
    p.add_argument("--subject", required=True)
    p.add_argument("--body", default="", help="纯文本正文")
    p.add_argument("--html-body", default="", dest="html_body", help="HTML 正文")
    p.add_argument("--cc", default="")
    p.add_argument("--bcc", default="")
    p.add_argument("--from-address", default="", dest="from_address")
    args = p.parse_args()

    load_env()
    mail_from = (args.from_address or os.environ.get("MAIL_USERNAME", "")).strip()
    if not os.environ.get("MAIL_HOST"):
        print("错误：未设置 MAIL_HOST", file=sys.stderr)
        return 1
    if not mail_from:
        print("错误：未设置发件人（MAIL_USERNAME 或 --from-address）", file=sys.stderr)
        return 1

    to_addrs = normalize_addrs(args.to)
    if not to_addrs:
        print("错误：to 不能为空", file=sys.stderr)
        return 1

    try:
        send_mail_sync(
            mail_from=mail_from,
            to_addrs=to_addrs,
            cc_addrs=normalize_addrs(args.cc),
            bcc_addrs=normalize_addrs(args.bcc),
            subject=args.subject.strip(),
            plain=args.body,
            html=args.html_body or None,
        )
    except Exception as exc:  # noqa: BLE001
        print(f"发送失败: {exc}", file=sys.stderr)
        return 1

    print("发送成功")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
