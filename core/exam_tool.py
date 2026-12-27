#!/usr/bin/env python3
"""
FinalSolu-Exam Dual-Mode Core Engine (Zero Third-Party Dependencies)
--------------------------------------------------------------------
1. CLI Mode:  python exam_tool.py <init|add-chapter|add-questions|status|build> ...
2. MCP Mode:  python exam_tool.py --mcp   (Zero-dependency stdio JSON-RPC 2.0 MCP Server)

Works seamlessly across Antigravity, DeepSeek Harness (DSH), and ChatGPT Code Interpreter.
"""

from __future__ import annotations

import argparse
import base64
import datetime
import json
import os
import re
import sys
import urllib.parse
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple

SCRIPT_DIR = Path(__file__).resolve().parent
TEMPLATE_CANDIDATES = [
    SCRIPT_DIR / "app_template.html",
    Path.cwd() / "app_template.html",
    Path.cwd() / "core" / "app_template.html",
]

DEFAULT_BLUEPRINT = [
    {"type": "single_choice", "label": "选择题", "count_per_paper": 15, "points_each": 2},
    {"type": "term_definition", "label": "名词解释", "count_per_paper": 5, "points_each": 4},
    {"type": "subjective", "label": "主观题", "count_per_paper": 5, "points_each": 10},
]

RUBRIC_TYPES = {"term_definition", "subjective", "short_answer", "essay", "calculation", "case_analysis"}
OBJECTIVE_TYPES = {"single_choice", "multiple_choice", "true_false", "fill_blank"}


def _find_template(explicit_path: Optional[str] = None) -> Path:
    if explicit_path:
        p = Path(explicit_path).expanduser().resolve()
        if p.is_file():
            return p
        raise FileNotFoundError(f"Template file not found: {p}")
    for cand in TEMPLATE_CANDIDATES:
        if cand.is_file():
            return cand
    raise FileNotFoundError(
        "Cannot locate app_template.html. Place app_template.html beside exam_tool.py or pass --template."
    )


def _resolve_data_file(data_file: str) -> Path:
    p = Path(data_file).expanduser()
    if p.is_dir() or str(data_file).endswith(("/", "\\")):
        p = p / "course_data.json"
    return p.resolve()


def _load_course(data_file: str) -> Tuple[Path, Dict[str, Any]]:
    path = _resolve_data_file(data_file)
    if not path.is_file():
        raise FileNotFoundError(f"Course data file not found: {path}. Please run init_course first.")
    with path.open("r", encoding="utf-8") as f:
        return path, json.load(f)


