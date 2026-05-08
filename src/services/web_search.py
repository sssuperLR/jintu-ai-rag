from __future__ import annotations

from dataclasses import dataclass
from html import unescape
import re
from urllib.parse import quote_plus, urlparse, parse_qs, unquote

import requests

from src.config import AppConfig


@dataclass(frozen=True)
class WebSearchResult:
    title: str
    url: str
    snippet: str


def search_web(query: str, max_results: int = 5) -> list[WebSearchResult]:
    """轻量联网搜索：无 API Key 时使用公开搜索结果页，失败时自动换源。"""
    clean_query = query.strip()
    if not clean_query:
        return []

    search_query = _build_search_query(clean_query)
    for engine in (_search_duckduckgo, _search_bing):
        try:
            results = engine(search_query, max_results * 3)
        except requests.RequestException:
            continue
        filtered_results = _filter_relevant_results(clean_query, results)
        if filtered_results:
            return filtered_results[:max_results]
    return []


def answer_with_web_search(question: str, config: AppConfig, max_results: int = 5) -> tuple[str, list[WebSearchResult]]:
    """让支持联网搜索的模型自行搜索并生成补充回答。"""
    del max_results
    if not config.use_llm_api or not config.llm_api_key:
        return "【联网搜索补充】当前未启用大模型 API，无法使用模型联网搜索。", []

    try:
        return _call_llm_with_native_search(question, config), []
    except Exception:
        return "【联网搜索补充】当前模型联网搜索暂时不可用，请稍后再试。", []


def _search_duckduckgo(query: str, max_results: int) -> list[WebSearchResult]:
    endpoint = f"https://duckduckgo.com/html/?q={quote_plus(query)}"
    session = requests.Session()
    session.trust_env = False
    response = session.get(
        endpoint,
        headers={
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
            )
        },
        timeout=12,
    )
    response.raise_for_status()
    return _parse_duckduckgo_html(response.text, max_results)


def _search_bing(query: str, max_results: int) -> list[WebSearchResult]:
    endpoint = f"https://www.bing.com/search?q={quote_plus(query)}"
    session = requests.Session()
    session.trust_env = False
    response = session.get(
        endpoint,
        headers={
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
            )
        },
        timeout=12,
    )
    response.raise_for_status()
    return _parse_bing_html(response.text, max_results)


def format_web_search_answer(results: list[WebSearchResult]) -> str:
    if not results:
        return "\n\n【联网搜索补充】未检索到可用的公开网页结果。"

    lines = ["", "【联网搜索补充】以下内容来自公开网页搜索，仅作为知识库外补充参考："]
    for index, result in enumerate(results, start=1):
        snippet = f" - {result.snippet}" if result.snippet else ""
        lines.append(f"{index}. {result.title}{snippet}\n   {result.url}")
    return "\n".join(lines)


def web_results_to_references(results: list[WebSearchResult]) -> list[dict[str, str]]:
    references: list[dict[str, str]] = []
    for result in results:
        references.append(
            {
                "filename": f"联网搜索：{result.title}",
                "excerpt": f"{result.snippet}\n\n链接：{result.url}",
            }
        )
    return references


def _call_llm_for_web_answer(question: str, results: list[WebSearchResult], config: AppConfig) -> str:
    endpoint = config.llm_api_base.rstrip("/") + "/chat/completions"
    context = _format_web_context(results)
    payload = {
        "model": config.llm_model,
        "temperature": min(config.llm_temperature, 0.2),
        "messages": [
            {
                "role": "system",
                "content": (
                    "你是竞赛信息联网搜索助手。你只能依据用户提供的网页搜索结果回答，"
                    "不要使用未提供的外部知识，不要编造。回答要简洁，优先给出和问题直接相关的结论。"
                    "如果搜索结果无法支持回答，请回复“联网搜索未找到可靠公开信息”。"
                    "引用信息时使用【联网来源1】这样的标注。"
                ),
            },
            {
                "role": "user",
                "content": (
                    f"用户问题：\n{question}\n\n"
                    f"网页搜索结果：\n{context}\n\n"
                    "请基于网页搜索结果生成一段简洁的联网补充回答，最多 5 句话。"
                ),
            },
        ],
    }
    session = requests.Session()
    session.trust_env = False
    response = session.post(
        endpoint,
        headers={
            "Authorization": f"Bearer {config.llm_api_key}",
            "Content-Type": "application/json",
        },
        json=payload,
        timeout=config.llm_timeout_seconds,
    )
    response.raise_for_status()
    answer = response.json()["choices"][0]["message"]["content"].strip()
    return f"\n\n【联网搜索补充】{answer or '联网搜索未找到可靠公开信息。'}"


