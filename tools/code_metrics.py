"""Size of a ruff-formatted chart.py, its prompt, and the views and marks in its compiled spec."""

import io
import tokenize

from PIL import Image

from tools.common import load_json, mark_name, round_dir, spec_path, units


def code_lines(source: str) -> list[str]:
    """Lines that hold code: not blank, not only a comment. Docstrings count as code."""
    keep = set()
    skip = {tokenize.COMMENT, tokenize.NL, tokenize.NEWLINE, tokenize.INDENT, tokenize.DEDENT}
    skip |= {tokenize.ENDMARKER, tokenize.ENCODING}
    for token in tokenize.generate_tokens(io.StringIO(source).readline):
        if token.type not in skip:
            keep.update(range(token.start[0], token.end[0] + 1))
    return [t.strip() for i, t in enumerate(source.split("\n"), 1) if i in keep and t.strip()]


def metrics(n: int) -> dict:
    home = round_dir(n)
    source = (home / "chart.py").read_text(encoding="utf-8").replace("\r\n", "\n")
    code = code_lines(source)
    prompt = (home / "prompt.md").read_text(encoding="utf-8")
    views = list(units(load_json(spec_path(n))))
    marks = sorted({mark_name(u) for u in views})
    width, height = Image.open(home / "chart.png").size
    return {
        "lines_total": source.count("\n"),
        "lines_code": len(code),
        "chars_total": len(source),
        "chars_code": sum(map(len, code)),
        "prompt_words": len(prompt.split()),
        "prompt_chars": len(prompt),
        "marks_used": ";".join(marks),
        "n_mark_types": len(marks),
        "n_views": len(views),
        "png_width": width,
        "png_height": height,
    }
