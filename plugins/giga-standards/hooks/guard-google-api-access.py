#!/usr/bin/env python3
"""PreToolUse guard: agents reach Google Cloud through MCP servers or Google's SDKs.

Denies a Bash command that pairs an HTTP client with a Google API host or mints
an access token, and a scratch script that does the same. Repo source is never touched.
"""
import json
import os
import re
import sys

HOST = r"[a-z0-9.-]*\.(?:googleapis\.com|firebaseio\.com)"
HOST_RE = re.compile(HOST, re.I)
URL_RE = re.compile(r"https?://(" + HOST + r")", re.I)
CLIENT_RE = re.compile(
    r"\b(?:curl|wget|httpie|xh|urllib|axios|AuthorizedSession)\b"
    r"|\brequests\.(?:get|post|put|patch|delete|request|Session)\b"
    r"|\bhttp\.client\b|\bfetch\(|\bgot\(",
    re.I,
)
FILE_CLIENT_RE = re.compile(CLIENT_RE.pattern + r"|\bgoogle\.auth\.transport\.requests\b", re.I)
REDIRECT_RE = re.compile(r"(?:>>?|\btee\s+(?:-\w+\s+)*)\s*['\"]?([^\s'\">|;&<]+)")
INTERPRETERS = {"node", "bash", "sh", "zsh", "ruby", "perl", "deno", "bun", "uv", "uvx", "npx", "tsx", "ts-node"}
NON_REQUEST_CMDS = {"git", "gh", "echo", "printf"}
HEREDOC_RE = re.compile(r"<<(-?)\s*(['\"]?)([A-Za-z_][A-Za-z0-9_]*)\2")
ASSIGN_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*=")
SEARCH_CMDS = {"grep", "egrep", "fgrep", "rg", "ag", "ack"}
SCRIPT_EXT = {".py", ".sh", ".bash", ".zsh", ".js", ".mjs", ".cjs", ".ts", ".rb", ""}
TOKEN_MARK = "print-access-token"


def deny(what: str) -> None:
    reason = (
        f"Blocked: {what}. Agents reach Google Cloud only through an MCP server or Google's SDKs, "
        "never a hand-built web request or a minted token for a Google API host. "
        "Use the gcloud / bq / firebase CLIs, a client library (firebase-admin, google-cloud-*), "
        "`uv run --with google-api-python-client` for an API with no CLI, or the Firebase MCP. "
        "App source in a repo is not affected."
    )
    print(json.dumps({"hookSpecificOutput": {
        "hookEventName": "PreToolUse",
        "permissionDecision": "deny",
        "permissionDecisionReason": reason,
    }}))


def has_google_host(text: str, pattern: re.Pattern = HOST_RE) -> bool:
    for m in pattern.finditer(text):
        host = m.group(1) if pattern.groups else m.group(0)
        if host.lower() == "fonts.googleapis.com":
            continue
        if host.lower() == "www.googleapis.com" and text[m.end():].startswith("/auth/"):
            continue
        return True
    return False


def command_words(segment: str):
    words = segment.split()
    while words and (ASSIGN_RE.match(words[0]) or words[0] in ("env", "sudo")):
        words.pop(0)
    return words


def is_interpreter(word: str) -> bool:
    name = os.path.basename(word)
    return name in INTERPRETERS or re.fullmatch(r"python[\d.]*", name) is not None


def heredoc_mode(line: str, start: int, scratchpad_dir):
    """Return 'bash', 'file' or None for the heredoc opened at line[start:]."""
    owner_segs = split_segments(re.split(r"\$\(|`", line[:start])[-1])
    words = command_words(owner_segs[-1]) if owner_segs else []
    if not words:
        return None
    if is_interpreter(words[0]):
        return "bash"
    if os.path.basename(words[0]) in ("cat", "tee"):
        m = REDIRECT_RE.search(line)
        if m and is_scratch(m.group(1), scratchpad_dir) \
                and os.path.splitext(m.group(1))[1].lower() in SCRIPT_EXT:
            return "file"
    return None


