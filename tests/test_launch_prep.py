#!/usr/bin/env python3
"""账号启动准备完整性检查（2026-12-25）"""
import glob, os, sys
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
fails=[]; n=0
def check(name,cond):
    global n; n+=1
    print(('PASS ' if cond else 'FAIL ')+name)
    if not cond: fails.append(name)
def read(p): return open(os.path.join(ROOT,p)).read()
brand=read('operations/brand-plan-20261225.md')
for k in ['财商明白局','普通人算账局','钱袋子明白说','一句话内容定位','核心受众','头像','主页视觉']:
    check(f'品牌方案含{k}',k in brand)
reg=read('operations/registration-checklist-20261225.md')
for k in ['用户亲手','不索取','异常分支','创作者计划']:
    check(f'注册清单含{k}',k in reg)
for i in range(1,11):
    p=f'operations/review-10-20261225/review-{i:02d}.md'
    check(f'审核文件{i:02d}存在',os.path.exists(os.path.join(ROOT,p)))
    t=read(p)
    for k in ['20分制质量评分','合规风险','AI标识建议','NOT_VERIFIED','最终发布建议','正文全文','信息来源']:
        check(f'审核{i:02d}含{k}',k in t)
    for img in [f'operations/content/covers/cover-{i:02d}.png',f'operations/content/images/img-{i:02d}a.png',f'operations/content/images/img-{i:02d}b.png']:
        check(f'图片{img}',os.path.exists(os.path.join(ROOT,img)) and os.path.getsize(os.path.join(ROOT,img))>1000)
check('图片检查清单存在',os.path.exists(os.path.join(ROOT,'operations/review-10-20261225/image-check-20261225.md')))
for i in [1,3]:
    f=sorted(glob.glob(os.path.join(ROOT,f'operations/content/{i:02d}-*.md')))[0]
    t=open(f).read()
    check(f'0{i}补源记录且NOT_VERIFIED解除','启动准备补源记录' in t and '原 NOT_VERIFIED 解除' in t)
    check(f'0{i}含官方链接',('pbc.gov.cn' in t) or ('gov.cn' in t))
print(f'\n{n-len(fails)}通过/{len(fails)}失败')
sys.exit(1 if fails else 0)
