// Tiny Brain answer formatter.
// Splits an answer into plain text and code, so the UI can style code and offer "Copy Code".
// The corpus writes code inline in sentences (for example print("Hello, World!") or
// git commit -m "message"), so besides ``` fences and `backticks` this file also detects
// commands, function calls, SQL, file names, and flags inside ordinary prose.
//
// segment(text) returns a list of parts that together reproduce the text exactly:
//   { type: "text",  value }
//   { type: "code",  value, runnable }          inline code; runnable means worth copying
//   { type: "block", value, lang }              fenced ``` block
// runnableSnippets(parts) returns the distinct runnable snippets, for the code panel.
(function (root) {
  "use strict";

  // Tools that are recognised on their own, even without arguments.
  const TOOLS = new Set([
    "git", "pip", "pip3", "npm", "npx", "yarn", "pnpm", "docker", "kubectl", "terraform", "helm",
    "grep", "egrep", "rg", "awk", "sed", "jq", "curl", "wget", "rsync", "scp", "ssh", "chmod", "chown",
    "lsof", "strace", "ltrace", "gdb", "valgrind", "xargs", "tmux", "uvicorn", "py-spy", "journalctl",
    "dmesg", "ulimit", "sudo", "apt", "brew", "systemctl", "crontab", "htop", "coredumpctl", "pytest",
    "netstat", "ss", "ps", "du", "df", "ls", "mkdir", "chmod", "gzip", "tar", "zip", "unzip",
  ]);
  // Words that are also ordinary English (or very short), so they only count as commands
  // when followed by an argument that clearly looks like code.
  const NEEDS_ARGS = new Set([
    "set", "find", "sort", "head", "top", "kill", "cat", "export", "trap", "diff", "tail", "node",
    "python", "python3", "bash", "sh", "zsh", "perf", "echo", "make", "cd", "cp", "mv", "rm", "touch",
    "wc", "uniq", "less", "man", "which", "time", "watch", "uptime", "free", "env",
  ]);
  // Common names that may follow a command without looking like code (git switch main).
  const COMMON_NAMES = new Set(["main", "master", "develop", "dev", "origin", "numpy", "pandas", "torch", "pytest", "requests", "fastapi", "venv", "pipefail", "unlimited"]);
  // Plain words allowed inside a command because they are common subcommands.
  const SUBCOMMANDS = new Set([
    "init", "add", "commit", "push", "pull", "fetch", "status", "log", "diff", "switch", "checkout",
    "branch", "merge", "rebase", "reset", "revert", "stash", "clone", "reflog", "install", "uninstall",
    "ci", "run", "build", "up", "down", "compose", "exec", "apply", "plan", "destroy", "get", "describe",
    "logs", "attach", "record", "report", "script", "top", "list", "show", "start", "stop", "restart",
    "enable", "venv", "pipefail", "update", "upgrade", "freeze", "test", "serve", "dev",
  ]);
  // After these, the next plain word is an argument (git switch main, pip install numpy).
  const TAKES_NAME = new Set(["install", "uninstall", "switch", "checkout", "clone", "branch", "add", "-m", "-c", "attach"]);

  const SENTENCE_PUNCT = /[.,;:!?)]+$/;
  const FILE_RE = /^[a-z0-9_][\w-]*(?:\.[\w-]+)*\.(py|js|mjs|cjs|ts|tsx|jsx|json|txt|csv|ya?ml|toml|md|sh|pl|log|proto|pt|svg|html|css|sql|cfg|ini|lock|exe|bat|ps1)$/;

  // strong: clearly code on its own. Bare numbers are weak, because "find 20" is prose.
  function argKind(tok) {
    if (!tok) return null;
    if (/^["'].*["']$/.test(tok)) return "strong";                  // quoted string
    if (/^--?[A-Za-z0-9][\w=,.:/-]*$/.test(tok)) return "strong";    // -r, --delete, -o=json
    if (/^\|$|^\d?>&?\d?$|^2>&1$|^<\(.*\)$|^>$|^<$/.test(tok)) return "strong";  // pipes, redirects
    if (/[\/\\~*$={}\[\]@:]/.test(tok)) return "strong";              // paths, globs, vars, urls
    if (FILE_RE.test(tok)) return "strong";                           // data.csv, app.py
    if (/^\.\w/.test(tok)) return "strong";                           // .name (jq filters)
    if (/^[a-z_]\w*(?:\.[a-z_]\w*)+$/.test(tok)) return "strong";      // module paths: src.train
    if (/^[A-Z][A-Z0-9_]{1,}$/.test(tok)) return "weak";              // PID, HEAD, EXIT
    if (/^\d+$/.test(tok)) return "weak";                             // 9, 8080
    return null;
  }

  function isTool(tok) {
    return TOOLS.has(tok) || NEEDS_ARGS.has(tok);
  }

  // Tokens keep their exact source text so segments rebuild the original string.
  function tokensFrom(text, start) {
    const re = /<\([^)\n]*\)|"[^"\n]*"|'[^'\n]*'|\S+/g;
    re.lastIndex = start;
    const out = [];
    let m;
    while ((m = re.exec(text))) out.push({ text: m[0], start: m.index, end: m.index + m[0].length });
    return out;
  }

  // Try to read a shell command that starts at index i (a word boundary).
  function readCommand(text, i) {
    const toks = tokensFrom(text, i);
    if (!toks.length || toks[0].start !== i) return null;
    let first = toks[0].text.replace(SENTENCE_PUNCT, "");
    const isPathTool = /^(venv|\.venv)[\\/]\S*python(\.exe)?$/i.test(first) || /\.exe$/i.test(first) && /[\\/]/.test(first);
    const known = TOOLS.has(first) || isPathTool;
    const ambiguous = NEEDS_ARGS.has(first);
    if (!known && !ambiguous) return null;

    // Clean each token: drop sentence punctuation, but keep brackets and quotes that belong to it.
    let nextIsQuoted = false;
    const clean = (raw) => {
      if (/^-[A-Za-z],$/.test(raw) && nextIsQuoted) return raw;      // awk -F, '{...}' keeps its comma
      if (/^['"<{(]/.test(raw) || /[)}\]'"]$/.test(raw.replace(/[.,;:!?]+$/, ""))) return raw.replace(/[.,;:!?]+$/, "");
      return raw.replace(SENTENCE_PUNCT, "");
    };

    let end = toks[0].start + first.length;
    let strong = 0, sub = 0;
    let prev = first;
    let lastKept = first;
    if (first.length === toks[0].text.length) {
      for (let k = 1; k < toks.length; k++) {
        const raw = toks[k].text;
        nextIsQuoted = k + 1 < toks.length && /^['"]/.test(toks[k + 1].text);
        const kept = clean(raw);
        if (!kept) break;
        const endsClause = kept.length !== raw.length || k === toks.length - 1;
        const next = k + 1 < toks.length ? clean(toks[k + 1].text) : "";
        const nextKind = argKind(next);
        const plainWord = /^[a-z][a-z0-9-]*$/.test(kept);
        let kind = argKind(kept);
        let ok = !!kind;
        if (!ok && plainWord) {
          if (SUBCOMMANDS.has(kept) && !prev.startsWith("-")) { ok = true; sub++; }
          // A plain name after "install", "switch", or a flag: only when the command clearly
          // continues or ends right after it (pip install numpy. / journalctl -u myservice -f).
          else if ((TAKES_NAME.has(prev) || /^--?\w/.test(prev)) && (endsClause || nextKind === "strong" || COMMON_NAMES.has(kept))) { ok = true; strong++; }
          // A tool inside a command, such as strace ... python app.py or ... | xargs gzip.
          else if ((prev === "|" || isTool(kept)) && (nextKind || prev === "|")) ok = true;
          else if (prev === "|" && /^[\w.-]+$/.test(kept)) ok = true;
          // The command run by xargs or sudo: ... | xargs mkdir, sudo apt
          else if ((prev === "xargs" || prev === "sudo") && isTool(kept)) ok = true;
        }
        if (!ok) break;
        if (kind === "strong") strong++;
        else if (kind === "weak" && !ambiguous) strong++;
        end = toks[k].start + kept.length;
        prev = kept;
        lastKept = kept;
        if (kept.length !== raw.length) break;  // punctuation ended the clause
      }
    }
    // Never end a command on a dangling pipe or redirect.
    while (lastKept && /^(\||>|<)$/.test(lastKept)) {
      const before = text.slice(i, end).replace(/\s*(\||>|<)$/, "");
      end = i + before.length;
      lastKept = before.split(/\s+/).pop();
    }
    if (ambiguous && strong < 1) return null;            // "find 20", "set the value"
    // "git push" or "pip install" mentioned in prose is styled as code but not offered for copying.
    return { start: i, end: end, runnable: strong >= 1 };
  }

  const PATTERNS = [
    // SQL statements, up to the end of the sentence.
    // The SELECT branch uses single \s around a bounded lazy middle: the old "\s+[^.;]+?\s+" form
    // overlapped (both parts match spaces), so "SELECT" plus a long run of spaces and no FROM
    // backtracked for seconds and froze the tab whenever that answer was shown.
    { re: /\b(?:SELECT\s[^.;]{1,400}?\sFROM\s[^.;]{1,400}|INSERT INTO\s+[^.;]+|UPDATE\s+\w+\s+SET\s+[^.;]+|DELETE FROM\s+[^.;]+|CREATE (?:TABLE|INDEX)\s+[^.;]+|HAVING\s+[A-Z]+\([^)]*\)\s*[<>=!]+\s*\d+)/g, runnable: true },
    // Python function definitions: def add(a, b): return a + b
    { re: /\bdef\s+\w+\([^)]*\):[^.]*/g, runnable: true },
    // Function and method calls, including chains: print("Hi"), QueryBuilder().select("x").build()
    { re: /\b[A-Za-z_][\w]*(?:\.[A-Za-z_]\w*)*\((?:[^()]|\([^()]*\))*\)(?:\.[A-Za-z_]\w*(?:\((?:[^()]|\([^()]*\))*\))?)*/g, call: true },
    // Dotted API names: process.nextTick, hmac.compare_digest, unittest.mock.Mock
    { re: /\b[a-z_]\w*(?:\.[A-Za-z_]\w*)+\b/g, dotted: true },
    // Flags on their own: -r, --dry-run
    { re: /(?:^|(?<=\s))--?[A-Za-z][\w-]*(?:=\S+)?(?=[\s,.;)]|$)/g, runnable: false },
  ];

  function acceptCall(match) {
    const name = match.slice(0, match.indexOf("("));
    const inner = match.slice(match.indexOf("(") + 1, match.lastIndexOf(")"));
    if (name.length < 2) return null;                                   // f(x), O(n)
    if (/^[A-Z]{2,}$/.test(name)) return null;                          // ReLU-style acronyms, COUNT(*)
    if (!inner && !name.includes(".") && !/\)\./.test(match)) return { runnable: false };
    const runnable = /["']/.test(inner) || /\)\./.test(match) || name === "print";
    return { runnable: runnable };
  }

  function acceptDotted(match) {
    if (FILE_RE.test(match)) return { runnable: false };
    const parts = match.split(".");
    const rest = parts.slice(1).join(".");
    if (parts.length >= 3 || /[A-Z_]/.test(rest)) return { runnable: false };
    return null;                                                          // e.g. "e.g", "node.js" style words
  }

  // Links and URLs in prose must stay plain text so the Markdown renderer can make them clickable.
  const URL_GUARD_RES = [
    /\[[^\]]+\]\((?:[^()\s]|\([^()\s]*\))+\)/g,
    /<(?:https?:\/\/|mailto:)[^\s<>]+>/gi,
    /https?:\/\/(?:[^\s<>()\[\]]|\([^\s<>()]*\))+/gi,
    /(?:^|(?<=[\s(>\[|*:]))(?:www\.[a-zA-Z0-9-]+(?:\.[a-zA-Z0-9-]+)+|[a-zA-Z0-9-]{2,}(?:\.[a-zA-Z0-9-]+)*\.(?:gov\.in|nic\.in|ac\.in|edu\.in|org\.in|res\.in|co\.in|com|org|edu|gov|net|info|mil)|[a-zA-Z0-9-]+\.(?:github\.io|gitlab\.io|pages\.dev|workers\.dev|onrender\.com|vercel\.app|netlify\.app))(?=\b|[\/:?#])(?:[^\s<>()\[\]]|\([^\s<>()]*\))*/gi,
  ];

  function findUrlRanges(text) {
    const ranges = [];
    for (const re of URL_GUARD_RES) {
      re.lastIndex = 0;
      let m;
      while ((m = re.exec(text))) ranges.push([m.index, m.index + m[0].length]);
    }
    return ranges;
  }

  function overlapsUrl(ranges, start, end) {
    return ranges.some(([a, b]) => start < b && end > a);
  }

  // Find all code spans in prose, preferring longer and earlier spans.
  function findSpans(text) {
    const urlRanges = findUrlRanges(text);
    const spans = [];
    // Commands start at a word boundary outside protected links/URLs.
    const wordStart = /(?:^|(?<=[\s(]))[A-Za-z.][\w.\\/-]*/g;
    let m;
    while ((m = wordStart.exec(text))) {
      if (overlapsUrl(urlRanges, m.index, m.index + 1)) continue;
      const c = readCommand(text, m.index);
      if (c) spans.push(c);
    }
    for (const p of PATTERNS) {
      p.re.lastIndex = 0;
      while ((m = p.re.exec(text))) {
        let value = m[0].replace(/[\s,;:]+$/, "");
        if (overlapsUrl(urlRanges, m.index, m.index + value.length)) continue;
        let info = { runnable: !!p.runnable };
        if (p.call) { info = acceptCall(value); if (!info) continue; }
        if (p.dotted) { info = acceptDotted(value); if (!info) continue; }
        spans.push({ start: m.index, end: m.index + value.length, runnable: info.runnable });
      }
    }
    // File names that the dotted pattern does not cover (package-lock.json, app.py).
    const fileRe = /\b[a-z0-9_][\w-]*(?:\.[\w-]+)*\.(?:py|js|mjs|ts|json|txt|csv|ya?ml|toml|md|sh|log|proto|pt|svg|sql|lock|bat|ps1)\b/g;
    while ((m = fileRe.exec(text))) {
      if (!overlapsUrl(urlRanges, m.index, m.index + m[0].length)) {
        spans.push({ start: m.index, end: m.index + m[0].length, runnable: false });
      }
    }

    spans.sort((a, b) => a.start - b.start || (b.end - b.start) - (a.end - a.start));
    const merged = [];
    for (const s of spans) {
      const last = merged[merged.length - 1];
      if (last && s.start < last.end) {
        if (s.end > last.end && s.runnable && !last.runnable) continue;
        last.runnable = last.runnable || (s.start >= last.start && s.end <= last.end && s.runnable && (s.end - s.start) * 2 > (last.end - last.start));
        continue;
      }
      merged.push({ ...s });
    }
    return merged.filter((s) => s.end > s.start);
  }

  function segmentProse(text, out) {
    // Inline backticks first: `code`
    const tick = /`([^`\n]+)`/g;
    let pos = 0, m;
    const plain = [];
    while ((m = tick.exec(text))) {
      if (m.index > pos) plain.push({ text: text.slice(pos, m.index) });
      plain.push({ code: m[1] });
      pos = m.index + m[0].length;
    }
    if (pos < text.length) plain.push({ text: text.slice(pos) });

    for (const piece of plain) {
      if (piece.code !== undefined) {
        out.push({ type: "code", value: piece.code, runnable: true, ticks: true });
        continue;
      }
      const t = piece.text;
      let at = 0;
      for (const s of findSpans(t)) {
        if (s.start > at) out.push({ type: "text", value: t.slice(at, s.start) });
        out.push({ type: "code", value: t.slice(s.start, s.end), runnable: s.runnable });
        at = s.end;
      }
      if (at < t.length) out.push({ type: "text", value: t.slice(at) });
    }
  }

  // Corpus answers are one line each, so multi-line code is written inside a fence with the
  // two characters \n marking each line break: ```python\ndef f(x):\n    return x```
  function unescapeBlock(code) {
    return code.replace(/\\n/g, "\n").replace(/^\n+/, "").replace(/\n+$/, "");
  }

  function segment(text) {
    const out = [];
    if (!text) return out;
    const fence = /```([\w+#-]*)[ \t]*(?:\n|(?=\\n))?([\s\S]*?)```/g;
    let pos = 0, m;
    while ((m = fence.exec(text))) {
      if (m.index > pos) segmentProse(text.slice(pos, m.index), out);
      out.push({ type: "block", value: unescapeBlock(m[2]), lang: m[1] || "", raw: m[0] });
      pos = m.index + m[0].length;
    }
    if (pos < text.length) segmentProse(text.slice(pos), out);
    return out;
  }

  // Exact text a segment list represents (used by tests to prove nothing is lost).
  function rebuild(parts) {
    return parts.map((p) => (p.type === "block" ? p.raw : p.ticks ? "`" + p.value + "`" : p.value)).join("");
  }

  function runnableSnippets(parts, max) {
    const seen = new Set();
    const out = [];
    for (const p of parts) {
      if (p.type !== "code" || !p.runnable) continue;
      const v = p.value.trim();
      if (v.length < 6 || seen.has(v)) continue;
      seen.add(v);
      out.push(v);
      if (out.length >= (max || 4)) break;
    }
    return out;
  }

  // ---------- Follow-up chips ----------
  // The prompts come from web/related.json (built by scripts/build_related.py from the knowledge
  // base), so every chip sends a question Tiny Brain can answer. This function only picks short
  // chip labels, such as "Show in Go" or "Time complexity", for those related questions.
  const LANG_NAMES = "Python|JavaScript|TypeScript|Java|C\\+\\+|C language|Go|Rust|SQL";
  const IN_LANG = new RegExp("^(.*?)\\s+(?:in|with \\w+ in)\\s+(" + LANG_NAMES + ")\\??$", "i");

  function cleanTopic(question) {
    let t = String(question || "").trim().replace(/[?.!]+$/, "");
    t = t.replace(/^(what (is|are|does)|how (do|does|can|should) (i|you|we)|explain|define|describe|tell me about|show me|write( a| the)?|can you (explain|show)( me)?)\s+/i, "");
    t = t.replace(/^(an?|the)\s+/i, "");
    t = t.replace(new RegExp("\\s+(in|with|using)\\s+(" + LANG_NAMES + ")\\b.*$", "i"), "");
    return t.trim();
  }

  function langOf(question) {
    const m = String(question || "").match(IN_LANG);
    return m ? m[2].replace(/ language$/i, "").toLowerCase() : null;
  }

  function shortLabel(current, other) {
    const m = other.match(IN_LANG);
    if (m && langOf(other) !== langOf(current)) {
      const a = cleanTopic(current).toLowerCase(), b = cleanTopic(m[1]).toLowerCase();
      if (a && b && (a.includes(b) || b.includes(a))) return "Show in " + m[2].replace(/ language$/i, "");
    }
    if (/time complexity/i.test(other) && !/time complexity/i.test(current)) return "Time complexity";
    const t = other.replace(/[?.!]+$/, "");
    return t.length > 52 ? t.slice(0, 49).replace(/\s+\S*$/, "") + "..." : t;
  }

  // related: array of question strings for the answer that was shown. Returns [{label, prompt}].
  function followUps(currentQuestion, related, data) {
    data = data || {};
    let prompts = Array.isArray(data.follow_ups) && data.follow_ups.length ? data.follow_ups : related;
    if (!Array.isArray(prompts) || data.source === "fallback" || data.tool_used) return [];
    const seen = new Set();
    return prompts.filter((p) => typeof p === "string" && p.trim()).slice(0, 3).map((p) => {
      let label = shortLabel(currentQuestion || "", p);
      if (seen.has(label)) label = p.length > 44 ? p.slice(0, 41) + "..." : p;
      seen.add(label);
      return { label, prompt: p };
    });
  }

  const api = { segment, rebuild, runnableSnippets, followUps, cleanTopic, shortLabel };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else root.TinyFormat = api;
})(typeof window !== "undefined" ? window : this);