def _save_course(path: Path, data: Dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def _collect_kp_ids(data: Dict[str, Any]) -> Tuple[Set[str], Set[str], Set[str], Dict[str, str]]:
    chapter_ids: Set[str] = set()
    topic_ids: Set[str] = set()
    point_ids: Set[str] = set()
    id_to_title: Dict[str, str] = {}
    for ch in data.get("chapters", []):
        cid = ch.get("id")
        if cid:
            chapter_ids.add(cid)
            id_to_title[cid] = ch.get("title", cid)
        for tp in ch.get("topics", []):
            tid = tp.get("id")
            if tid:
                topic_ids.add(tid)
                id_to_title[tid] = tp.get("title", tid)
            for pt in tp.get("points", []):
                pid = pt.get("id")
                if pid:
                    point_ids.add(pid)
                    id_to_title[pid] = pt.get("title", pid)
    return chapter_ids, topic_ids, point_ids, id_to_title


def _compute_status(data: Dict[str, Any]) -> Dict[str, Any]:
    meta = data.get("meta", {})
    blueprint = meta.get("exam_blueprint") or DEFAULT_BLUEPRINT
    target_papers = int(meta.get("target_papers", 10))
    chapters = data.get("chapters", [])
    questions = data.get("questions", [])

    chapter_ids, topic_ids, point_ids, id_to_title = _collect_kp_ids(data)
    all_valid_ids = chapter_ids | topic_ids | point_ids

    # Count visuals per chapter
    chapters_without_visuals: List[str] = []
    for ch in chapters:
        has_vis = bool(ch.get("visuals"))
        for tp in ch.get("topics", []):
            if tp.get("visuals"):
                has_vis = True
            for pt in tp.get("points", []):
                if pt.get("visual") or pt.get("visuals"):
                    has_vis = True
        if not has_vis:
            chapters_without_visuals.append(ch.get("id", "unknown"))

    # Question counts by type & origin + MCQ distractor quality audit
    type_counts: Dict[str, int] = {}
    source_count = 0
    web_count = 0
    ai_count = 0
    high_priority_points = 0
    points_missing_intuition = 0
    points_missing_source_ref = 0
    mcq_total = 0
    mcq_longest_is_correct = 0
    longest_answer_bias_ids: List[str] = []
    mcq_letter_dist: Dict[str, int] = {"A": 0, "B": 0, "C": 0, "D": 0}
    for ch in chapters:
        for tp in ch.get("topics", []):
            for pt in tp.get("points", []):
                if pt.get("priority") == "high" or tp.get("priority") == "high" or ch.get("priority") == "high":
                    high_priority_points += 1
                if not str(pt.get("intuition") or "").strip():
                    points_missing_intuition += 1
                if not str(pt.get("source_ref") or "").strip():
                    points_missing_source_ref += 1
    invalid_kp_refs: List[Dict[str, Any]] = []
    missing_scoring_points: List[str] = []
    covered_points: Set[str] = set()

    # Helper to expand chapter/topic -> leaf point ids
    ch_to_pts: Dict[str, Set[str]] = {}
    tp_to_pts: Dict[str, Set[str]] = {}
    for ch in chapters:
        cpts: Set[str] = set()
        for tp in ch.get("topics", []):
            tpts = {pt["id"] for pt in tp.get("points", []) if pt.get("id")}
            if tp.get("id"):
                tp_to_pts[tp["id"]] = tpts
            cpts |= tpts
        if ch.get("id"):
            ch_to_pts[ch["id"]] = cpts

    for q in questions:
        qtype = q.get("type", "unknown")
        type_counts[qtype] = type_counts.get(qtype, 0) + 1
        if q.get("origin") == "source":
            source_count += 1
        elif q.get("origin") == "web_sourced":
            web_count += 1
        else:
            ai_count += 1

        kp_ids = q.get("kp_ids") or []
        bad = [k for k in kp_ids if k not in all_valid_ids]
        if not kp_ids or bad:
            invalid_kp_refs.append({"question_id": q.get("id"), "kp_ids": kp_ids, "invalid": bad})
        for k in kp_ids:
            if k in point_ids:
                covered_points.add(k)
            elif k in tp_to_pts:
                covered_points |= tp_to_pts[k]
            elif k in ch_to_pts:
                covered_points |= ch_to_pts[k]

        grading_mode = q.get("grading_mode")
        is_rubric = grading_mode == "rubric" or (grading_mode != "auto" and qtype in RUBRIC_TYPES)
        if is_rubric and not (q.get("scoring_points") and len(q["scoring_points"]) >= 1):
            missing_scoring_points.append(q.get("id", "unknown"))

        # Audit single-choice MCQ distractor quality: catch "longest/most-verbose option is always correct" bias!
        if qtype == "single_choice" and isinstance(q.get("options"), list) and len(q["options"]) >= 3:
            mcq_total += 1
            ans_letter = re.sub(r"[^A-Z]", "", str(q.get("answer", "")).upper())[:1]
            if ans_letter in mcq_letter_dist:
                mcq_letter_dist[ans_letter] += 1
            opt_lens: List[Tuple[str, int]] = []
            for oi, opt in enumerate(q["options"]):
                opt_str = str(opt or "").strip()
                m = re.match(r"^([A-Z])[\.、\)\s]+(.*)$", opt_str, re.I)
                letter = m.group(1).upper() if m else chr(65 + oi)
                body = (m.group(2) if m else opt_str).strip()
                opt_lens.append((letter, len(body)))
            correct_lens = [ln for lt, ln in opt_lens if lt == ans_letter]
            distractor_lens = [ln for lt, ln in opt_lens if lt != ans_letter]
            if correct_lens and distractor_lens:
                c_len = correct_lens[0]
                max_d = max(distractor_lens)
                avg_d = sum(distractor_lens) / len(distractor_lens)
                if c_len > max_d:
                    mcq_longest_is_correct += 1
                # Flag severe length-leak bias (correct option significantly longer & more verbose than distractors)
                if c_len >= avg_d * 1.65 and (c_len - max_d) >= 14:
                    longest_answer_bias_ids.append(q.get("id", "unknown"))

    # Blueprint target progress
    blueprint_progress = []
    total_target = 0
    total_deficit = 0
    for sec in blueprint:
        qtype = sec["type"]
        per_paper = int(sec.get("count_per_paper", 5))
        needed_total = per_paper * target_papers
        current = type_counts.get(qtype, 0)
        deficit = max(0, needed_total - current)
        total_target += needed_total
        total_deficit += deficit
        blueprint_progress.append({
            "type": qtype,
            "label": sec.get("label", qtype),
            "count_per_paper": per_paper,
            "target_for_10_papers": needed_total,
            "current": current,
            "remaining_needed": deficit,
            "satisfied": deficit == 0,
        })

    uncovered_points = sorted(point_ids - covered_points)
    longest_rate = round(mcq_longest_is_correct / mcq_total, 3) if mcq_total > 0 else 0.0
    quality_warnings: List[str] = []
    if mcq_total >= 8 and longest_rate > 0.42:
        quality_warnings.append(
            f"选择题存在严重的「最长选项=正确答案」偏差（{mcq_longest_is_correct}/{mcq_total} = {int(longest_rate*100)}%，"
            f"合理水平应 ≤ 35%）。请改写干扰项使其长度与专业度接近正确选项，不要让错误项又短又明显！"
        )
    if longest_answer_bias_ids:
        quality_warnings.append(
            f"以下选择题的正确选项明显长于其他干扰项（易被盲猜），建议扩充干扰项混淆度：{longest_answer_bias_ids[:15]}"
        )
    if mcq_total >= 16:
        max_letter, max_cnt = max(mcq_letter_dist.items(), key=lambda kv: kv[1])
        if max_cnt / mcq_total > 0.45:
            quality_warnings.append(
                f"选择题答案字母分布不均（{max_letter} 占比 {int(max_cnt/mcq_total*100)}%），建议均衡分布 A/B/C/D。"
            )
    if meta.get("source_type") == "full_plus_outline" and point_ids:
        if high_priority_points == 0:
            quality_warnings.append("双源融合模式下尚未标记任何 priority='high' 的大纲重点小点，知识速记区将无法精准过滤重点。")
        elif high_priority_points == len(point_ids) and len(point_ids) >= 6:
            quality_warnings.append("双源融合模式下所有小点均被标为 priority='high'；请只给「重点」真正覆盖的小点打 high，其余课件拓展内容设 normal。")
    if point_ids and points_missing_intuition > len(point_ids) * 0.5:
        quality_warnings.append(
            f"有 {points_missing_intuition}/{len(point_ids)} 个小点缺少 intuition（新手形象入门类比），建议补充由浅入深的白话形象解释。"
        )
    if point_ids and points_missing_source_ref > len(point_ids) * 0.5:
        quality_warnings.append(
            f"有 {points_missing_source_ref}/{len(point_ids)} 个小点缺少 source_ref（关联原课件/PPT章节页码），建议补充以便学生回查原PPT。"
        )

    issues: List[str] = []
    if not chapters:
        issues.append("尚未添加任何章节知识库（chapters 为空）。")
    if not point_ids:
        issues.append("知识库中尚未添加任何小点（points 为空）。")
    if chapters_without_visuals:
        issues.append(f"以下章节缺少可视化组件（思维导图/流程图/对比表/SVG/动态演示）：{chapters_without_visuals}")
    if total_deficit > 0:
        deficit_desc = ", ".join(
            f"{b['label']}({b['type']}): 差 {b['remaining_needed']} 题"
            for b in blueprint_progress if b["remaining_needed"] > 0
        )
        issues.append(f"题量尚未达到 {target_papers} 套练习卷要求：{deficit_desc}")
    if invalid_kp_refs:
        issues.append(f"有 {len(invalid_kp_refs)} 道题目未绑定合法的知识点 ID（kp_ids）。")
    if missing_scoring_points:
        issues.append(f"有 {len(missing_scoring_points)} 道主观题/名词解释缺少 scoring_points 采分点列表。")
    if mcq_total >= 12 and longest_rate > 0.50:
        issues.append(
            f"选择题区分度校验未通过：{int(longest_rate*100)}% 的选择题正确选项是最长的（上限 50%，推荐 ≤ 35%）。"
            f"请补充干扰项的合理性与细节长度（重点修改：{longest_answer_bias_ids[:10]}）。"
        )

    return {
        "course_name": meta.get("course_name", ""),
        "source_type": meta.get("source_type", ""),
        "school_or_region": meta.get("school_or_region", ""),
        "counts": {
            "chapters": len(chapters),
            "topics": len(topic_ids),
            "points": len(point_ids),
            "high_priority_points": high_priority_points,
            "paper_patterns": len(meta.get("paper_patterns") or []),
            "questions_total": len(questions),
            "questions_from_source": source_count,
            "questions_web_sourced": web_count,
            "questions_ai_generated": ai_count,
        },
        "mcq_quality_audit": {
            "mcq_total": mcq_total,
            "longest_is_correct_count": mcq_longest_is_correct,
            "longest_is_correct_rate": longest_rate,
            "answer_distribution": mcq_letter_dist,
            "longest_answer_bias_ids": longest_answer_bias_ids[:20],
        },
        "quality_warnings": quality_warnings,
        "target_papers": target_papers,
        "blueprint_progress": blueprint_progress,
        "total_target_questions": total_target,
        "total_remaining_needed": total_deficit,
        "chapters_without_visuals": chapters_without_visuals,
        "uncovered_point_ids": uncovered_points[:30],
        "uncovered_point_count": len(uncovered_points),
        "invalid_kp_refs": invalid_kp_refs[:20],
        "missing_scoring_points": missing_scoring_points[:20],
        "valid_point_ids_sample": [{"id": pid, "title": id_to_title[pid]} for pid in sorted(point_ids)],
        "ready_for_strict_build": len(issues) == 0,
        "issues": issues,
    }


# =====================================================================
# Auto-Detection for 重点/ & 知识点/ Drop Folders
# =====================================================================

IGNORED_PLACEHOLDER_PREFIXES = ("_说明_", ".gitkeep", ".ds_store", "thumbs.db", "desktop.ini")
HIGHLIGHTS_DIR_NAMES = ("重点", "highlights")
KNOWLEDGE_DIR_NAMES = ("知识点", "knowledge")


def _check_pdf_health(path: Path) -> Tuple[bool, str]:
    """Verify .pdf files actually begin with %PDF- rather than an HTML wrapper page."""
    if path.suffix.lower() != ".pdf":
        return True, ""
    try:
        head = path.read_bytes()[:512]
        if b"%PDF-" in head:
            return True, ""
        low = head.lstrip().lower()
        if low.startswith(b"<!doctype html") or low.startswith(b"<html"):
            return False, "文件内容为 HTML 网页壳（非真实 PDF），请用最新版 Blackboard 下载助手 v3 重新下载"
        return False, "文件头缺少 %PDF- 标识，可能已损坏"
    except Exception as exc:
        return False, f"无法读取文件头: {exc}"


def _list_user_files(folder: Path) -> List[Dict[str, Any]]:
    if not folder.is_dir():
        return []
    files: List[Dict[str, Any]] = []
    for p in sorted(folder.rglob("*")):
        if not p.is_file():
            continue
        low = p.name.lower()
        if p.name.startswith(".") or any(low.startswith(pref) for pref in IGNORED_PLACEHOLDER_PREFIXES):
            continue
        ok_pdf, pdf_warn = _check_pdf_health(p)
        entry: Dict[str, Any] = {
            "name": p.name,
            "relative_path": str(p.relative_to(folder)).replace("\\", "/"),
            "absolute_path": str(p.resolve()),
            "ext": p.suffix.lower(),
            "size_kb": round(p.stat().st_size / 1024, 1),
            "valid": ok_pdf,
        }
        if pdf_warn:
            entry["warning"] = pdf_warn
        files.append(entry)
    return files


def _find_candidate_roots(root_dir: Optional[str] = None) -> List[Path]:
    candidates: List[Path] = []
    seen: Set[str] = set()

    def add(p: Optional[Path]) -> None:
        if not p:
            return
        try:
            rp = p.expanduser().resolve()
        except Exception:
            return
        key = str(rp).lower()
        if key not in seen and rp.is_dir():
            seen.add(key)
            candidates.append(rp)

    if root_dir:
        add(Path(root_dir))
        return candidates
    env_ws = os.environ.get("FINALSOLU_WORKSPACE_ROOT")
    if env_ws:
        add(Path(env_ws))
    add(Path.cwd())
    add(SCRIPT_DIR.parent)
    return candidates


def op_scan_input_folders(root_dir: Optional[str] = None) -> Dict[str, Any]:
    """Scan 重点/ and 知识点/ folders and auto-detect source_type so the AI can skip redundant questions."""
    roots = _find_candidate_roots(root_dir)
    chosen_root = roots[0] if roots else SCRIPT_DIR.parent
    highlights_files: List[Dict[str, Any]] = []
    knowledge_files: List[Dict[str, Any]] = []
    highlights_dir: Optional[Path] = None
    knowledge_dir: Optional[Path] = None

    # Prefer the first root that actually contains user files in 重点/ or 知识点/
    for cand in roots:
        h_dir = next((cand / n for n in HIGHLIGHTS_DIR_NAMES if (cand / n).is_dir()), None)
        k_dir = next((cand / n for n in KNOWLEDGE_DIR_NAMES if (cand / n).is_dir()), None)
        if not h_dir and not k_dir:
            continue
        h_files = _list_user_files(h_dir) if h_dir else []
        k_files = _list_user_files(k_dir) if k_dir else []
        if h_files or k_files:
            chosen_root = cand
            highlights_dir = h_dir
            knowledge_dir = k_dir
            highlights_files = h_files
            knowledge_files = k_files
            break
        if highlights_dir is None and knowledge_dir is None:
            chosen_root = cand
            highlights_dir = h_dir
            knowledge_dir = k_dir

    has_h = len(highlights_files) > 0
    has_k = len(knowledge_files) > 0

    if has_h and has_k:
        detected = "full_plus_outline"
        skip_q1 = True
        next_step = (
            "已自动识别为【双源融合模式 full_plus_outline】（同时检测到「重点」与「知识点」文件），"
            "跳过“是否全部内容”的首问！请直接读取两侧文件：若「重点」文件中已写明考试题型/结构则直接开做；"
            "若未写明，则仅简短询问考试题型结构（或按默认）。"
        )
    elif has_k and not has_h:
        detected = "full"
        skip_q1 = True
        next_step = (
            "已自动识别为【全部知识内容模式 full】（仅「知识点」文件夹有文件），"
            "跳过“是否全部内容”的首问！请仅询问学生的所属院校/区域以及考试题型/得分点结构（不清楚则用默认），然后开始制作。"
        )
    elif has_h and not has_k:
        detected = "highlights_or_outline"
        skip_q1 = True
        next_step = (
            "已自动识别为【重点/大纲模式】（仅「重点」文件夹有文件），跳过“是否全部内容”的首问！"
            "请先读取「重点」文件内容自行判断：① 若含详细讲解则为 highlights；② 若仅有大纲条目无正文则为 outline_only（需主动联网搜索知识点、经典题与解题方法）。"
            "同时检查文件中是否已含考试题型/结构，若无则仅询问题型结构。"
        )
    else:
        detected = "empty"
        skip_q1 = False
        next_step = (
            "「重点」与「知识点」文件夹中暂未检测到用户上传的课程文件。"
            "请提示学生将文件放入对应文件夹，或直接在聊天窗发送资料后按标准首问流程进行。"
        )

    corrupted_files = [f for f in (highlights_files + knowledge_files) if not f.get("valid", True)]
    return {
        "ok": True,
        "scanned_root": str(chosen_root),
        "highlights_dir": str(highlights_dir) if highlights_dir else str(chosen_root / "重点"),
        "knowledge_dir": str(knowledge_dir) if knowledge_dir else str(chosen_root / "知识点"),
        "detected_source_type": detected,
        "skip_source_type_question": skip_q1,
        "highlights_count": len(highlights_files),
        "knowledge_count": len(knowledge_files),
        "corrupted_pdf_count": len(corrupted_files),
        "corrupted_files": [{"name": f["name"], "warning": f.get("warning", "")} for f in corrupted_files],
        "highlights_files": highlights_files,
        "knowledge_files": knowledge_files,
        "next_step_instruction": next_step,
    }


# =====================================================================
# Core Operations (shared by CLI and MCP Server)
# =====================================================================

def op_init_course(
    data_file: str,
    course_name: str,
    source_type: str = "full",
    school_or_region: str = "",
    exam_notes: str = "",
    exam_blueprint: Optional[List[Dict[str, Any]]] = None,
    target_papers: int = 10,
    self_weight: int = 40,
    primary_lang: str = "zh",
    glossary: Optional[List[Dict[str, str]]] = None,
    formulas: Optional[List[Dict[str, Any]]] = None,
    paper_patterns: Optional[List[Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    path = _resolve_data_file(data_file)
    valid_sources = ("full", "highlights", "outline_only", "full_plus_outline")
    if source_type not in valid_sources:
        raise ValueError(f"source_type must be one of {valid_sources}")
    bp = exam_blueprint if (exam_blueprint and len(exam_blueprint) > 0) else DEFAULT_BLUEPRINT
    cleaned_bp = []
    for item in bp:
        cleaned_bp.append({
            "type": str(item["type"]).strip(),
            "label": str(item.get("label") or item["type"]).strip(),
            "count_per_paper": int(item.get("count_per_paper", 5)),
            "points_each": float(item.get("points_each", 2)),
        })
    w_self = max(10, min(80, int(self_weight)))
    p_lang = "en" if str(primary_lang).lower().startswith("en") else "zh"
    data = {
        "meta": {
            "course_name": course_name.strip(),
            "source_type": source_type,
            "school_or_region": school_or_region.strip(),
            "exam_notes": exam_notes.strip(),
            "primary_lang": p_lang,
            "bilingual": True,
            "glossary": glossary or [],
            "formulas": formulas or [],
            "paper_patterns": paper_patterns or [],
            "target_papers": max(1, int(target_papers)),
            "created_at": datetime.date.today().isoformat(),
            "default_weights": {"self": w_self, "quiz": 100 - w_self},
            "exam_blueprint": cleaned_bp,
        },
        "chapters": [],
        "questions": [],
    }
    _save_course(path, data)
    status = _compute_status(data)
    return {
        "ok": True,
        "message": f"课程「{course_name}」初始化完成，已保存到 {path}",
        "data_file": str(path),
        "blueprint_progress": status["blueprint_progress"],
        "total_target_questions": status["total_target_questions"],
    }


def op_upsert_chapter(data_file: str, chapter: Dict[str, Any]) -> Dict[str, Any]:
    path, data = _load_course(data_file)
    if not isinstance(chapter, dict):
        raise ValueError("chapter must be a JSON object")
    cid = str(chapter.get("id") or "").strip()
    title = str(chapter.get("title") or "").strip()
    if not cid or not title:
        raise ValueError("chapter must include non-empty 'id' and 'title'")
    topics = chapter.get("topics") or []
    if not isinstance(topics, list) or not topics:
        raise ValueError(f"chapter '{cid}' must include a non-empty 'topics' list (大章 -> 大点 -> 小点)")

    point_count = 0
    for ti, tp in enumerate(topics):
        if not tp.get("id"):
            tp["id"] = f"{cid}-t{ti + 1}"
        pts = tp.get("points") or []
        if not pts:
            raise ValueError(f"topic '{tp['id']}' must include at least one point (小点)")
        for pi, pt in enumerate(pts):
            if not pt.get("id"):
                pt["id"] = f"{tp['id']}-p{pi + 1}"
            point_count += 1

    chapters = data.setdefault("chapters", [])
    replaced = False
    for idx, existing in enumerate(chapters):
        if existing.get("id") == cid:
            chapters[idx] = chapter
            replaced = True
            break
    if not replaced:
        chapters.append(chapter)

    _save_course(path, data)
    status = _compute_status(data)
    return {
        "ok": True,
        "action": "updated" if replaced else "added",
        "chapter_id": cid,
        "chapter_title": title,
        "topics_in_chapter": len(topics),
        "points_in_chapter": point_count,
        "has_visual": cid not in status["chapters_without_visuals"],
        "warning": (
            f"章节 {cid} 目前没有配置任何 visual/visuals，建议补充思维导图、流程图、对比表、SVG 或动态分步演示，避免文字成团。"
            if cid in status["chapters_without_visuals"] else ""
        ),
        "total_counts": status["counts"],
    }


def op_append_questions(data_file: str, questions_batch: List[Dict[str, Any]]) -> Dict[str, Any]:
    path, data = _load_course(data_file)
    if not isinstance(questions_batch, list) or not questions_batch:
        raise ValueError("questions must be a non-empty JSON array")

    chapter_ids, topic_ids, point_ids, _ = _collect_kp_ids(data)
    valid_ids = chapter_ids | topic_ids | point_ids
    bp_map = {b["type"]: b for b in (data.get("meta", {}).get("exam_blueprint") or DEFAULT_BLUEPRINT)}

    existing_list = data.setdefault("questions", [])
    existing_idx = {q.get("id"): i for i, q in enumerate(existing_list) if q.get("id")}
    next_num = len(existing_list) + 1

    added = 0
    updated = 0
    warnings: List[str] = []

    for q in questions_batch:
        if not isinstance(q, dict):
            continue
        qid = str(q.get("id") or "").strip()
        if not qid:
            while f"q{next_num:03d}" in existing_idx:
                next_num += 1
            qid = f"q{next_num:03d}"
            q["id"] = qid
            next_num += 1

        qtype = str(q.get("type") or "single_choice").strip()
        q["type"] = qtype
        if not q.get("type_label"):
            q["type_label"] = bp_map[qtype]["label"] if qtype in bp_map else qtype
        if not q.get("grading_mode"):
            q["grading_mode"] = "auto" if qtype in OBJECTIVE_TYPES else "rubric"
        if not q.get("origin"):
            q["origin"] = "ai_generated"
        if not q.get("points") and qtype in bp_map:
            q["points"] = bp_map[qtype].get("points_each", 2)

        kp_ids = q.get("kp_ids") or []
        if isinstance(kp_ids, str):
            kp_ids = [kp_ids]
            q["kp_ids"] = kp_ids
        bad_kps = [k for k in kp_ids if k not in valid_ids]
        if not kp_ids:
            warnings.append(f"题目 {qid} 缺少 kp_ids 考点绑定。")
        elif bad_kps:
            warnings.append(f"题目 {qid} 绑定了不存在的知识点 ID: {bad_kps}")

        if q["grading_mode"] == "rubric" and not q.get("scoring_points"):
            warnings.append(f"主观/名词解释题 {qid} 缺少 scoring_points 采分点列表，建议补充以便学生自评。")

        if qid in existing_idx:
            existing_list[existing_idx[qid]] = q
            updated += 1
        else:
            existing_idx[qid] = len(existing_list)
            existing_list.append(q)
            added += 1

    _save_course(path, data)
    status = _compute_status(data)
    return {
        "ok": True,
        "added": added,
        "updated": updated,
        "warnings": warnings[:20],
        "mcq_quality_audit": status["mcq_quality_audit"],
        "quality_warnings": status["quality_warnings"],
        "blueprint_progress": status["blueprint_progress"],
        "total_remaining_needed": status["total_remaining_needed"],
        "ready_for_strict_build": status["ready_for_strict_build"],
    }


def op_get_status(data_file: str) -> Dict[str, Any]:
    _, data = _load_course(data_file)
    return _compute_status(data)


def _safe_filename(name: str) -> str:
    cleaned = re.sub(r'[\\/:*?"<>|\s]+', "_", name.strip()).strip("_")
    return cleaned or "course"


def op_validate_and_build(
    data_file: str,
    output_html: Optional[str] = None,
    template_path: Optional[str] = None,
    allow_partial: bool = False,
) -> Dict[str, Any]:
    path, data = _load_course(data_file)
    status = _compute_status(data)

    if not status["ready_for_strict_build"] and not allow_partial:
        return {
            "ok": False,
            "message": "严格校验未通过，请先补齐以下缺口后再打包（若仅用于预览调试可传 allow_partial=true）：",
            "issues": status["issues"],
            "blueprint_progress": status["blueprint_progress"],
            "total_remaining_needed": status["total_remaining_needed"],
        }

    tpl_path = _find_template(template_path)
    tpl_html = tpl_path.read_text(encoding="utf-8")
    marker = "/*__COURSE_DATA_JSON__*/null"
    if marker not in tpl_html:
        raise ValueError(f"Template {tpl_path} missing placeholder {marker}")

    json_payload = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    final_html = tpl_html.replace(marker, json_payload, 1)

    if output_html:
        out_path = Path(output_html).expanduser().resolve()
    else:
        course_slug = _safe_filename(data.get("meta", {}).get("course_name", "专业课"))
        out_path = (path.parent / f"{course_slug}_期末复习软件.html").resolve()

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(final_html, encoding="utf-8")

    return {
        "ok": True,
        "message": (
            f"复习软件已打包成功！双击即可在电脑/手机浏览器打开：{out_path}"
            if status["ready_for_strict_build"]
            else f"已生成预览版复习软件（注意存在未完成项）：{out_path}"
        ),
        "output_html": str(out_path),
        "file_size_kb": round(out_path.stat().st_size / 1024, 1),
        "strict_passed": status["ready_for_strict_build"],
        "warnings": status["issues"],
        "counts": status["counts"],
        "blueprint_progress": status["blueprint_progress"],
    }


def _decode_sync_code(raw_input: str) -> Dict[str, Any]:
    """Decode a FinalSolu progress sync code (JS btoa(unescape(encodeURIComponent(json)))),
    raw JSON string, or a pasted AI diagnostic block containing 'SYNC_CODE: ...'."""
    text = (raw_input or "").strip()
    if not text:
        raise ValueError("sync_code is empty.")

    # 1. If user pasted a full diagnostic text block, extract the SYNC_CODE token
    m = re.search(r"(?:SYNC_CODE|进度同步码)\s*[:：]\s*([A-Za-z0-9+/=_-]{16,})", text)
    if m:
        text = m.group(1).strip()

    # 2. Direct JSON object
    if text.startswith("{"):
        parsed = json.loads(text)
        if not isinstance(parsed, dict):
            raise ValueError("Decoded sync JSON must be an object.")
        return parsed

    # 3. Base64 decode (strip whitespace/newlines and normalize padding)
    compact = re.sub(r"\s+", "", text)
    pad = (-len(compact)) % 4
    if pad:
        compact += "=" * pad
    try:
        raw_bytes = base64.b64decode(compact, validate=False)
    except Exception as exc:
        raise ValueError(f"Invalid base64 sync_code: {exc}") from exc

    # Try direct UTF-8 JSON first (standard JS btoa(unescape(encodeURIComponent(...))) produces UTF-8 bytes)
    for decoder in (
        lambda b: b.decode("utf-8"),
        lambda b: urllib.parse.unquote(b.decode("latin1")),
    ):
        try:
            decoded_str = decoder(raw_bytes)
            parsed = json.loads(decoded_str)
            if isinstance(parsed, dict):
                return parsed
        except Exception:
            continue

    raise ValueError("Unable to parse sync_code into a valid FinalSolu progress state JSON.")


def op_analyze_study_feedback(
    data_file: str,
    sync_code: str,
    top_k: int = 8,
) -> Dict[str, Any]:
    """Combine course_data.json with a student's website progress sync_code to diagnose
    false-confidence traps, weakest high-priority points, and wrong questions for AI tutoring."""
    path, data = _load_course(data_file)
    state = _decode_sync_code(sync_code)

    meta = data.get("meta") or {}
    chapters = data.get("chapters") or []
    questions = data.get("questions") or []

    weights_cfg = state.get("weights") or meta.get("default_weights") or {"self": 40, "quiz": 60}
    w_self_pct = int(weights_cfg.get("self", 40))
    w_self = w_self_pct / 100.0
    w_quiz = (100 - w_self_pct) / 100.0

    self_mastered: Dict[str, Any] = state.get("selfMastered") or {}
    quiz_stats: Dict[str, Any] = state.get("quizStats") or {}
    wrong_ids_map: Dict[str, Any] = state.get("wrongIds") or {}
    exam_records: List[Dict[str, Any]] = state.get("examRecords") or []

    # Build chapter -> topic -> leaf point maps matching app_template.html
    chapter_map: Dict[str, Dict[str, Any]] = {}
    topic_map: Dict[str, Dict[str, Any]] = {}
    point_info: Dict[str, Dict[str, Any]] = {}
    all_point_ids: List[str] = []

    for ch in chapters:
        ch_id = ch.get("id", "")
        chapter_map[ch_id] = ch
        for tp in ch.get("topics") or []:
            tp_id = tp.get("id", "")
            topic_map[tp_id] = tp
            for pt in tp.get("points") or []:
                pt_id = pt.get("id", "")
                is_high = (
                    pt.get("priority") == "high"
                    or tp.get("priority") == "high"
                    or ch.get("priority") == "high"
                )
                all_point_ids.append(pt_id)
                point_info[pt_id] = {
                    "kp_id": pt_id,
                    "title": pt.get("title", pt_id),
                    "chapter_id": ch_id,
                    "chapter_title": ch.get("title", ch_id),
                    "topic_id": tp_id,
                    "topic_title": tp.get("title", tp_id),
                    "is_high": is_high,
                    "source_ref": pt.get("source_ref", ""),
                    "intuition": pt.get("intuition", ""),
                    "cram_note": pt.get("cram_note", ""),
                    "solution_method": pt.get("solution_method", ""),
                    "exam_trap": pt.get("exam_trap", ""),
                    "question_ids": [],
                }

    # Resolve each question's leaf kp_ids identically to app_template.html
    q_leaf_kps: Dict[str, List[str]] = {}
    for q in questions:
        qid = q.get("id", "")
        leaf_set: List[str] = []
        seen_leaf: Set[str] = set()
        for raw_id in q.get("kp_ids") or []:
            if raw_id in point_info:
                if raw_id not in seen_leaf:
                    seen_leaf.add(raw_id)
                    leaf_set.append(raw_id)
            elif raw_id in topic_map:
                for pt in topic_map[raw_id].get("points") or []:
                    pid = pt.get("id", "")
                    if pid in point_info and pid not in seen_leaf:
                        seen_leaf.add(pid)
                        leaf_set.append(pid)
            elif raw_id in chapter_map:
                for tp in chapter_map[raw_id].get("topics") or []:
                    for pt in tp.get("points") or []:
                        pid = pt.get("id", "")
                        if pid in point_info and pid not in seen_leaf:
                            seen_leaf.add(pid)
                            leaf_set.append(pid)
        q_leaf_kps[qid] = leaf_set
        for pid in leaf_set:
            point_info[pid]["question_ids"].append(qid)

    # Compute weighted mastery per point
    evaluated_points: List[Dict[str, Any]] = []
    for pid in all_point_ids:
        info = point_info[pid]
        self_confirmed = bool(self_mastered.get(pid))
        self_score = 100 if self_confirmed else 0

        mapped_qids = info["question_ids"]
        attempted = 0
        score_sum = 0.0
        wrong_qids: List[str] = []

        for qid in mapped_qids:
            rec = quiz_stats.get(qid)
            is_wrong_flag = bool(wrong_ids_map.get(qid))
            if isinstance(rec, dict) and (rec.get("attempts") or 0) > 0:
                attempted += 1
                last_sc = float(rec.get("lastScore", 0) or 0)
                score_sum += last_sc
                if is_wrong_flag or last_sc < 0.8:
                    wrong_qids.append(qid)
            elif is_wrong_flag:
                wrong_qids.append(qid)

        has_questions = len(mapped_qids) > 0
        quiz_score = 0
        if has_questions and attempted > 0:
            avg_rate = score_sum / attempted
            target_cov = min(2, len(mapped_qids))
            cov_factor = min(1.0, attempted / target_cov)
            quiz_score = int(round(avg_rate * cov_factor * 100))

        weighted = int(round(self_score * w_self + quiz_score * w_quiz)) if has_questions else self_score
        weighted = max(0, min(100, weighted))

        evaluated_points.append({
            "kp_id": pid,
            "title": info["title"],
            "chapter_id": info["chapter_id"],
            "chapter_title": info["chapter_title"],
            "topic_title": info["topic_title"],
            "is_high_priority": info["is_high"],
            "source_ref": info["source_ref"],
            "self_confirmed": self_confirmed,
            "quiz_score": quiz_score,
            "weighted": weighted,
            "is_fully_mastered": weighted >= 100,
            "attempted_questions": attempted,
            "total_questions": len(mapped_qids),
            "wrong_question_ids": wrong_qids,
            "intuition": info["intuition"],
            "cram_note": info["cram_note"],
            "solution_method": info["solution_method"],
            "exam_trap": info["exam_trap"],
        })

    total_pts = len(evaluated_points)
    overall_weighted = int(round(sum(p["weighted"] for p in evaluated_points) / total_pts)) if total_pts else 0
    mastered_count = sum(1 for p in evaluated_points if p["is_fully_mastered"])
    self_count = sum(1 for p in evaluated_points if p["self_confirmed"])

    high_pts = [p for p in evaluated_points if p["is_high_priority"]]
    high_weighted = int(round(sum(p["weighted"] for p in high_pts) / len(high_pts))) if high_pts else overall_weighted
    high_mastered = sum(1 for p in high_pts if p["is_fully_mastered"])

    # False-confidence traps: self-confirmed, yet has wrong answers / low quiz score / unverified high-priority
    false_confidence_traps: List[Dict[str, Any]] = []
    for p in evaluated_points:
        if not p["self_confirmed"] or p["is_fully_mastered"]:
            continue
        reason = None
        severity = 0
        if p["wrong_question_ids"]:
            reason = f"已自评背熟，但关联题中有 {len(p['wrong_question_ids'])} 道错题（刷题分 {p['quiz_score']}%）"
            severity = 3 if p["is_high_priority"] else 2
        elif p["attempted_questions"] > 0 and p["quiz_score"] < 70:
            reason = f"已自评背熟，但实测刷题得分偏低（{p['quiz_score']}%）"
            severity = 3 if p["is_high_priority"] else 2
        elif p["is_high_priority"] and p["total_questions"] > 0 and p["attempted_questions"] == 0:
            reason = f"重点考点已自评背熟，但尚未做过任何关联题校验（0/{p['total_questions']}题）"
            severity = 1
        if reason:
            false_confidence_traps.append({
                "kp_id": p["kp_id"],
                "title": p["title"],
                "chapter_title": p["chapter_title"],
                "is_high_priority": p["is_high_priority"],
                "source_ref": p["source_ref"],
                "weighted": p["weighted"],
                "quiz_score": p["quiz_score"],
                "attempted_questions": p["attempted_questions"],
                "total_questions": p["total_questions"],
                "wrong_question_ids": p["wrong_question_ids"],
                "reason": reason,
                "severity": severity,
                "exam_trap": p["exam_trap"],
            })
    false_confidence_traps.sort(key=lambda x: (-x["severity"], x["weighted"], -len(x["wrong_question_ids"])))

    # Weakest high-priority & other points
    weak_high = [p for p in high_pts if not p["is_fully_mastered"]]
    weak_high.sort(key=lambda x: (x["weighted"], -len(x["wrong_question_ids"]), x["attempted_questions"]))

    weak_other = [p for p in evaluated_points if (not p["is_high_priority"]) and (not p["is_fully_mastered"])]
    weak_other.sort(key=lambda x: (x["weighted"], -len(x["wrong_question_ids"]), x["attempted_questions"]))

    # Wrong questions details
    wrong_q_details: List[Dict[str, Any]] = []
    for q in questions:
        qid = q.get("id", "")
        rec = quiz_stats.get(qid)
        last_sc = float(rec.get("lastScore", 0) or 0) if isinstance(rec, dict) else None
        is_wrong = bool(wrong_ids_map.get(qid)) or (isinstance(rec, dict) and (rec.get("attempts") or 0) > 0 and last_sc is not None and last_sc < 0.8)
        if not is_wrong:
            continue
        leaf_ids = q_leaf_kps.get(qid, [])
        is_high_q = any(point_info[pid]["is_high"] for pid in leaf_ids if pid in point_info)
        ans_val = q.get("answer", "")
        if isinstance(ans_val, list):
            ans_str = ", ".join(str(x) for x in ans_val)
        else:
            ans_str = str(ans_val)
        wrong_q_details.append({
            "id": qid,
            "type": q.get("type", ""),
            "type_label": q.get("type_label", q.get("type", "")),
            "origin": q.get("origin", "ai_generated"),
            "is_high_priority": is_high_q,
            "kp_ids": leaf_ids,
            "kp_titles": [point_info[pid]["title"] for pid in leaf_ids if pid in point_info],
            "stem": str(q.get("stem", ""))[:260],
            "answer": ans_str[:220],
            "attempts": int(rec.get("attempts", 0)) if isinstance(rec, dict) else 0,
            "last_score_pct": int(round(last_sc * 100)) if last_sc is not None else 0,
        })
    wrong_q_details.sort(key=lambda x: (not x["is_high_priority"], x["origin"] != "source", x["last_score_pct"]))

    # Build prioritized study plan recommendations
    plan: List[str] = []
    if false_confidence_traps:
        top_fc = "、".join(t["title"] for t in false_confidence_traps[:3])
        plan.append(f"【第一优先 · 纠正假熟练】先攻克 {len(false_confidence_traps)} 个自评背熟但刷题暴露漏洞的考点（重点：{top_fc}），用形象类比重新讲透并重做关联错题。")
    if weak_high:
        top_wh = "、".join(p["title"] for p in weak_high[:3])
        plan.append(f"【第二优先 · 突击大纲重点】还有 {len(weak_high)} 个重点考点未达 100% 熟练（最薄弱：{top_wh}），建议逐个由浅入深串讲 + 立刻刷对应小点题。")
    if wrong_q_details:
        plan.append(f"【第三优先 · 清空错题本】当前共有 {len(wrong_q_details)} 道错题，优先复盘其中的资料原题与大纲重点题，总结固定解题套路。")
    if not plan:
        plan.append("【考前冲刺状态极佳】所有已跟踪考点均表现稳定！建议在「练习卷」按预测出题逻辑限时模考 1-2 套保持手感。")

    latest_exam = exam_records[0] if exam_records else None
    return {
        "ok": True,
        "data_file": str(path),
        "overall_summary": {
            "course_name": meta.get("course_name", ""),
            "school_or_region": meta.get("school_or_region", ""),
            "weights": {"self": w_self_pct, "quiz": 100 - w_self_pct},
            "total_points": total_pts,
            "fully_mastered_count": mastered_count,
            "self_confirmed_count": self_count,
            "overall_weighted_pct": overall_weighted,
            "high_priority_count": len(high_pts),
            "high_priority_mastered_count": high_mastered,
            "high_priority_weighted_pct": high_weighted,
            "practiced_questions": len(quiz_stats),
            "total_questions": len(questions),
            "wrong_question_count": len(wrong_q_details),
            "exam_attempts": len(exam_records),
            "latest_exam": latest_exam,
        },
        "false_confidence_traps": false_confidence_traps[:top_k],
        "weakest_high_priority_points": weak_high[:top_k],
        "weakest_other_points": weak_other[:top_k],
        "wrong_questions_detail": wrong_q_details[: max(12, top_k)],
        "recommended_study_plan": plan,
    }


# =====================================================================
# Zero-Dependency Stdio MCP Server (JSON-RPC 2.0)
# =====================================================================

MCP_TOOLS = [
    {
        "name": "scan_input_folders",
        "description": (
            "FIRST tool to call when a student asks to build a final-exam review software! "
            "Automatically scans the plugin/workspace '重点/' (highlights/outline) and '知识点/' (full course materials) folders, "
            "lists all uploaded file paths, and auto-detects source_type ('full_plus_outline', 'full', 'highlights_or_outline', or 'empty') "
            "so the AI skips asking redundant questions when files are already sorted into those folders."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "root_dir": {
                    "type": "string",
                    "description": "Optional custom root directory containing 重点/ and 知识点/ folders. Leave empty to auto-detect workspace & plugin folders.",
                }
            },
        },
    },
    {
        "name": "init_course",
        "description": (
            "Initialize a new final-exam review software project JSON. "
            "Call this right after the student answers whether the material is full/highlights, "
            "their university/region (if full), and exam blueprint/question types."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "data_file": {"type": "string", "description": "Path to course_data.json (or project directory)."},
                "course_name": {"type": "string", "description": "Name of the university course."},
                "source_type": {
                    "type": "string",
                    "enum": ["full", "highlights", "outline_only", "full_plus_outline"],
                    "description": (
                        "Material type: 'full' (full course notes), 'highlights' (detailed key highlights), "
                        "'outline_only' (only syllabus/outline topics without detailed text -> requires web search), "
                        "'full_plus_outline' (both full notes and outline/highlights -> mark high priority & weight exam questions)."
                    ),
                },
                "school_or_region": {"type": "string", "description": "Student's university name or region (optional)."},
                "exam_notes": {"type": "string", "description": "Scoring points, exam focus, or style notes."},
                "target_papers": {"type": "integer", "default": 10, "description": "Target practice paper count (default 10)."},
                "self_weight": {"type": "integer", "default": 40, "description": "Self-reported mastery weight % (default 40, quiz weight is 100 - self_weight)."},
                "primary_lang": {"type": "string", "enum": ["zh", "en"], "default": "zh", "description": "Primary language of the course materials ('en' for English-taught courses like University of Aberdeen, 'zh' for Chinese courses)."},
                "glossary": {
                    "type": "array",
                    "description": "Optional offline EN-ZH bilingual terminology dictionary [{en, zh}] for instant selection translation.",
                    "items": {"type": "object", "properties": {"en": {"type": "string"}, "zh": {"type": "string"}}},
                },
                "formulas": {
                    "type": "array",
                    "description": "Optional master list of ALL highlight-covered course formulas [{name, formula, meaning, chapter_id?, kp_id?, tr?: {name, meaning}}] displayed in the Quick Cram Sheet (知识速记区).",
                    "items": {"type": "object", "properties": {"name": {"type": "string"}, "formula": {"type": "string"}, "meaning": {"type": "string"}, "chapter_id": {"type": "string"}, "kp_id": {"type": "string"}, "tr": {"type": "object"}}},
                },
                "paper_patterns": {
                    "type": "array",
                    "description": (
                        "Optional list of 2-5 predicted ordered exam paper blueprints based on student's exam structure & highlights. "
                        "Each pattern: {id, name, description, tr?: {name, description}, slots: [{type, label?, count, points_each, chapter_ids?, topic_ids?, kp_ids?, focus_note, tr?: {focus_note}}]}. "
                        "Used by Mock Exam to assemble realistic ordered papers following predicted topic progression."
                    ),
                    "items": {"type": "object"},
                },
                "exam_blueprint": {
                    "type": "array",
                    "description": "Exam question structure per paper. Omit to use default (选择题15×2 + 名词解释5×4 + 主观题5×10).",
                    "items": {
                        "type": "object",
                        "properties": {
                            "type": {"type": "string", "description": "Question type key (single_choice, multiple_choice, true_false, fill_blank, term_definition, subjective, or custom)."},
                            "label": {"type": "string", "description": "Display label in Chinese."},
                            "count_per_paper": {"type": "integer"},
                            "points_each": {"type": "number"},
                        },
                        "required": ["type", "label", "count_per_paper", "points_each"],
                    },
                },
            },
            "required": ["data_file", "course_name", "source_type"],
        },
    },
    {
        "name": "upsert_chapter",
        "description": (
            "Add or update one Chapter (大章 -> 大点 -> 小点) into the course visual knowledge base. "
            "Call once per chapter to avoid context truncation. Include visuals (mindmap, flowchart, comparison_table, timeline, animation_steps, svg, cards) so content never clumps into walls of text."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "data_file": {"type": "string", "description": "Path to course_data.json."},
                "chapter": {
                    "type": "object",
                    "description": "Chapter object with id, title, overview, priority? ('high'|'normal'), tr? ({title, overview}), visuals[], and topics[{id, title, summary, priority?, tr?, visuals[], points[{id, title, source_ref?, intuition?, content, cram_note?, formulas? ([{name, formula, meaning, tr?}]), priority?, keywords[], memory_hook, exam_trap, solution_method?, tr? ({title, source_ref?, intuition?, content, cram_note?, keywords[], memory_hook, solution_method, exam_trap}), visual}]}].",
                    "required": ["id", "title", "topics"],
                },
            },
            "required": ["data_file", "chapter"],
        },
    },
    {
        "name": "append_questions",
        "description": (
            "Append a batch of questions (original questions from student material with origin='source', or strictly in-syllabus AI-generated questions with origin='ai_generated'). "
            "Every question MUST bind kp_ids to valid knowledge point IDs. Returns exact remaining question counts needed to reach 10 practice papers."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "data_file": {"type": "string", "description": "Path to course_data.json."},
                "questions": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "id": {"type": "string"},
                            "type": {"type": "string"},
                            "type_label": {"type": "string"},
                            "grading_mode": {"type": "string", "enum": ["auto", "rubric"]},
                            "origin": {"type": "string", "enum": ["source", "web_sourced", "ai_generated"]},
                            "chapter_id": {"type": "string"},
                            "topic_id": {"type": "string"},
                            "kp_ids": {"type": "array", "items": {"type": "string"}},
                            "stem": {"type": "string"},
                            "options": {"type": "array", "items": {"type": "string"}},
                            "answer": {},
                            "scoring_points": {"type": "array", "items": {"type": "string"}},
                            "explanation": {"type": "string"},
                            "points": {"type": "number"},
                            "tr": {
                                "type": "object",
                                "description": "Optional EN<->ZH translation companion object {stem, options[], answer, scoring_points[], explanation} for global & per-question translation.",
                            },
                        },
                        "required": ["type", "kp_ids", "stem", "answer"],
                    },
                },
            },
            "required": ["data_file", "questions"],
        },
    },
    {
        "name": "get_status",
        "description": (
            "Check course build progress: chapter/topic/point counts, valid kp_ids list, question counts vs 10-paper targets, missing visuals, and uncovered knowledge points."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "data_file": {"type": "string", "description": "Path to course_data.json."},
            },
            "required": ["data_file"],
        },
    },
    {
        "name": "validate_and_build",
        "description": (
            "Validate knowledge coverage, kp_id bindings, visual blocks, and 10-paper question volume, then compile into a single self-contained PC & Mobile responsive offline HTML review software."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "data_file": {"type": "string", "description": "Path to course_data.json."},
                "output_html": {"type": "string", "description": "Optional output HTML file path."},
                "allow_partial": {"type": "boolean", "default": False, "description": "Set true only for preview builds before 10-paper target is met."},
            },
            "required": ["data_file"],
        },
    },
    {
        "name": "analyze_study_feedback",
        "description": (
            "TUTOR MODE tool: Decode a student's progress sync code (or pasted diagnostic report from the generated HTML review app) "
            "and cross-reference it with course_data.json (chapters, high-priority highlights, questions). "
            "Returns exact overall & highlight mastery %, false-confidence traps (self-confirmed yet failing quizzes), "
            "weakest high-priority points, wrong question details, and a prioritized tutoring plan."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "data_file": {"type": "string", "description": "Path to course_data.json."},
                "sync_code": {
                    "type": "string",
                    "description": "The student's Base64 progress sync code, raw state JSON, or pasted diagnostic report containing 'SYNC_CODE: ...'.",
                },
                "top_k": {
                    "type": "integer",
                    "default": 8,
                    "description": "Maximum number of weakest points / traps to return in detail (default 8).",
                },
            },
            "required": ["data_file", "sync_code"],
        },
    },
]


