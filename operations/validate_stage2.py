#!/usr/bin/env python3
"""仓库结构校验（2026-12-25 整改：改为仓库相对路径，不再硬编码本机目录）。
用法：在仓库根目录运行 python3 operations/validate_stage2.py
退出码 0=全部通过，1=有失败项。
"""
import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "skill"
OPS = ROOT / "operations"

REQUIRED_FILES = [
    SKILL / "SKILL.md",
    *[SKILL / "references" / n for n in
      ["topic-research.md", "content-production.md", "image-layout.md",
       "publish-management.md", "comment-ops.md", "data-analysis.md", "compliance.md"]],
    *[SKILL / "templates" / n for n in
      ["topic-card.md", "article-draft.md", "publish-checklist.md"]],
    OPS / "topics/README.md", OPS / "content/README.md",
    OPS / "weekly/weekly-template.md", OPS / "logs/README.md",
    OPS / "logs/dryrun-20261225.md", OPS / "automation/cron-draft.md",
    OPS / "experiment-design.md",
    *[OPS / "automation" / n for n in
      ["01-daily-topic-research.md", "02-daily-content-production.md",
       "03-daily-publish-plan.md", "04-daily-comment-monitor.md",
       "05-daily-data-record.md", "06-weekly-review.md", "07-monthly-evaluation.md"]],
]
CSV_FIELDS = {
    OPS / "publish-log.csv": ["幂等键", "选题编号", "编号", "标题", "方向", "内容版本",
                              "发布时间", "链接", "AI声明", "封面版本", "发布结果",
                              "失败原因", "确认人"],
    OPS / "metrics.csv": ["幂等键", "编号", "日期", "方向", "选题类型", "展现", "阅读",
                          "完读率", "点赞", "评论", "收藏", "转发", "涨粉", "收益元",
                          "千次阅读收益", "制作时长分钟", "记录时点"],
}


def main() -> int:
    failures = []
    for f in REQUIRED_FILES:
        ok = f.is_file() and f.stat().st_size > 0
        print(f"[{'OK' if ok else 'FAIL'}] 文件 {f.relative_to(ROOT)}")
        if not ok:
            failures.append(f"缺文件或为空 {f}")
    for path, fields in CSV_FIELDS.items():
        try:
            with path.open(encoding="utf-8", newline="") as fh:
                reader = csv.DictReader(fh)
                header, rows = reader.fieldnames or [], list(reader)
            missing = [c for c in fields if c not in header]
            keys = [r.get("幂等键", "") for r in rows if r.get("幂等键")]
            dup = len(keys) != len(set(keys))
            ok = not missing and not dup
            print(f"[{'OK' if ok else 'FAIL'}] CSV {path.name} 表头={header} 数据行={len(rows)}"
                  + (f" 缺字段={missing}" if missing else "")
                  + (" 幂等键重复!" if dup else ""))
            if not ok:
                failures.append(f"CSV {path.name} 问题 missing={missing} dup={dup}")
        except Exception as exc:  # noqa: BLE001
            print(f"[FAIL] CSV {path.name} 解析失败: {exc}")
            failures.append(str(exc))
    calc = round(4.8 / 800 * 1000, 2)
    print(f"[{'OK' if calc == 6.0 else 'FAIL'}] 千次阅读收益自检 4.8/800*1000={calc}")
    if calc != 6.0:
        failures.append("千次阅读收益计算自检失败")
    print(f"\n结果：{'全部通过' if not failures else f'{len(failures)} 项失败'}")
    return 0 if not failures else 1


if __name__ == "__main__":
    sys.exit(main())
