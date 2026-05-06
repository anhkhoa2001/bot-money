from __future__ import annotations

import re
from collections import OrderedDict

CATEGORY_KEYWORDS: OrderedDict[str, list[str]] = OrderedDict([
    ("AI & Công nghệ", [
        "claude", "chatgpt", "gpt", "opencode", "cursor", "copilot",
        "capcut", "canva", "figma", "notion", "spotify premium",
        "yt premium", "youtube premium", "icloud", "github", "vercel",
        "netlify", "aws", "vps", "domain", "hosting", "server",
        "api", "subscription", "gói", "premium", "pro", "ai other"
    ]),
    ("Ăn uống", [
        "cafe", "coffee", "phở", "cơm", "bún", "nem", "thịt", "rau",
        "trứng", "bánh", "nước", "ăn", "bia", "rượu", "gà", "pizza",
        "burger", "sushi", "cháo", "mì", "hub", "hủ tiếu",
    ]),
    ("Di chuyển", [
        "xăng", "grab", "bike", "taxi", "xe", "đi lại", "công tác",
        "bus", "tàu", "máy bay", "uber", "gojek", "be",
    ]),
    ("Mua sắm", [
        "shop", "mua", "quần áo", "giày", "túi", "điện thoại", "laptop",
        "gadget", "amazon", "shopee", "lazada",
    ]),
    ("Giải trí", [
        "game", "phim", "nhạc", "net", "spotify", "netflix", "youtube", "movie",
    ]),
    ("Bills", [
        "điện", "nước", "wifi", "điện thoại", "gas", "bill", "tiền nhà",
    ]),
    ("Sức khỏe", [
        "thuốc", "bệnh viện", "bác sĩ", "khám", "yoga", "gym", "fitness",
    ]),
])

DEFAULT_CATEGORY = "Khác"

_KEYWORD_PATTERNS: dict[str, list[tuple[str, re.Pattern]]] = {}


def _build_patterns() -> None:
    for category, keywords in CATEGORY_KEYWORDS.items():
        _KEYWORD_PATTERNS[category] = []
        for keyword in keywords:
            kw_lower = keyword.lower()
            pattern = re.compile(rf"\b{re.escape(kw_lower)}\b", re.IGNORECASE)
            _KEYWORD_PATTERNS[category].append((kw_lower, pattern))


_build_patterns()


def categorize(description: str) -> str:
    if not description:
        return DEFAULT_CATEGORY

    for category, patterns in _KEYWORD_PATTERNS.items():
        for _, pattern in patterns:
            if pattern.search(description):
                return category

    return DEFAULT_CATEGORY