def _dispatch_mcp_tool(name: str, args: Dict[str, Any]) -> Dict[str, Any]:
    if name == "scan_input_folders":
        return op_scan_input_folders(root_dir=args.get("root_dir"))
    if name == "init_course":
        return op_init_course(
            data_file=args["data_file"],
            course_name=args["course_name"],
            source_type=args.get("source_type", "full"),
            school_or_region=args.get("school_or_region", ""),
            exam_notes=args.get("exam_notes", ""),
            exam_blueprint=args.get("exam_blueprint"),
            target_papers=int(args.get("target_papers", 10)),
            self_weight=int(args.get("self_weight", 40)),
            primary_lang=args.get("primary_lang", "zh"),
            glossary=args.get("glossary"),
            formulas=args.get("formulas"),
            paper_patterns=args.get("paper_patterns"),
        )
    if name == "upsert_chapter":
        return op_upsert_chapter(data_file=args["data_file"], chapter=args["chapter"])
    if name == "append_questions":
        return op_append_questions(data_file=args["data_file"], questions_batch=args["questions"])
    if name == "get_status":
        return op_get_status(data_file=args["data_file"])
    if name == "validate_and_build":
        return op_validate_and_build(
            data_file=args["data_file"],
            output_html=args.get("output_html"),
            allow_partial=bool(args.get("allow_partial", False)),
        )
    if name == "analyze_study_feedback":
        return op_analyze_study_feedback(
            data_file=args["data_file"],
            sync_code=args["sync_code"],
            top_k=int(args.get("top_k", 8)),
        )
    raise ValueError(f"Unknown tool: {name}")


