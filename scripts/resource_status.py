#!/usr/bin/env python3
"""资源生命周期共享判定（半自动退出机制的唯一口径）。

字段约定（data/resources.yaml）：
  status       active（默认，可省略）| expired（确认失效）
  expires_on   YYYY-MM-DD，可选；到期后自动对外隐藏，但数据仍留在主库
  expires_at   ISO 8601 时间，可选；精确到时分的限时窗口，如 2026-12-04T18:00:00Z
  expired_on / expired_reason  下架日期与原因（404/410 或 AI 复核高置信写入）

对外隐藏不等于删数据：主库保留记录，生成器产出的 resources_active.yaml
只含 active 条目；Hugo 模板、门户数据和链接巡检都读 active 口径。
"""
import datetime

STATUS_VALUES = {"active", "expired"}


def today():
    return datetime.date.today()


def now_utc():
    return datetime.datetime.now(datetime.timezone.utc)


def norm_status(item: dict) -> str:
    return str((item or {}).get("status") or "active").strip().lower()


def expires_on(item: dict):
    """返回 expires_on 的 date 对象；格式非法返回 None（validate.py 会报错）。"""
    raw = str((item or {}).get("expires_on") or "").strip()
    if not raw:
        return None
    try:
        return datetime.date.fromisoformat(raw[:10])
    except ValueError:
        return None


def expires_at(item: dict):
    """返回 expires_at 的 UTC datetime；格式非法返回 None（validate.py 会报错）。"""
    raw = str((item or {}).get("expires_at") or "").strip()
    if not raw:
        return None
    s = raw[:-1] + "+00:00" if raw.endswith(("Z", "z")) else raw
    try:
        dt = datetime.datetime.fromisoformat(s)
    except ValueError:
        return None
    if dt.tzinfo is None:
        # 数据文件统一按 UTC 书写；无时区时按 UTC 处理，避免本机时区漂移。
        dt = dt.replace(tzinfo=datetime.timezone.utc)
    return dt.astimezone(datetime.timezone.utc)


def _as_datetime(now) -> datetime.datetime:
    if now is None:
        return now_utc()
    if isinstance(now, datetime.datetime):
        return now if now.tzinfo else now.replace(tzinfo=datetime.timezone.utc)
    if isinstance(now, datetime.date):
        return datetime.datetime.combine(now, datetime.time.min, tzinfo=datetime.timezone.utc)
    raise TypeError("now 必须是 date/datetime/None")


def expiry_info(item: dict):
    """列出条目上的到期条件；每项含 kind/value/hidden/state。"""
    checks = []
    exp = expires_on(item)
    if exp:
        checks.append({
            "kind": "expires_on",
            "value": exp.isoformat(),
            "at": datetime.datetime.combine(exp, datetime.time.min, tzinfo=datetime.timezone.utc),
        })
    exp_at = expires_at(item)
    if exp_at:
        checks.append({"kind": "expires_at", "value": exp_at.isoformat(), "at": exp_at})

    result = []
    now_dt = now_utc()
    for c in checks:
        # expires_on 表示“这一天结束后失效”，所以当天仍显示；次日 00:00 UTC 起隐藏。
        hidden = now_dt >= c["at"] + datetime.timedelta(days=1) if c["kind"] == "expires_on" else now_dt >= c["at"]
        result.append({**c, "hidden": hidden})
    return result


def inactive_reason(item: dict, now=None) -> str:
    """返回隐藏原因；空串表示 active。"""
    now = now or today()
    status = norm_status(item)
    if status == "expired":
        return "status=expired"
    if status not in ("active", ""):
        return f"status={status}"  # 非法值：validate.py 拦，生成侧按隐藏处理

    now_dt = _as_datetime(now)
    exp = expires_on(item)
    if exp and now_dt.date() > exp:
        return f"expires_on={exp.isoformat()}"
    exp_at = expires_at(item)
    if exp_at and now_dt >= exp_at:
        return f"expires_at={exp_at.isoformat()}"
    return ""


def is_active(item: dict, now=None) -> bool:
    return not inactive_reason(item, now)
