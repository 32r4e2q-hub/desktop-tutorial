#!/usr/bin/env python3
"""把 reference/ 下新生成的参考图提交回分支（workflow 用）。

单独成文件，避免在 YAML 里嵌套 heredoc。
"""
from __future__ import annotations

import subprocess
from pathlib import Path

BRANCH = "arena/e09bbf89-desktop-tutorial"
REF = Path("production/leibel_case/reference")


def main() -> int:
    pngs = sorted(p.name for p in REF.glob("*.png"))
    print(f"参考图产物 {len(pngs)} 张：{', '.join(pngs[:12])}{' …' if len(pngs) > 12 else ''}", flush=True)

    subprocess.run(["git", "add", "--", str(REF)], check=False)
    staged = subprocess.run(["git", "diff", "--cached", "--quiet"]).returncode != 0
    if not staged:
        print("没有新文件，跳过提交")
        return 0

    subprocess.run(["git", "commit", "-m", f"leibel_case: reference images {len(pngs)}/40"], check=False)
    for attempt in range(1, 4):
        if subprocess.run(["git", "push", "origin", f"HEAD:refs/heads/{BRANCH}"]).returncode == 0:
            print(f"已推送（第 {attempt} 次尝试）")
            return 0
        print(f"push 第 {attempt} 次被拒，rebase 后重试", flush=True)
        subprocess.run(["git", "fetch", "origin", BRANCH], check=False)
        subprocess.run(["git", "pull", "--rebase", "origin", BRANCH], check=False)
    print("push 三次均失败，请人工取回参考图", flush=True)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
