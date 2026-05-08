from __future__ import annotations

from pathlib import Path
import re


UNKNOWN = "未明确"


def extract_competition_metadata(text: str, filename: str) -> dict[str, str]:
    """从竞赛通知中提炼核心字段。

    本地版本采用规则抽取，保证可解释、低成本；后续可替换为结构化 LLM/API 抽取。
    """
    compact_text = re.sub(r"\s+", " ", text)
    first_lines = [line.strip() for line in text.splitlines()[:30] if line.strip()]

    return {
        "competition_name": _extract_competition_name(first_lines, filename),
        "applicable_major": _extract_by_keywords(compact_text, ["专业", "学院", "学科"], max_len=120),
        "grade_limit": _extract_by_keywords(compact_text, ["年级", "本科", "研究生", "高职", "专科"], max_len=120),
        "competition_type": _extract_competition_type(compact_text),
        "publish_date": _extract_publish_date(compact_text),
        "registration_deadline": _extract_deadline(compact_text),
        "organizer": _extract_organizer(compact_text),
        "official_website": _extract_website(compact_text),
        "filename": filename,
    }


def _extract_competition_name(first_lines: list[str], filename: str) -> str:
    filename_name = _competition_name_from_filename(filename)
    if any(keyword in filename_name for keyword in ("竞赛", "大赛", "比赛", "挑战赛", "专项赛")):
        return filename_name

    candidates: list[str] = []
    for line in first_lines:
        if any(keyword in line for keyword in ("竞赛", "大赛", "比赛", "挑战赛", "创新创业")):
            candidates.append(_trim_noise(line, 80))

    if not candidates:
        return filename_name

    specific_candidates = [
        candidate
        for candidate in candidates
        if len(candidate) <= 50 and not any(generic in candidate for generic in ("通知", "方案", "办法", "章程"))
        and not any(noise in candidate for noise in ("时间如下", "报名", "截止", "要求", "目的", "如下", "组委会", "成员"))
    ]
    return (specific_candidates or [filename_name] or candidates)[0]


def _extract_competition_type(text: str) -> str:
    type_keywords = {
        "创新创业类": ["创新创业", "互联网+", "挑战杯"],
        "学科竞赛类": ["学科竞赛", "数学建模", "程序设计", "电子设计"],
        "技能实践类": ["技能", "实践", "实训"],
        "文体艺术类": ["艺术", "设计", "文化", "体育"],
    }
    for type_name, keywords in type_keywords.items():
        if any(keyword in text for keyword in keywords):
            return type_name
    return UNKNOWN


def _extract_deadline(text: str) -> str:
    date_pattern = r"20\d{2}\s*年\s*\d{1,2}\s*月\s*\d{1,2}\s*日|20\d{2}[-./]\d{1,2}[-./]\d{1,2}"
    registration_range_pattern = rf"报名.{{0,30}}?({date_pattern})\s*[-—至到]\s*(\d{{1,2}}\s*月\s*\d{{1,2}}\s*日|{date_pattern})"
    range_match = re.search(registration_range_pattern, text)
    if range_match:
        start_date = re.sub(r"\s+", "", range_match.group(1))
        end_date = re.sub(r"\s+", "", range_match.group(2))
        if not end_date.startswith("20"):
            year_match = re.match(r"(20\d{2})年", start_date)
            if year_match:
                end_date = f"{year_match.group(1)}年{end_date}"
        return end_date

    keyword_window_pattern = rf"(报名|截止|提交|申报|参赛).{{0,40}}({date_pattern})"
    match = re.search(keyword_window_pattern, text)
    if match:
        return re.sub(r"\s+", "", match.group(2))

    dates = re.findall(date_pattern, text)
    return re.sub(r"\s+", "", dates[0]) if dates else UNKNOWN


def _extract_publish_date(text: str) -> str:
    date_pattern = r"20\d{2}\s*年\s*\d{1,2}\s*月\s*\d{1,2}\s*日|20\d{2}[-./]\d{1,2}[-./]\d{1,2}"
    patterns = [
        rf"(发布时间|发布日期|发文日期|通知时间).{{0,20}}({date_pattern})",
        rf"(发布平台|信息发布平台|发布网站).{{0,60}}({date_pattern})",
        rf"({date_pattern}).{{0,20}}(发布|印发)",
    ]
    for pattern in patterns:
        match = re.search(pattern, text)
        if match:
            date = next((group for group in match.groups() if group and re.search(r"20\d{2}", group)), "")
            return re.sub(r"\s+", "", date) if date else UNKNOWN
    return UNKNOWN


def _extract_organizer(text: str) -> str:
    match = re.search(r"(主办单位|组织单位|承办单位|指导单位)[:：]\s*([^。；;]{2,80})", text)
    if match:
        value = re.split(r"(报名|参赛|竞赛|比赛|时间|要求|官网|网址)", match.group(2))[0]
        return _trim_noise(value, 80)

    known_organizers = [
        "中国少年儿童发展服务中心",
        "广东泰迪智能科技股份有限公司",
        "全国大学生数学建模竞赛组织委员会",
        "中国人工智能学会",
        "中国自动化学会",
        "中国计算机学会",
    ]
    for organizer in known_organizers:
        if organizer in text:
            return organizer

    platform_match = re.search(r"([\u4e00-\u9fff]{4,30}(中心|委员会|协会|学会|学院|学校|集团|公司)).{0,20}(网站|微信公众号|发布)", text)
    if platform_match:
        return _trim_noise(platform_match.group(1), 80)
    return UNKNOWN


def _extract_website(text: str) -> str:
    match = re.search(r"https?://[A-Za-z0-9./?&_%#=\-]+", text)
    if match:
        return match.group(0).rstrip("。；;，,")
    keyword_match = re.search(r"(官网|网址|网站)[:：]?\s*([A-Za-z0-9.-]+\.[A-Za-z]{2,}[A-Za-z0-9./?&_%#=\-]*)", text)
    if keyword_match:
        return keyword_match.group(2).rstrip("。；;，,")
    return UNKNOWN


def _extract_by_keywords(text: str, keywords: list[str], max_len: int) -> str:
    for keyword in keywords:
        match = re.search(rf"(.{{0,20}}{keyword}.{{0,{max_len}}})", text)
        if match:
            return _trim_noise(match.group(1), max_len)
    return UNKNOWN


def _trim_noise(value: str, max_len: int) -> str:
    value = re.sub(r"\s+", " ", value).strip(" ：:，,。;；")
    return value[:max_len] if value else UNKNOWN


def _competition_name_from_filename(filename: str) -> str:
    stem = Path(filename).stem
    stem = re.sub(r"^\d+[_、.\-\s]*", "", stem)
    stem = re.sub(r"竞赛通知$", "", stem)
    return stem or Path(filename).stem
