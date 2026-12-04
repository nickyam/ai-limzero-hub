#!/usr/bin/env python3
"""资源生命周期共享判定（半自动退出机制的唯一口径）。

字段约定（data/resources.yaml）：
  status      active（默认，可省略）| expired（人工确认失效）
  expires_on  YYYY-MM-DD，可选；到期后自动对外隐藏，但数据仍留在主库
  expired_on / expired_reason  自动巡检标记 404/410 时写入的下架日期与原因

对外隐藏不等于删数据：主库保留记录，生成器产出的 resources_active.yaml
只含 active 条目；Hugo 模板、门户数据和链接巡检都读 active 口径。
"""
import datetime

STATUS_VALUES = {"active", "expired"}


def today():
    return datetime.date.today()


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


def inactive_reason(item: dict, now=None) -> str:
    """返回隐藏原因；空串表示 active。"""
    now = now or today()
    status = norm_status(item)
    if status == "expired":
        return "status=expired"
    if status not in ("active", ""):
        return f"status={status}"  # 非法值：validate.py 拦，生成侧按隐藏处理
    exp = expires_on(item)
    if exp and exp < now:
        return f"expires_on={exp.isoformat()}"
    return ""


def is_active(item: dict, now=None) -> bool:
    return not inactive_reason(item, now)