def _call_llm_with_native_search(question: str, config: AppConfig) -> str:
    endpoint = config.llm_api_base.rstrip("/") + "/chat/completions"
    payload = {
        "model": config.llm_model,
        "temperature": min(config.llm_temperature, 0.2),
        "messages": [
            {
                "role": "system",
                "content": (
                    "你是大学生竞赛信息联网搜索助手。用户打开联网搜索时，"
                    "请你自行联网检索并回答用户问题。回答必须围绕用户问题，"
                    "优先给出竞赛名称、适合对象、报名/官网等直接有用信息。"
                    "如果没有可靠公开信息，请明确说明未找到可靠公开信息。"
                    "回答要简洁，不要堆砌无关网页摘要。"
                ),
            },
            {
                "role": "user",
                "content": f"请联网搜索并回答这个问题：{question}",
            },
        ],
        "enable_search": True,
        "search_options": {
            "forced_search": True,
            "search_strategy": "agent",
        },
    }
    session = requests.Session()
    session.trust_env = False
    response = session.post(
        endpoint,
        headers={
            "Authorization": f"Bearer {config.llm_api_key}",
            "Content-Type": "application/json",
        },
        json=payload,
        timeout=config.llm_timeout_seconds,
    )
    response.raise_for_status()
    answer = response.json()["choices"][0]["message"]["content"].strip()
    return f"\n\n【联网搜索补充】{answer or '联网搜索未找到可靠公开信息。'}"


def _format_web_context(results: list[WebSearchResult]) -> str:
    blocks = []
    for index, result in enumerate(results, start=1):
        blocks.append(
            f"【联网来源{index}】\n"
            f"标题：{result.title}\n"
            f"摘要：{result.snippet or '无摘要'}\n"
            f"链接：{result.url}"
        )
    return "\n\n".join(blocks)


def _fallback_web_answer(results: list[WebSearchResult]) -> str:
    lines = ["", "【联网搜索补充】已检索到相关公开网页，当前大模型暂时无法生成摘要，请查看下方联网结果来源。"]
    for index, result in enumerate(results[:3], start=1):
        lines.append(f"{index}. {result.title}")
    return "\n".join(lines)


def _parse_duckduckgo_html(html: str, max_results: int) -> list[WebSearchResult]:
    blocks = re.findall(r'<div class="result[^"]*".*?</div>\s*</div>', html, flags=re.S)
    results: list[WebSearchResult] = []
    seen: set[str] = set()

    for block in blocks:
        title_match = re.search(r'class="result__a"[^>]*href="([^"]+)"[^>]*>(.*?)</a>', block, flags=re.S)
        if not title_match:
            continue
        url = _clean_duckduckgo_url(unescape(title_match.group(1)))
        title = _clean_html(title_match.group(2))
        snippet_match = re.search(r'class="result__snippet"[^>]*>(.*?)</a>|class="result__snippet"[^>]*>(.*?)</div>', block, flags=re.S)
        snippet = ""
        if snippet_match:
            snippet = _clean_html(snippet_match.group(1) or snippet_match.group(2) or "")
        if not title or not url or url in seen:
            continue
        seen.add(url)
        results.append(WebSearchResult(title=title, url=url, snippet=snippet))
        if len(results) >= max_results:
            break
    return results


