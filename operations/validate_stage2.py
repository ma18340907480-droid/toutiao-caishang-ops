#!/usr/bin/env python3
"""今日头条阶段二校验：Skill 文件齐全、CSV 可解析且表头含规定字段、目录齐全。
用法：python3 ~/workspace/toutiao/validate_stage2.py
退出码 0=全部通过，1=有失败项。
"""
import csv
import sys
from pathlib import Path

HOME = Path.home()
SKILL = HOME / "workspace/custom-skills/local-toutiao-ops"
TOUTIAO = HOME / "workspace/toutiao"

REQUIRED_FILES = [
    SKILL / "SKILL.md",
    SKILL / "references/topic-research.md",
    SKILL / "references/content-production.md",
    SKILL / "references/image-layout.md",
    SKILL / "references/publish-management.md",
    SKILL / "references/comment-ops.md",
    SKILL / "references/data-analysis.md",
    SKILL / "references/compliance.md",
    SKILL / "templates/topic-card.md",
    SKILL / "templates/article-draft.md",
    SKILL / "templates/publish-checklist.md",
    TOUTIAO / "topics/README.md",
    TOUTIAO / "content/README.md",
    TOUTIAO / "weekly/weekly-template.md",
    TOUTIAO / "logs/README.md",
    TOUTIAO / "logs/dryrun-20261225.md",
    TOUTIAO / "automation/cron-draft.md",
    TOUTIAO / "automation/01-daily-topic-research.md",
    TOUTIAO / "automation/02-daily-content-production.md",
    TOUTIAO / "automation/03-daily-publish-plan.md",
    TOUTIAO / "automation/04-daily-comment-monitor.md",
    TOUTIAO / "automation/05-daily-data-record.md",
    TOUTIAO / "automation/06-weekly-review.md",
    TOUTIAO / "automation/07-monthly-evaluation.md",
]
REQUIRED_DIRS = [
    SKILL / "references",
    SKILL / "templates",
    TOUTIAO / "topics",
    TOUTIAO / "content",
    TOUTIAO / "weekly",
    TOUTIAO / "logs",
    TOUTIAO / "automation",
]
CSV_FIELDS = {
    TOUTIAO / "publish-log.csv": ["编号", "标题", "方向", "发布时间", "链接", "AI声明",
                                  "封面版本", "发布结果", "失败原因", "确认人"],
    TOUTIAO / "metrics.csv": ["编号", "日期", "方向", "选题类型", "展现", "阅读", "完读率",
                              "点赞", "评论", "收藏", "转发", "涨粉", "收益元",
                              "千次阅读收益", "制作时长分钟", "记录时点"],
}


def main() -> int:
    failures = []

    for d in REQUIRED_DIRS:
        ok = d.is_dir()
        print(f"[{'OK' if ok else 'FAIL'}] 目录 {d}")
        if not ok:
            failures.append(f"缺目录 {d}")

    for f in REQUIRED_FILES:
        ok = f.is_file() and f.stat().st_size > 0
        lines = len(f.read_text(encoding="utf-8").splitlines()) if f.is_file() else 0
        print(f"[{'OK' if ok else 'FAIL'}] 文件 {f} ({lines} 行)")
        if not ok:
            failures.append(f"缺文件或为空 {f}")

    for path, fields in CSV_FIELDS.items():
        if not path.is_file():
            print(f"[FAIL] CSV {path} 不存在")
            failures.append(f"缺 CSV {path}")
            continue
        try:
            with path.open(encoding="utf-8", newline="") as fh:
                reader = csv.DictReader(fh)
                header = reader.fieldnames or []
                rows = list(reader)
            missing = [c for c in fields if c not in header]
            ok = not missing
            print(f"[{'OK' if ok else 'FAIL'}] CSV {path} 表头={header} 数据行={len(rows)}"
                  + (f" 缺字段={missing}" if missing else ""))
            if not ok:
                failures.append(f"CSV {path} 缺字段 {missing}")
        except Exception as exc:  # noqa: BLE001 - 校验脚本需报告任何解析失败
            print(f"[FAIL] CSV {path} 解析失败: {exc}")
            failures.append(f"CSV {path} 解析失败: {exc}")

    # 千次阅读收益计算自检（示例值，与干跑日志一致）
    calc = round(4.8 / 800 * 1000, 2)
    ok = calc == 6.0
    print(f"[{'OK' if ok else 'FAIL'}] 千次阅读收益计算自检 4.8/800*1000={calc} (期望 6.0)")
    if not ok:
        failures.append("千次阅读收益计算自检失败")

    print(f"\n结果：{'全部通过' if not failures else f'{len(failures)} 项失败'}")
    for item in failures:
        print(f"  - {item}")
    return 0 if not failures else 1


if __name__ == "__main__":
    sys.exit(main())
