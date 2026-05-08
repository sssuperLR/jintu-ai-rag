from __future__ import annotations

import json
import re
from datetime import datetime
from pathlib import Path
import sys
import time
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from evaluate_qa_actual_accuracy_100 import TEST_CASES, TestCase
from src.config import AppConfig, ensure_runtime_dirs
from src.retrieval.hybrid_retriever import hybrid_retrieve


def main() -> None:
    config = AppConfig.from_env()
    ensure_runtime_dirs(config)

    retrieval_cases = [
        case
        for case in TEST_CASES
        if case.category != "竞赛边界型" and case.expected_source_keywords
    ]
    results = [_run_case(case, config) for case in retrieval_cases]
    payload = {
        "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "test_name": "retrieval_quality",
        "embedding_model": config.embedding_model_name,
        "vector_top_k": config.vector_top_k,
        "bm25_top_k": config.bm25_top_k,
        "final_top_k": config.final_top_k,
        "total_source_cases": len(retrieval_cases),
        "summary": _summary(results),
        "results": results,
    }

    report_dir = PROJECT_ROOT / "data" / "eval_reports"
    report_dir.mkdir(parents=True, exist_ok=True)
    json_path = report_dir / "retrieval_quality_report.json"
    md_path = PROJECT_ROOT / "RETRIEVAL_QUALITY_REPORT.md"
    json_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    md_path.write_text(_render_report(payload), encoding="utf-8")

    print(json.dumps(payload["summary"], ensure_ascii=False, indent=2))
    print(f"Markdown: {md_path}")
    print(f"JSON: {json_path}")


def _run_case(case: TestCase, config: AppConfig) -> dict[str, Any]:
    start = time.time()
    docs = hybrid_retrieve(case.question, config)
    elapsed = time.time() - start
    filenames = [str(doc.metadata.get("filename", "")) for doc in docs]
    chunks = [str(doc.page_content or "") for doc in docs]
    expected_rank = _expected_source_rank(filenames, case.expected_source_keywords)
    keyword_hit = _keyword_hit(chunks, case.expected_keywords)
    return {
        "case_id": case.case_id,
        "category": case.category,
        "question": case.question,
        "expected_keywords": case.expected_keywords,
        "expected_source_keywords": case.expected_source_keywords,
        "retrieved_count": len(docs),
        "top1_pdf": filenames[0] if filenames else "",
        "top3_pdfs": filenames[:3],
        "top5_pdfs": filenames[:5],
        "expected_source_rank": expected_rank,
        "top1_hit": expected_rank == 1,
        "top3_hit": 1 <= expected_rank <= 3,
        "top5_hit": 1 <= expected_rank <= 5,
        "source_recalled": expected_rank > 0,
        "keyword_hit": keyword_hit,
        "empty_retrieval": not docs,
        "total_seconds": round(elapsed, 3),
    }


def _expected_source_rank(filenames: list[str], expected_source_keywords: list[str]) -> int:
    if not expected_source_keywords:
        return 0
    normalized_keywords = [_normalize(keyword) for keyword in expected_source_keywords]
    for index, filename in enumerate(filenames, start=1):
        normalized_filename = _normalize(filename)
        if any(keyword in normalized_filename for keyword in normalized_keywords):
            return index
    return 0


def _keyword_hit(chunks: list[str], expected_keywords: list[str]) -> bool:
    if not expected_keywords:
        return True
    text = _normalize(" ".join(chunks))
    return any(_normalize(keyword) in text for keyword in expected_keywords)


def _normalize(text: str) -> str:
    text = str(text).lower()
    text = text.replace("—", "-").replace("－", "-").replace("~", "-").replace("～", "-")
    text = text.replace("至", "-").replace("到", "-")
    text = re.sub(r"\s+", "", text)
    text = re.sub(r"[，。；：、,.!！?？（）()\[\]【】《》“”\"'`]", "", text)
    return text


def _summary(results: list[dict[str, Any]]) -> dict[str, Any]:
    total = len(results)
    top1 = sum(1 for result in results if result["top1_hit"])
    top3 = sum(1 for result in results if result["top3_hit"])
    top5 = sum(1 for result in results if result["top5_hit"])
    source_recalled = sum(1 for result in results if result["source_recalled"])
    keyword = sum(1 for result in results if result["keyword_hit"])
    empty = sum(1 for result in results if result["empty_retrieval"])
    avg_count = sum(int(result["retrieved_count"]) for result in results) / max(total, 1)
    avg_seconds = sum(float(result["total_seconds"]) for result in results) / max(total, 1)
    by_category: dict[str, dict[str, int | float]] = {}
    for category in sorted({result["category"] for result in results}):
        items = [result for result in results if result["category"] == category]
        count = len(items)
        by_category[category] = {
            "total_cases": count,
            "top1_hit_rate": round(sum(1 for item in items if item["top1_hit"]) / max(count, 1), 4),
            "top3_hit_rate": round(sum(1 for item in items if item["top3_hit"]) / max(count, 1), 4),
            "top5_hit_rate": round(sum(1 for item in items if item["top5_hit"]) / max(count, 1), 4),
            "keyword_recall_rate": round(sum(1 for item in items if item["keyword_hit"]) / max(count, 1), 4),
            "empty_retrieval_rate": round(sum(1 for item in items if item["empty_retrieval"]) / max(count, 1), 4),
        }
    failed_top5 = [result["case_id"] for result in results if not result["top5_hit"]]
    failed_keyword = [result["case_id"] for result in results if not result["keyword_hit"]]
    return {
        "total_cases": total,
        "top1_source_hit_rate": round(top1 / max(total, 1), 4),
        "top3_source_hit_rate": round(top3 / max(total, 1), 4),
        "top5_source_hit_rate": round(top5 / max(total, 1), 4),
        "source_recall_rate": round(source_recalled / max(total, 1), 4),
        "answer_keyword_recall_rate": round(keyword / max(total, 1), 4),
        "empty_retrieval_rate": round(empty / max(total, 1), 4),
        "average_retrieved_count": round(avg_count, 2),
        "average_seconds": round(avg_seconds, 3),
        "by_category": by_category,
        "failed_top5_case_ids": failed_top5,
        "failed_keyword_case_ids": failed_keyword,
    }


