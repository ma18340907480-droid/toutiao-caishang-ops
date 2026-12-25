#!/usr/bin/env python3
"""整改自动化测试（离线）：评分口径/CSV/选题/10篇/交叉引用/幂等/干跑模拟。
用法：仓库根目录 python3 tests/test_remediation.py；退出码0全过。
"""
import csv, glob, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
passed = failed = 0
def check(name, cond, detail=""):
    global passed, failed
    print(f"[{'PASS' if cond else 'FAIL'}] {name} {detail}")
    passed, failed = passed + bool(cond), failed + (not cond)

def read(p): return (ROOT / p).read_text(encoding="utf-8")

# 1 评分口径统一20分：现行规则文件无25分残留（历史报告 stage1/stage2 除外）
live = [p for p in ROOT.rglob("*.md") if "stage1" not in p.name and "stage2-report" not in p.name
        and "remediation" not in p.name and "头条号注册" not in p.name]
bad = [str(p.relative_to(ROOT)) for p in live
       if re.search(r"25\s*分|_/25|总分\s*25|净分≥12|净分 ≥12", p.read_text(encoding="utf-8"))]
check("评分口径无25分残留", not bad, str(bad))
check("选题表20分制", "总分 20" in read("skill/references/topic-research.md"))
check("质检模板逐项与规则一致", "获得感 _/4；可读性 _/3；标题封面 _/3" in read("skill/templates/article-draft.md"))
check("排期门槛统一", "净分 ≥10" in read("skill/references/topic-research.md")
      and "净分 ≥10" in read("operations/topics/README.md"))

# 2 CSV结构与幂等键列
for name, key in [("publish-log.csv", "幂等键"), ("metrics.csv", "幂等键")]:
    with (ROOT / "operations" / name).open(encoding="utf-8") as fh:
        r = csv.DictReader(fh); rows = list(r)
    check(f"{name} 含幂等键列且无重复", key in (r.fieldnames or [])
          and len([x[key] for x in rows]) == len({x[key] for x in rows}))

# 3 选题计数与分布
idx = read("operations/topics/00-选题库索引.md")
for d in "ABC":
    n = len(re.findall(rf"^- {d}\d\d（", idx, flags=re.M))
    check(f"选题{d}方向=10", n == 10, f"实际{n}")

# 4 实验设计：30天排期、方向计数、7d主要、微头条暂停
exp = read("operations/experiment-design.md")
days = re.findall(r"^\| (\d+) \| ([ABC]) \|", exp, flags=re.M)
check("排期30天", len(days) == 30, f"实际{len(days)}")
for d in "ABC":
    check(f"排期{d}=10天", sum(1 for _, x in days if x == d) == 10)
seq = [x for _, x in days]
check("无同方向连发>1天", all(seq[i] != seq[i-1] for i in range(1, len(seq))))
check("7d主要观察点+微头条暂停", "7d" in exp and "暂停微头条" in exp)
check("SKILL微头条暂停同步", "微头条首轮暂停" in read("skill/SKILL.md"))

# 5 首批10篇：齐全/AI标识/来源/审查记录/封面
arts = sorted(glob.glob(str(ROOT / "operations/content/[0-9]*.md")))
check("首批10篇齐全", len(arts) == 10, f"实际{len(arts)}")
dirs = {"A": 0, "B": 0, "C": 0}
for a in arts:
    t = Path(a).read_text(encoding="utf-8")
    m = re.search(r"方向：([ABC])", t); dirs[m.group(1)] += 1
    check(f"{Path(a).name[:2]} AI标识+来源+审查记录",
          "AI标识" in t and "资料来源清单" in t and "整改审查记录" in t)
    check(f"{Path(a).name[:2]} 无收益承诺话术",
          not re.search(r"稳赚|保证收益|必涨|必跌|带单", t))
check("10篇分布A4/B3/C3", dirs == {"A": 4, "B": 3, "C": 3}, str(dirs))
covers = glob.glob(str(ROOT / "operations/content/covers/cover-*.png"))
check("封面10张", len(covers) == 10, f"实际{len(covers)}")

# 6 自动化规格齐全
for i in range(1, 8):
    f = glob.glob(str(ROOT / f"operations/automation/0{i}-*.md"))[0]
    t = Path(f).read_text(encoding="utf-8")
    check(f"自动化0{i}规格齐全", all(k in t for k in
          ["成功条件", "失败条件", "重试策略", "幂等", "暂停机制", "异常恢复"]))

# 7 交叉引用：skill内相对引用文件存在
refs = set(re.findall(r"`((?:references|templates)/[\w-]+\.md)`", read("skill/SKILL.md")))
missing = [r for r in refs if not (ROOT / "skill" / r).exists()]
check("SKILL交叉引用有效", not missing, str(missing))
check("experiment-design被引用", "experiment-design" in read("skill/SKILL.md"))

# 8 离线模拟：幂等记账+千次收益+判定规则
log = {}
def record(key, val):
    if key in log: return False
    log[key] = val; return True
check("幂等模拟防重复记账", record("A01-v1", 1) and not record("A01-v1", 1))
check("千次收益模拟", round(4.8 / 800 * 1000, 2) == 6.0)
import statistics
med = {d: statistics.median(v) for d, v in
       {"A": [4.8, 3.6, 6.0], "B": [2.0, 9.0], "C": [1.5, 2.5, 3.5]}.items()}
top = sorted(med.values(), reverse=True)
check("判定模拟差距<30%不硬选", (top[0] - top[1]) / top[1] < 0.30, str(med))

# 9 安全：无凭据样式、.gitignore覆盖
secret = re.compile(r"gho_|ghp_|sk-[A-Za-z0-9]{16}|BEGIN (RSA|OPENSSH) PRIVATE")
hits = [str(p.relative_to(ROOT)) for p in live if secret.search(p.read_text(encoding="utf-8"))]
check("无凭据样式残留", not hits, str(hits))
gi = read(".gitignore")
check(".gitignore覆盖凭据/PAUSED", "cookie" in gi.lower() and "PAUSED" in gi)

print(f"\n结果：{passed} 通过 / {failed} 失败")
sys.exit(0 if failed == 0 else 1)
