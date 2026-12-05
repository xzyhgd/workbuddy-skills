#!/usr/bin/env python3
"""只读本地条件检查；不联网、不启动进程、不读取环境凭据、不写文件。"""

from __future__ import annotations

import argparse
import json
import os
import stat
import sys
from pathlib import Path

MIN_PYTHON = (3, 10)
MAX_PROBE_BYTES = 65536
REPARSE_ATTRIBUTE = 0x400
VALID_PROBE_STATUSES = {"ready", "missing", "unavailable", "unknown"}
ALLOWED_PROBE_KEYS = {"browser_session", "human_browser_session", "seller_api_readonly"}


def within(path: Path, root: Path) -> bool:
    try:
        path.relative_to(root)
        return True
    except ValueError:
        return False


def absolute_path(path: Path) -> Path:
    if ".." in path.parts:
        raise ValueError("parent_component_not_allowed")
    return path if path.is_absolute() else Path.cwd() / path


def no_link_components(path: Path) -> bool:
    """拒绝现存路径分量中的软链接、junction 和 Windows 重解析点。"""
    for component in (path, *path.parents):
        try:
            info = component.lstat()
        except FileNotFoundError:
            continue
        if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & REPARSE_ATTRIBUTE:
            return False
    return True


def allowed_path(path: Path, root: Path) -> bool:
    candidate = absolute_path(path)
    return (within(candidate, root) and no_link_components(candidate)
            and within(candidate.resolve(), root))


def unique_object(pairs: list[tuple[str, object]]) -> dict:
    value = {}
    for key, item in pairs:
        if key in value:
            raise ValueError("duplicate_key")
        value[key] = item
    return value


def load_probe(path: Path | None, root: Path) -> tuple[dict, str | None]:
    if path is None:
        return {}, None
    try:
        if not allowed_path(path, root) or not path.is_file():
            return {}, "probe_path_not_allowed"
        before = path.stat()
        if before.st_size > MAX_PROBE_BYTES:
            return {}, "probe_too_large"
        with path.open("rb") as stream:
            opened = os.fstat(stream.fileno())
            if (not stat.S_ISREG(opened.st_mode)
                    or getattr(opened, "st_file_attributes", 0) & REPARSE_ATTRIBUTE
                    or (before.st_dev, before.st_ino) != (opened.st_dev, opened.st_ino)):
                return {}, "probe_path_changed"
            raw = stream.read(MAX_PROBE_BYTES + 1)
        if len(raw) > MAX_PROBE_BYTES:
            return {}, "probe_too_large"
        if not allowed_path(path, root):
            return {}, "probe_path_changed"
        value = json.loads(raw.decode("utf-8-sig"), object_pairs_hook=unique_object)
    except (OSError, UnicodeError, ValueError, RuntimeError, RecursionError):
        return {}, "probe_invalid"
    if not isinstance(value, dict):
        return {}, "probe_not_object"
    if set(value) - ALLOWED_PROBE_KEYS:
        return {}, "probe_unexpected_fields"
    if any(not isinstance(item, str) or item not in VALID_PROBE_STATUSES for item in value.values()):
        return {}, "probe_invalid_status"
    if ("browser_session" in value and "human_browser_session" in value
            and value["browser_session"] != value["human_browser_session"]):
        return {}, "probe_conflicting_aliases"
    return value, None


def main() -> int:
    parser = argparse.ArgumentParser(description="只读检查 Ozon 产品研究本地环境")
    parser.add_argument("--probe-results", type=Path, help="项目内脱敏状态 JSON，只接受状态枚举。")
    parser.add_argument("--evidence-dir", type=Path, help="项目内已存在证据目录，不创建文件。")
    parser.add_argument("--workspace-root", type=Path, default=Path.cwd(),
                        help="用户确认的项目根，默认当前工作目录；不扫描其他目录。")
    args = parser.parse_args()
    try:
        raw_root = absolute_path(args.workspace_root)
        root_valid = no_link_components(raw_root)
        root = raw_root.resolve() if root_valid else Path.cwd()
        root_valid = root_valid and root.is_dir()
    except (OSError, ValueError, RuntimeError):
        root = Path.cwd()
        root_valid = False
    python_ok = sys.version_info[:2] >= MIN_PYTHON
    checks = [{"id": "python-runtime", "status": "ready" if python_ok else "missing",
               "detail": "Python " + ".".join(map(str, sys.version_info[:3])) + "，要求不低于 3.10。"}]
    probe, probe_error = load_probe(args.probe_results, root) if root_valid else ({}, "workspace_invalid")
    browser = probe.get("browser_session", probe.get("human_browser_session", "unknown"))
    seller = probe.get("seller_api_readonly", "unknown")
    checks.extend([
        {"id": "ozon-browser-session", "status": browser,
         "detail": "仅记录宿主脱敏状态，不代表本脚本已在线验证。"},
        {"id": "seller-api-readonly", "status": seller,
         "detail": "仅记录可选只读 API 状态，不读取或输出 Key。"},
    ])
    evidence = "unknown"
    if args.evidence_dir is not None:
        try:
            if not root_valid or not allowed_path(args.evidence_dir, root):
                evidence = "unavailable"
            elif not args.evidence_dir.is_dir():
                evidence = "missing"
            else:
                evidence = "ready" if os.access(args.evidence_dir, os.W_OK) else "unavailable"
        except (OSError, ValueError, RuntimeError):
            evidence = "unavailable"
    checks.append({"id": "evidence-directory", "status": evidence,
                   "detail": "仅检查允许目录的存在性与权限；Windows ACL 可能影响实际写入，不用试写证明。"})
    if not python_ok:
        overall = "needs_setup"
    elif not root_valid or any(item["status"] == "unavailable" for item in checks):
        overall = "unavailable"
    elif probe_error or any(item["status"] in {"missing", "unknown"} for item in checks):
        overall = "partial"
    else:
        overall = "ready"
    payload = {
        "status": overall,
        "checks": checks,
        "probe_error": probe_error,
        "capabilities": {
            "offline-analysis": "ready" if python_ok else "needs_setup",
            "platform-data-reading": browser,
            "seller-sku-reading": seller,
            "pdp-verification": browser,
            "evidence-persistence": evidence,
        },
        "credential_values_exposed": False,
        "network_requests_performed": False,
        "mutations_performed": False,
        "online_auth_verified": False,
        "next_step": {
            "ready": "进入已就绪功能；在线数据仍须正式只读流程核验。",
            "partial": "继续离线或已就绪功能，披露未知能力和证据缺口。",
            "needs_setup": "配置缺失必需运行时后重检。",
            "unavailable": "仅停止受影响功能，按降级矩阵处理；不绕过访问控制。",
        }[overall],
    }
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