def _render_report(payload: dict[str, Any]) -> str:
    summary = payload["summary"]
    lines = [
        "# 竞途AI 检索质量验收报告",
        "",
        "## 一、验收目的",
        "",
        "本报告用于验证 RAG 系统在生成答案之前是否能够召回正确来源 PDF 和关键答案片段。该报告关注检索层质量，不评价大模型最终表达。",
        "",
        "## 二、测试方法",
        "",
        "1. 复用当前 100 题真实问答评估集中的非边界问题。",
        "2. 每道题调用 `hybrid_retrieve(question, config)` 获取当前产品实际召回片段。",
        "3. 根据人工标注的预期来源关键词，统计正确来源 PDF 是否进入 Top-1、Top-3、Top-5。",
        "4. 根据预期答案关键词，统计召回片段是否包含答案要点。",
        "5. 统计空召回率、平均召回片段数和平均检索耗时。",
        "",
        "## 三、测试环境",
        "",
        f"- 测试时间：{payload['generated_at']}",
        f"- Embedding：{payload['embedding_model']}",
        f"- Vector Top K：{payload['vector_top_k']}",
        f"- BM25 Top K：{payload['bm25_top_k']}",
        f"- Final Top K：{payload['final_top_k']}",
        "",
        "## 四、总体结果",
        "",
        f"- 测试问题数：{summary['total_cases']}",
        f"- Top-1 来源命中率：{summary['top1_source_hit_rate'] * 100:.1f}%",
        f"- Top-3 来源命中率：{summary['top3_source_hit_rate'] * 100:.1f}%",
        f"- Top-5 来源命中率：{summary['top5_source_hit_rate'] * 100:.1f}%",
        f"- 来源召回率：{summary['source_recall_rate'] * 100:.1f}%",
        f"- 答案关键词召回率：{summary['answer_keyword_recall_rate'] * 100:.1f}%",
        f"- 空召回率：{summary['empty_retrieval_rate'] * 100:.1f}%",
        f"- 平均召回片段数：{summary['average_retrieved_count']}",
        f"- 平均检索耗时：{summary['average_seconds']} 秒/题",
        "",
        "## 五、分类型结果",
        "",
        "| 类型 | 测试数 | Top-1 | Top-3 | Top-5 | 关键词召回 | 空召回 |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for category, item in summary["by_category"].items():
        lines.append(
            "| {category} | {total} | {top1:.1f}% | {top3:.1f}% | {top5:.1f}% | {keyword:.1f}% | {empty:.1f}% |".format(
                category=category,
                total=item["total_cases"],
                top1=item["top1_hit_rate"] * 100,
                top3=item["top3_hit_rate"] * 100,
                top5=item["top5_hit_rate"] * 100,
                keyword=item["keyword_recall_rate"] * 100,
                empty=item["empty_retrieval_rate"] * 100,
            )
        )
    lines.extend(
        [
            "",
            "## 六、逐题结果",
            "",
            "| ID | 类型 | 问题 | 召回数 | Top1来源 | 正确来源排名 | Top3命中 | Top5命中 | 关键词召回 | 耗时 |",
            "|---|---|---|---:|---|---:|---|---|---|---:|",
        ]
    )
    for result in payload["results"]:
        rank = result["expected_source_rank"] if result["expected_source_rank"] else "-"
        lines.append(
            "| {case_id} | {category} | {question} | {count} | {top1} | {rank} | {top3} | {top5} | {keyword} | {seconds}s |".format(
                case_id=result["case_id"],
                category=result["category"],
                question=result["question"].replace("|", "\\|"),
                count=result["retrieved_count"],
                top1=(result["top1_pdf"] or "无").replace("|", "\\|"),
                rank=rank,
                top3="是" if result["top3_hit"] else "否",
                top5="是" if result["top5_hit"] else "否",
                keyword="是" if result["keyword_hit"] else "否",
                seconds=result["total_seconds"],
            )
        )
    lines.extend(
        [
            "",
            "## 七、问题清单",
            "",
            f"- Top-5 未命中题号：{', '.join(summary['failed_top5_case_ids']) if summary['failed_top5_case_ids'] else '无'}",
            f"- 答案关键词未召回题号：{', '.join(summary['failed_keyword_case_ids']) if summary['failed_keyword_case_ids'] else '无'}",
            "",
            "## 八、结论",
            "",
            "检索质量报告可以与 100 题问答准确率报告配合使用：如果来源 PDF 命中率高，说明答案不是模型凭空生成，而是建立在正确 PDF 召回基础上；如果关键词召回率低，则说明后续应优化分块、Embedding 或 Rerank。",
        ]
    )
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    main()