def _read_mcp_message(stdin_buf) -> Tuple[Optional[Dict[str, Any]], bool]:
    """Reads either newline-delimited JSON or Content-Length framed JSON. Returns (msg, used_content_length)."""
    while True:
        line = stdin_buf.readline()
        if not line:
            return None, False
        stripped = line.strip()
        if not stripped:
            continue
        if stripped.lower().startswith(b"content-length:"):
            length = int(stripped.split(b":", 1)[1].strip())
            # Read remaining headers until empty line
            while True:
                hdr = stdin_buf.readline()
                if not hdr or hdr.strip() == b"":
                    break
            body = stdin_buf.read(length)
            return json.loads(body.decode("utf-8")), True
        return json.loads(stripped.decode("utf-8")), False


def _write_mcp_message(stdout_buf, payload: Dict[str, Any], use_content_length: bool) -> None:
    raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    if use_content_length:
        header = f"Content-Length: {len(raw)}\r\n\r\n".encode("ascii")
        stdout_buf.write(header + raw)
    else:
        stdout_buf.write(raw + b"\n")
    stdout_buf.flush()


def run_mcp_server() -> None:
    stdin_buf = sys.stdin.buffer
    stdout_buf = sys.stdout.buffer
    while True:
        try:
            msg, use_cl = _read_mcp_message(stdin_buf)
        except Exception as exc:
            sys.stderr.write(f"[finalsolu-mcp] read error: {exc}\n")
            sys.stderr.flush()
            break
        if msg is None:
            break

        method = msg.get("method")
        req_id = msg.get("id")
        params = msg.get("params") or {}

        # Notifications have no id -> no response required
        if req_id is None:
            continue

        try:
            if method == "initialize":
                proto = params.get("protocolVersion") or "2024-11-05"
                result = {
                    "protocolVersion": proto,
                    "capabilities": {"tools": {}},
                    "serverInfo": {"name": "finalsolu-exam-builder", "version": "1.0.0"},
                }
            elif method == "ping":
                result = {}
            elif method == "tools/list":
                result = {"tools": MCP_TOOLS}
            elif method == "tools/call":
                tool_name = params.get("name", "")
                tool_args = params.get("arguments") or {}
                try:
                    tool_res = _dispatch_mcp_tool(tool_name, tool_args)
                    is_err = (tool_res.get("ok") is False)
                    result = {
                        "content": [{"type": "text", "text": json.dumps(tool_res, ensure_ascii=False, indent=2)}],
                        "isError": is_err,
                    }
                except Exception as exc:
                    result = {
                        "content": [{"type": "text", "text": json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False)}],
                        "isError": True,
                    }
            else:
                _write_mcp_message(
                    stdout_buf,
                    {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": f"Method not found: {method}"}},
                    use_cl,
                )
                continue

            _write_mcp_message(stdout_buf, {"jsonrpc": "2.0", "id": req_id, "result": result}, use_cl)
        except Exception as exc:
            _write_mcp_message(
                stdout_buf,
                {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32603, "message": str(exc)}},
                use_cl,
            )


