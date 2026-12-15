"""과제·프로젝트 폴더의 기록에서 블로그용 '사실 | 출처' 표를 뽑는다.

사용법 (my-blog 폴더에서):
    python -I .claude/skills/blog-fact-sheet/scripts/fact_sheet.py <과제 폴더> [출력 파일]

- 읽는 파일: 폴더 맨 위 *.md, docs/·_workspace/·.claude/ 아래 *.md, eval/results/*_summary.md
  (runs/·node_modules/·.git/·대용량 결과 폴더는 건너뜀)
- 뽑는 것: ① 마크다운 표의 각 행 ② 날짜(YYYY-MM-DD)가 들어간 줄 ③ [추측]·[미확인]·미확인·실패 표시가 있는 줄
  ④ 그 폴더의 git 커밋 기록(날짜·메시지, 모든 브랜치)
- 줄마다 `파일:줄번호`를 붙인다. 글에 쓸 사실은 이 표에서 고르고, 출처 줄을 다시 열어 확인한다.
- 출력 파일을 주지 않으면 화면에 쓴다. 한 파일에서 너무 많이 나오면 앞부분만 남기고 생략 수를 적는다.
"""
import re
import subprocess
import sys
from pathlib import Path

for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

SKIP_DIRS = {"runs", "node_modules", ".git", "__pycache__", ".pytest_cache", "venv", ".venv"}
DATE = re.compile(r"20\d\d-\d\d-\d\d")
FLAG = re.compile(r"\[추측\]|\[미확인\]|미확인|실패|오류|버그|막힘|미해결")
SEP = re.compile(r"^\|\s*:?-{2,}")
MAX_PER_FILE = 120


def target_files(root: Path):
    files = sorted(root.glob("*.md"))
    for sub in ("docs", "_workspace", ".claude"):
        d = root / sub
        if d.is_dir():
            files += sorted(p for p in d.rglob("*.md") if not (SKIP_DIRS & set(p.relative_to(root).parts)))
    res = root / "eval" / "results"
    if res.is_dir():
        files += sorted(res.glob("*_summary.md"))
    return files


def scan(path: Path, root: Path):
    rel = path.relative_to(root).as_posix()
    try:
        lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError as e:
        return [f"- (읽기 실패) `{rel}`: {e}"]
    out, heading = [], ""
    for i, raw in enumerate(lines, 1):
        line = raw.strip()
        if line.startswith("#"):
            heading = line.lstrip("# ").strip()
            continue
        if not line or SEP.match(line):
            continue
        kinds = []
        if line.startswith("|"):
            kinds.append("표")
        if DATE.search(line):
            kinds.append("날짜")
        if FLAG.search(line):
            kinds.append("주의")
        if kinds:
            text = line if len(line) <= 300 else line[:300] + " …(잘림)"
            where = f" · {heading}" if heading else ""
            out.append(f"- [{'/'.join(kinds)}] `{rel}:{i}`{where} — {text}")
    if len(out) > MAX_PER_FILE:
        n = len(out) - MAX_PER_FILE
        out = out[:MAX_PER_FILE] + [f"- … `{rel}`에서 {n}줄 더 있음(파일을 직접 열어 확인)"]
    return out


def git_log(root: Path):
    try:
        top = subprocess.run(["git", "rev-parse", "--show-toplevel"], cwd=root,
                             capture_output=True, text=True, encoding="utf-8")
        if top.returncode != 0:
            return ["- git 저장소가 아님"]
        r = subprocess.run(["git", "log", "--all", "--date=short", "--format=%ad %h %s", "--", "."],
                           cwd=root, capture_output=True, text=True, encoding="utf-8")
        rows = [f"- {l}" for l in r.stdout.splitlines()[:80]]
        return rows or ["- 이 폴더의 커밋 없음(아직 커밋하지 않았거나 다른 저장소)"]
    except FileNotFoundError:
        return ["- git 명령 없음"]


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    root = Path(sys.argv[1]).resolve()
    if not root.is_dir():
        sys.exit(f"폴더가 없음: {root}")
    parts = [f"# 사실 표: {root.name}", "",
             "> 자동 추출본. 글에 쓰기 전에 출처 줄을 열어 문맥(누가 했는지, 해결됐는지)을 확인한다.", "",
             "## git 커밋 기록 (모든 브랜치)", *git_log(root), ""]
    for f in target_files(root):
        rows = scan(f, root)
        if rows:
            parts += [f"## {f.relative_to(root).as_posix()}", *rows, ""]
    text = "\n".join(parts)
    if len(sys.argv) > 2:
        Path(sys.argv[2]).write_text(text, encoding="utf-8")
        print(f"저장: {sys.argv[2]} ({len(text.splitlines())}줄)")
    else:
        print(text)


if __name__ == "__main__":
    main()
