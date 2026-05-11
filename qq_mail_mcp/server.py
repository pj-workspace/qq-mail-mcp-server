"""stdio MCP server: send email via SMTP (QQ / 163 等)，读取 MAIL_* 环境变量."""

from __future__ import annotations

import asyncio
import logging
import os

from mcp.server import NotificationOptions, Server
from mcp.server.stdio import stdio_server
from mcp.types import CallToolResult, TextContent, Tool

from qq_mail_mcp.smtp_mail import load_env, normalize_addrs, send_mail_sync

LOGGER = logging.getLogger("qq_mail_mcp")

server = Server(
    name="qq-mail-mcp",
    version="0.1.0",
    instructions=(
        "通过环境变量 MAIL_* 配置 SMTP（如 QQ 邮箱授权码）发送邮件；工具 send_mail。"
        "发件人默认 MAIL_USERNAME；正文需 body 与/或 html_body。"
    ),
)


@server.list_tools()
async def list_tools() -> list[Tool]:
    return [
        Tool(
            name="send_mail",
            description=(
                "通过环境变量（及项目根 .env）中的 MAIL_HOST / MAIL_PORT / MAIL_USERNAME / MAIL_CODE "
                "经 SMTP 发送邮件（QQ 邮箱使用授权码）。"
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "to": {
                        "type": "string",
                        "description": "收件人邮箱，多个用英文逗号或分号分隔",
                    },
                    "subject": {"type": "string", "description": "邮件主题"},
                    "body": {
                        "type": "string",
                        "description": "纯文本正文（可与 html_body 二选一或同时提供 multipart）",
                    },
                    "html_body": {
                        "type": "string",
                        "description": "可选 HTML 正文",
                    },
                    "cc": {
                        "type": "string",
                        "description": "抄送，多个地址用逗号或分号分隔",
                    },
                    "bcc": {
                        "type": "string",
                        "description": "密送，多个地址用逗号或分号分隔",
                    },
                    "from_address": {
                        "type": "string",
                        "description": "发件人地址，默认与 MAIL_USERNAME 相同",
                    },
                },
                "required": ["to", "subject"],
            },
        )
    ]


@server.call_tool()
async def call_tool(name: str, arguments: dict | None) -> CallToolResult | list[TextContent]:
    if name != "send_mail":
        return CallToolResult(
            content=[TextContent(type="text", text=f"未知工具: {name}")],
            isError=True,
        )

    args = arguments or {}
    to_raw = str(args.get("to", "")).strip()
    subject = str(args.get("subject", "")).strip()
    body = args.get("body")
    if body is not None:
        body = str(body)
    html_body = args.get("html_body")
    if html_body is not None:
        html_body = str(html_body)
    cc_raw = str(args.get("cc", "") or "").strip()
    bcc_raw = str(args.get("bcc", "") or "").strip()
    from_override = str(args.get("from_address", "") or "").strip()

    try:
        load_env()
        mail_from = from_override or os.environ.get("MAIL_USERNAME", "").strip()
        if not os.environ.get("MAIL_HOST"):
            raise ValueError("未设置 MAIL_HOST")
        if not mail_from:
            raise ValueError("未设置发件人：请配置 MAIL_USERNAME 或传入 from_address")

        to_addrs = normalize_addrs(to_raw)
        if not to_addrs:
            raise ValueError("to 不能为空")
        if not subject:
            raise ValueError("subject 不能为空")

        cc_addrs = normalize_addrs(cc_raw)
        bcc_addrs = normalize_addrs(bcc_raw)

        await asyncio.to_thread(
            send_mail_sync,
            mail_from=mail_from,
            to_addrs=to_addrs,
            cc_addrs=cc_addrs,
            bcc_addrs=bcc_addrs,
            subject=subject,
            plain=body,
            html=html_body,
        )
        n = len(to_addrs) + len(cc_addrs) + len(bcc_addrs)
        ok = (
            f"已发送邮件：主题「{subject}」，收件 {len(to_addrs)}，"
            f"抄送 {len(cc_addrs)}，密送 {len(bcc_addrs)}（共 {n} 个投递地址）。"
        )
        return CallToolResult(
            content=[TextContent(type="text", text=ok)],
            structuredContent={"ok": True, "recipients_total": n},
        )
    except Exception as exc:  # noqa: BLE001 — 向 MCP 客户端返回可读错误
        LOGGER.exception("send_mail failed")
        return CallToolResult(
            content=[TextContent(type="text", text=str(exc))],
            isError=True,
        )


async def main() -> None:
    logging.basicConfig(level=logging.WARNING)
    async with stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream,
            write_stream,
            server.create_initialization_options(notification_options=NotificationOptions()),
            raise_exceptions=False,
        )


def run_sync() -> None:
    asyncio.run(main())


if __name__ == "__main__":
    run_sync()