# =====================================================================
# CLI Interface
# =====================================================================

def _load_json_arg(path_or_json: str) -> Any:
    p = Path(path_or_json)
    if p.is_file():
        return json.loads(p.read_text(encoding="utf-8"))
    return json.loads(path_or_json)


def main(argv: Optional[List[str]] = None) -> int:
    if argv is None:
        argv = sys.argv[1:]
    if "--mcp" in argv:
        run_mcp_server()
        return 0

    parser = argparse.ArgumentParser(
        prog="exam_tool.py",
        description="FinalSolu-Exam CLI & MCP Engine (Zero-dependency Python 3)",
    )
    parser.add_argument("--mcp", action="store_true", help="Run as a stdio MCP JSON-RPC server")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_scan = sub.add_parser("scan-inputs", help="Scan 重点/ and 知识点/ drop folders and auto-detect source_type")
    p_scan.add_argument("--root", default=None, help="Optional root folder containing 重点/ and 知识点/")

    p_init = sub.add_parser("init", help="Initialize a new course_data.json project")
    p_init.add_argument("--data", required=True, help="Path to course_data.json or project dir")
    p_init.add_argument("--course", required=True, help="Course name")
    p_init.add_argument("--source-type", choices=["full", "highlights", "outline_only", "full_plus_outline"], default="full")
    p_init.add_argument("--school", default="", help="University name or region")
    p_init.add_argument("--notes", default="", help="Exam notes / scoring focus")
    p_init.add_argument("--blueprint", default=None, help="JSON file or inline JSON array of exam_blueprint")
    p_init.add_argument("--target-papers", type=int, default=10)
    p_init.add_argument("--self-weight", type=int, default=40)
    p_init.add_argument("--primary-lang", choices=["zh", "en"], default="zh")
    p_init.add_argument("--glossary", default=None, help="Optional JSON file/array of [{en, zh}] terms")
    p_init.add_argument("--formulas", default=None, help="Optional JSON file/array of formula objects")
    p_init.add_argument("--patterns", default=None, help="Optional JSON file/array of ordered exam paper_patterns")

    p_ch = sub.add_parser("add-chapter", help="Upsert one chapter JSON into course_data.json")
    p_ch.add_argument("--data", required=True)
    p_ch.add_argument("--file", required=True, help="Path to chapter JSON file (or inline JSON)")

    p_q = sub.add_parser("add-questions", help="Append a batch of questions JSON array into course_data.json")
    p_q.add_argument("--data", required=True)
    p_q.add_argument("--file", required=True, help="Path to questions JSON file (or inline JSON)")

    p_st = sub.add_parser("status", help="Inspect knowledge & 10-paper question bank progress")
    p_st.add_argument("--data", required=True)

    p_bld = sub.add_parser("build", help="Validate and compile single-file HTML review software")
    p_bld.add_argument("--data", required=True)
    p_bld.add_argument("--out", default=None, help="Output HTML file path")
    p_bld.add_argument("--template", default=None, help="Optional path to app_template.html")
    p_bld.add_argument("--allow-partial", action="store_true", help="Build preview HTML even if 10-paper target is incomplete")

    p_fb = sub.add_parser("analyze-feedback", help="Analyze student's HTML sync code + course_data.json for AI tutoring")
    p_fb.add_argument("--data", required=True, help="Path to course_data.json")
    p_fb.add_argument("--sync-code", default=None, help="Base64 sync code or diagnostic text containing SYNC_CODE:")
    p_fb.add_argument("--sync-file", default=None, help="Optional file path containing the sync code or diagnostic report")
    p_fb.add_argument("--top-k", type=int, default=8)

    args = parser.parse_args(argv)
    try:
        if args.cmd == "scan-inputs":
            res = op_scan_input_folders(root_dir=args.root)
        elif args.cmd == "init":
            bp = _load_json_arg(args.blueprint) if args.blueprint else None
            gl = _load_json_arg(args.glossary) if args.glossary else None
            fm = _load_json_arg(args.formulas) if args.formulas else None
            pt = _load_json_arg(args.patterns) if args.patterns else None
            res = op_init_course(
                data_file=args.data,
                course_name=args.course,
                source_type=args.source_type,
                school_or_region=args.school,
                exam_notes=args.notes,
                exam_blueprint=bp,
                target_papers=args.target_papers,
                self_weight=args.self_weight,
                primary_lang=args.primary_lang,
                glossary=gl,
                formulas=fm,
                paper_patterns=pt,
            )
        elif args.cmd == "add-chapter":
            ch_obj = _load_json_arg(args.file)
            res = op_upsert_chapter(args.data, ch_obj)
        elif args.cmd == "add-questions":
            q_list = _load_json_arg(args.file)
            res = op_append_questions(args.data, q_list)
        elif args.cmd == "status":
            res = op_get_status(args.data)
        elif args.cmd == "build":
            res = op_validate_and_build(
                data_file=args.data,
                output_html=args.out,
                template_path=args.template,
                allow_partial=args.allow_partial,
            )
        elif args.cmd == "analyze-feedback":
            sc_text = args.sync_code
            if not sc_text and args.sync_file:
                sc_text = Path(args.sync_file).read_text(encoding="utf-8")
            if not sc_text:
                raise ValueError("Provide either --sync-code or --sync-file.")
            res = op_analyze_study_feedback(
                data_file=args.data,
                sync_code=sc_text,
                top_k=args.top_k,
            )
        else:
            raise ValueError(f"Unknown command: {args.cmd}")

        # Ensure UTF-8 print on Windows consoles
        if hasattr(sys.stdout, "reconfigure"):
            sys.stdout.reconfigure(encoding="utf-8")
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0 if res.get("ok", True) else 2
    except Exception as exc:
        if hasattr(sys.stderr, "reconfigure"):
            sys.stderr.reconfigure(encoding="utf-8")
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False, indent=2), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