def extract_heredocs(command: str, scratchpad_dir):
    bodies, rest = [], []
    lines = command.split("\n")
    i = 0
    while i < len(lines):
        line = lines[i]
        rest.append(line)
        i += 1
        for m in HEREDOC_RE.finditer(line):
            dash, delim = m.group(1), m.group(3)
            body = []
            while i < len(lines):
                cur = lines[i]
                i += 1
                if (cur.strip() if dash else cur) == delim:
                    break
                body.append(cur)
            mode = heredoc_mode(line, m.start(), scratchpad_dir)
            if mode:
                bodies.append((mode, "\n".join(body)))
    return bodies, "\n".join(rest)


def split_segments(text: str):
    segs, buf, quote, i = [], [], None, 0
    while i < len(text):
        c = text[i]
        if quote:
            buf.append(c)
            if c == "\\" and quote == '"' and i + 1 < len(text):
                buf.append(text[i + 1])
                i += 1
            elif c == quote:
                quote = None
        elif c == "\\" and i + 1 < len(text):
            buf.append(c + text[i + 1])
            i += 1
        elif c in "'\"":
            quote = c
            buf.append(c)
        elif c in ";|&\n" and (c != "&" or text[i:i + 2] == "&&"):
            segs.append("".join(buf))
            buf = []
            if text[i:i + 2] in ("&&", "||"):
                i += 1
        else:
            buf.append(c)
        i += 1
    segs.append("".join(buf))
    return [s.strip() for s in segs if s.strip()]


def is_non_request(segment: str) -> bool:
    words = command_words(segment)
    return bool(words) and (words[0] in SEARCH_CMDS or words[0] in NON_REQUEST_CMDS)


def file_text_hit(text: str):
    if TOKEN_MARK in text:
        return "a script that mints a Google access token"
    if has_google_host(text, URL_RE) and FILE_CLIENT_RE.search(text):
        return "a script that calls a Google API host directly"
    return None


def check_bash(command: str, scratchpad_dir=None):
    command = re.sub(r"\\\r?\n", " ", command)
    bodies, rest = extract_heredocs(command, scratchpad_dir)
    for mode, body in bodies:
        if mode == "file":
            what = file_text_hit(body)
            if what:
                return what
    units = [b for mode, b in bodies if mode == "bash"]
    units += [s for s in split_segments(rest) if not is_non_request(s)]
    for unit in units:
        if TOKEN_MARK in unit:
            return "a command that mints a Google access token"
    for unit in units:
        if has_google_host(unit) and (CLIENT_RE.search(unit) or re.match(r"\s*http\s", unit)):
            return "a command that sends a hand-built web request to a Google API host"
    return None


def new_texts(tool_name: str, tool_input: dict):
    if tool_name == "Write":
        yield tool_input.get("content")
    else:
        yield tool_input.get("new_string")
        edits = tool_input.get("edits")
        if isinstance(edits, list):
            for edit in edits:
                if isinstance(edit, dict):
                    yield edit.get("new_string")


def is_scratch(path: str, scratchpad_dir) -> bool:
    roots = [scratchpad_dir, os.environ.get("TMPDIR"), "/tmp/", "/private/tmp/", "/var/folders/"]
    if any(r and path.startswith(r) for r in roots):
        return True
    return "/scratchpad/" in path


def check_file(tool_name: str, tool_input: dict, scratchpad_dir):
    path = tool_input.get("file_path")
    if not isinstance(path, str) or not is_scratch(path, scratchpad_dir):
        return None
    if os.path.splitext(path)[1].lower() not in SCRIPT_EXT:
        return None
    for text in new_texts(tool_name, tool_input):
        if not isinstance(text, str):
            continue
        what = file_text_hit(text)
        if what:
            return "a scratch " + what[2:]
    return None


def main() -> None:
    try:
        data = json.load(sys.stdin)
        tool_name = data.get("tool_name")
        tool_input = data.get("tool_input") or {}
        if not isinstance(tool_input, dict):
            return
        if tool_name == "Bash":
            what = check_bash(str(tool_input.get("command") or ""), data.get("scratchpad_dir"))
        elif tool_name in ("Write", "Edit", "MultiEdit"):
            what = check_file(tool_name, tool_input, data.get("scratchpad_dir"))
        else:
            return
    except Exception:
        return
    if what:
        deny(what)


main()