def _parse_bing_html(html: str, max_results: int) -> list[WebSearchResult]:
    blocks = re.findall(r'<li class="b_algo".*?</li>', html, flags=re.S)
    results: list[WebSearchResult] = []
    seen: set[str] = set()
    for block in blocks:
        title_match = re.search(r"<h2[^>]*>\s*<a[^>]*href=\"([^\"]+)\"[^>]*>(.*?)</a>\s*</h2>", block, flags=re.S)
        if not title_match:
            continue
        url = unescape(title_match.group(1))
        title = _clean_html(title_match.group(2))
        snippet_match = re.search(r'<p[^>]*>(.*?)</p>', block, flags=re.S)
        snippet = _clean_html(snippet_match.group(1)) if snippet_match else ""
        if not title or not url or url in seen:
            continue
        seen.add(url)
        results.append(WebSearchResult(title=title, url=url, snippet=snippet))
        if len(results) >= max_results:
            break
    return results


def _clean_duckduckgo_url(url: str) -> str:
    parsed = urlparse(url)
    if "duckduckgo.com" in parsed.netloc and parsed.path.startswith("/l/"):
        uddg = parse_qs(parsed.query).get("uddg", [""])[0]
        if uddg:
            return unquote(uddg)
    return url


def _clean_html(value: str) -> str:
    value = re.sub(r"<.*?>", "", value, flags=re.S)
    value = unescape(value)
    value = re.sub(r"\s+", " ", value).strip()
    return value


def _build_search_query(query: str) -> str:
    query = re.sub(r"\s+", " ", query).strip()
    supplement_terms = []
    if not any(term in query for term in ["竞赛", "比赛", "赛事", "挑战赛", "专项赛"]):
        supplement_terms.append("大学生竞赛")
    if not any(term in query for term in ["官网", "通知", "报名", "规则"]):
        supplement_terms.append("官方通知")
    return " ".join([query, *supplement_terms]).strip()


def _filter_relevant_results(query: str, results: list[WebSearchResult]) -> list[WebSearchResult]:
    query_keywords = _query_keywords(query)
    if not query_keywords:
        return results

    scored_results: list[tuple[int, WebSearchResult]] = []
    for result in results:
        haystack = f"{result.title} {result.snippet}".lower()
        score = sum(_keyword_weight(keyword) for keyword in query_keywords if keyword.lower() in haystack)
        if any(term in haystack for term in ["竞赛", "比赛", "赛事", "挑战赛", "专项赛", "报名", "官网", "通知"]):
            score += 1
        if score >= _minimum_score(query_keywords):
            scored_results.append((score, result))

    return [result for _, result in sorted(scored_results, key=lambda item: item[0], reverse=True)]


def _query_keywords(query: str) -> list[str]:
    text = query.lower()
    words = re.findall(r"[a-z0-9_+#]+|[\u4e00-\u9fff]{2,}", text)
    stop_words = {
        "什么",
        "哪些",
        "哪个",
        "可以",
        "参加",
        "相关",
        "适合",
        "学生",
        "大学生",
        "专业",
        "同学",
        "竞赛",
        "比赛",
        "赛事",
        "项目",
        "方向",
        "有没有",
        "我想知道",
    }
    keywords = [word for word in words if word not in stop_words and len(word) >= 2]
    important_phrases = [
        "人工智能",
        "统计学",
        "数学建模",
        "数据分析",
        "数据挖掘",
        "计算机",
        "机器人",
        "无人驾驶",
        "智慧城市",
        "编程",
        "信息学",
    ]
    keywords.extend(phrase for phrase in important_phrases if phrase in text)
    return list(dict.fromkeys(keywords))


def _keyword_weight(keyword: str) -> int:
    if len(keyword) >= 4:
        return 2
    return 1


def _minimum_score(keywords: list[str]) -> int:
    if any(keyword in {"人工智能", "统计学", "数学建模", "数据分析", "数据挖掘"} for keyword in keywords):
        return 2
    return 1
