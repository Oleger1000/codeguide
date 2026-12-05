import re

SUPPORTED_LANGUAGES = {"python", "javascript", "typescript", "java", "cpp", "go", "unknown"}

EXTENSIONS = {
    "py": "python",
    "js": "javascript",
    "mjs": "javascript",
    "cjs": "javascript",
    "ts": "typescript",
    "tsx": "typescript",
    "jsx": "javascript",
    "java": "java",
    "cpp": "cpp",
    "cc": "cpp",
    "cxx": "cpp",
    "h": "cpp",
    "hpp": "cpp",
    "go": "go",
}

PY_DEF = re.compile(r"^(\s*)(async\s+def|def|class)\s+([A-Za-z_]\w*)")
C_DEF = re.compile(r"\b(class|struct|function|func)\s+([A-Za-z_]\w*)")
ARROW_DEF = re.compile(r"\b(?:const|let|var)\s+([A-Za-z_]\w*)\s*=\s*(?:async\s*)?\(")
CALLABLE = re.compile(r"([A-Za-z_]\w*)\s*\([^;{}]*\)\s*\{")
CONTROL = {"if", "for", "while", "switch", "catch", "else", "do", "try", "return"}


def detect_language(content: str, filename: str | None, requested: str) -> str:
    if requested and requested != "auto":
        return requested if requested in SUPPORTED_LANGUAGES else "unknown"

    if filename and "." in filename:
        ext = filename.rsplit(".", 1)[-1].lower()
        if ext in EXTENSIONS:
            return EXTENSIONS[ext]

    text = content.lower()
    scores = {
        "python": sum(token in text for token in ("def ", "import ", "print(", "self.")),
        "typescript": sum(token in text for token in ("interface ", ": string", ": number", "type ")),
        "javascript": sum(token in text for token in ("const ", "let ", "=>", "console.log")),
        "java": sum(token in text for token in ("public class", "system.out", "package ")),
        "cpp": sum(token in text for token in ("#include", "std::", "using namespace")),
        "go": sum(token in text for token in ("package main", "func ", "fmt.")),
    }
    best = max(scores, key=scores.get)
    return best if scores[best] > 0 else "unknown"


def _indent(line: str) -> int:
    return len(line) - len(line.lstrip())


def _python_blocks(lines: list[str]) -> list[dict]:
    blocks = []
    for index, line in enumerate(lines):
        match = PY_DEF.match(line)
        if not match:
            continue
        indent = len(match.group(1))
        end = len(lines)
        for next_index in range(index + 1, len(lines)):
            candidate = lines[next_index]
            if not candidate.strip():
                continue
            if _indent(candidate) <= indent and not candidate.lstrip().startswith(("#", ")", "]", "}")):
                end = next_index
                break
        kind = "class" if "class" in match.group(2) else "function"
        blocks.append(
            {
                "start_line": index + 1,
                "end_line": end,
                "kind": kind,
                "name": match.group(3),
            }
        )
    return blocks


def _braced_blocks(lines: list[str]) -> list[dict]:
    blocks = []
    seen_names = set()
    for index, line in enumerate(lines):
        match = C_DEF.search(line) or ARROW_DEF.search(line) or CALLABLE.search(line)
        if not match:
            continue
        name = next((group for group in match.groups() if group and group not in {"class", "struct", "function", "func"}), None)
        if not name or name in CONTROL or name in seen_names:
            continue
        seen_names.add(name)

        depth = 0
        opened = False
        end = len(lines)
        for next_index in range(index, len(lines)):
            depth += lines[next_index].count("{") - lines[next_index].count("}")
            opened = opened or "{" in lines[next_index]
            if opened and depth <= 0:
                end = next_index + 1
                break

        kind = "class" if re.search(r"\b(class|struct)\b", line) else "function"
        blocks.append(
            {
                "start_line": index + 1,
                "end_line": end,
                "kind": kind,
                "name": name,
            }
        )
    return blocks


def parse_blocks(code: str, language: str) -> list[dict]:
    lines = code.splitlines()
    if not lines:
        return []
    if language == "python":
        return _python_blocks(lines)
    if language in {"javascript", "typescript", "java", "cpp", "go"}:
        return _braced_blocks(lines)
    return []


def count_lines(code: str) -> int:
    return len(code.splitlines())
