// Tiny Brains client-side File Artifact & Multi-Format Converter (window.TinyFiles).
// Runs 100% in-browser with zero external dependencies or server cost:
// creates downloadable code (.py, .js, .sql, ...), Markdown (.md), CSV (.csv),
// Word (.docx OOXML), Excel (.xlsx OOXML), and multi-page A4 PDF (.pdf) files.
(function (root, factory) {
  const api = factory();
  if (typeof module === "object" && module.exports) module.exports = api;
  if (root) root.TinyFiles = api;
})(typeof globalThis !== "undefined" ? globalThis : this, function () {
  const LANG_EXT = {
    python: "py", py: "py", pyw: "py",
    javascript: "js", js: "js", mjs: "js", cjs: "js",
    typescript: "ts", ts: "ts",
    jsx: "jsx", tsx: "tsx",
    java: "java", kotlin: "kt", kt: "kt", scala: "scala", groovy: "groovy",
    cpp: "cpp", "c++": "cpp", cxx: "cpp", cc: "cpp", hpp: "hpp",
    c: "c", h: "h",
    csharp: "cs", "c#": "cs", cs: "cs",
    go: "go", golang: "go",
    rust: "rs", rs: "rs",
    php: "php", ruby: "rb", rb: "rb", swift: "swift", dart: "dart", perl: "pl", lua: "lua", r: "r",
    sql: "sql", mysql: "sql", postgres: "sql", postgresql: "sql", sqlite: "sql",
    bash: "sh", shell: "sh", sh: "sh", zsh: "sh",
    powershell: "ps1", ps1: "ps1", pwsh: "ps1", batch: "bat", bat: "bat", cmd: "bat",
    html: "html", htm: "html", css: "css", scss: "scss", sass: "sass", xml: "xml", svg: "svg",
    json: "json", jsonc: "jsonc", yaml: "yaml", yml: "yaml", toml: "toml", ini: "ini", env: "env",
    dockerfile: "dockerfile", makefile: "mk", latex: "tex", tex: "tex",
    markdown: "md", md: "md",
    csv: "csv", tsv: "tsv",
    text: "txt", txt: "txt", plaintext: "txt", code: "txt",
  };

  function extensionForLang(lang) {
    const key = String(lang || "txt").toLowerCase().trim();
    return LANG_EXT[key] || ( /^[a-z0-9]{1,8}$/.test(key) ? key : "txt" );
  }

  function sanitizeBase(name, fallback) {
    const clean = String(name || "")
      .toLowerCase()
      .replace(/[^a-z0-9]+/g, "_")
      .replace(/^_+|_+$/g, "")
      .slice(0, 42);
    return clean || (fallback || "tiny_brains_file");
  }

  function guessFilename(code, lang, promptHint) {
    const ext = extensionForLang(lang);
    const src = String(code || "");
    const mCls = src.match(/(?:^|\n)\s*(?:public\s+|export\s+|abstract\s+|final\s+)*class\s+([a-zA-Z_][a-zA-Z0-9_]*)/);
    const mDef = src.match(/(?:^|\n)\s*(?:async\s+)?def\s+([a-zA-Z_][a-zA-Z0-9_]*)\s*\(/);
    const mJs = src.match(/(?:^|\n)\s*(?:export\s+)?(?:async\s+)?function\s+([a-zA-Z_$][a-zA-Z0-9_$]*)\s*\(/);
    const mGoRs = src.match(/(?:^|\n)\s*(?:pub\s+)?fn\s+([a-zA-Z_][a-zA-Z0-9_]*)\s*\(|(?:^|\n)\s*func\s+(?:\([^)]+\)\s*)?([a-zA-Z_][a-zA-Z0-9_]*)\s*\(/);
    const symbol = (mCls && mCls[1]) || (mDef && mDef[1]) || (mJs && mJs[1]) || (mGoRs && (mGoRs[1] || mGoRs[2])) || "";
    if (symbol && symbol.length >= 2 && !/^(main|app|program|solution)$/i.test(symbol)) {
      return `${sanitizeBase(symbol)}.${ext}`;
    }
    const stop = new Set([
      "write", "make", "create", "generate", "give", "show", "code", "file", "script",
      "program", "function", "python", "javascript", "typescript", "java", "kotlin",
      "cpp", "csharp", "golang", "go", "rust", "php", "ruby", "swift", "dart", "sql",
      "bash", "shell", "powershell", "html", "css", "json", "yaml", "xml", "svg",
      "in", "for", "a", "an", "the", "of", "to", "please", "convert", "download",
      "here", "screen", "export", "save", "as",
    ]);
    const words = String(promptHint || "")
      .toLowerCase()
      .replace(/[^a-z0-9\s]/g, " ")
      .split(/\s+/)
      .filter((w) => w.length >= 2 && !stop.has(w))
      .slice(0, 3);
    if (words.length) return `${sanitizeBase(words.join("_"))}.${ext}`;
    if (symbol && symbol.length >= 2) return `${sanitizeBase(symbol)}.${ext}`;
    return `tiny_brains_script.${ext}`;
  }

  function detectRequestedFormat(prompt) {
    const s = String(prompt || "").toLowerCase();
    if (/\.(pdf)\b|\b(?:as|to|into|in|make|create|generate|convert|export|download)\s+(?:a\s+|an\s+)?pdf\b/i.test(s)) return "pdf";
    if (/\.(docx?)\b|\b(?:word(?:\s+file|\s+doc(?:ument)?)?|docx?)\b/i.test(s)) return "docx";
    if (/\.(xlsx?)\b|\b(?:excel(?:\s+file|\s+sheet)?|spreadsheet|xlsx?)\b/i.test(s)) return "xlsx";
    if (/\.(csv)\b|\bcsv\b/i.test(s)) return "csv";
    if (/\.(md)\b|\b(?:markdown(?:\s+file)?)\b/i.test(s)) return "md";
    const mExt = s.match(/\.(py|js|mjs|cjs|ts|jsx|tsx|java|kt|scala|cpp|cxx|cc|hpp|c|h|cs|go|rs|php|rb|swift|dart|pl|lua|r|sql|sh|ps1|bat|html|css|scss|xml|svg|json|yaml|yml|toml|ini|tex|txt)\b/i);
    if (mExt) return extensionForLang(mExt[1]);
    const mLangFile = s.match(/\b(python|javascript|typescript|java|kotlin|cpp|c\+\+|csharp|c#|golang|go|rust|php|ruby|swift|dart|sql|bash|shell|powershell|batch|html|css|scss|xml|svg|json|yaml|toml|latex)\s+(?:file|script|code|module)\b/i);
    if (mLangFile) return extensionForLang(mLangFile[1]);
    return null;
  }

  function wantsInlineCode(prompt) {
    return /\b(?:show\s+(?:it\s+|the\s+|this\s+)?(?:code\s+|file\s+)?(?:here|on\s+screen|inline|directly)|display\s+(?:it\s+|code\s+)?(?:here|on\s+screen)|print\s+(?:it\s+)?here)\b/i.test(String(prompt || ""));
  }

  // ---------------------------------------------------------------- UTF-8 & ASCII/PDF helpers
  const utf8Encoder = typeof TextEncoder !== "undefined" ? new TextEncoder() : null;
  function encodeUtf8(str) {
    const text = String(str || "");
    if (utf8Encoder) return utf8Encoder.encode(text);
    const buf = [];
    for (let i = 0; i < text.length; i++) {
      let c = text.charCodeAt(i);
      if (c < 0x80) buf.push(c);
      else if (c < 0x800) buf.push(0xc0 | (c >> 6), 0x80 | (c & 0x3f));
      else buf.push(0xe0 | (c >> 12), 0x80 | ((c >> 6) & 0x3f), 0x80 | (c & 0x3f));
    }
    return new Uint8Array(buf);
  }

  function escapeXml(str) {
    return String(str || "")
      // Characters XML 1.0 forbids would make Word and Excel reject the whole file as corrupt.
      .replace(/[\u0000-\u0008\u000B\u000C\u000E-\u001F\uFFFE\uFFFF]/g, "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&apos;");
  }

  // ---------------------------------------------------------------- Minimal pure-JS ZIP (Store mode, CRC-32)
  const CRC_TABLE = (() => {
    const t = new Uint32Array(256);
    for (let n = 0; n < 256; n++) {
      let c = n;
      for (let k = 0; k < 8; k++) c = (c & 1) ? (0xedb88320 ^ (c >>> 1)) : (c >>> 1);
      t[n] = c >>> 0;
    }
    return t;
  })();

  function crc32(bytes) {
    let c = 0xffffffff;
    for (let i = 0; i < bytes.length; i++) c = CRC_TABLE[(c ^ bytes[i]) & 0xff] ^ (c >>> 8);
    return (c ^ 0xffffffff) >>> 0;
  }

  function buildZip(entries) {
    const chunks = [];
    const central = [];
    let offset = 0;
    const writeU16 = (view, pos, val) => view.setUint16(pos, val & 0xffff, true);
    const writeU32 = (view, pos, val) => view.setUint32(pos, val >>> 0, true);

    for (const item of entries) {
      const nameBytes = encodeUtf8(item.name);
      const data = item.data instanceof Uint8Array ? item.data : encodeUtf8(item.data);
      const sum = crc32(data);

      const lfh = new Uint8Array(30 + nameBytes.length);
      const lv = new DataView(lfh.buffer);
      writeU32(lv, 0, 0x04034b50);
      writeU16(lv, 4, 20);
      writeU16(lv, 6, 0x0800); // UTF-8
      writeU16(lv, 8, 0);      // Store (no compression)
      writeU16(lv, 10, 0);
      writeU16(lv, 12, 0x5421);
      writeU32(lv, 14, sum);
      writeU32(lv, 18, data.length);
      writeU32(lv, 22, data.length);
      writeU16(lv, 26, nameBytes.length);
      writeU16(lv, 28, 0);
      lfh.set(nameBytes, 30);

      chunks.push(lfh, data);

      const cd = new Uint8Array(46 + nameBytes.length);
      const cv = new DataView(cd.buffer);
      writeU32(cv, 0, 0x02014b50);
      writeU16(cv, 4, 20);
      writeU16(cv, 6, 20);
      writeU16(cv, 8, 0x0800);
      writeU16(cv, 10, 0);
      writeU16(cv, 12, 0);
      writeU16(cv, 14, 0x5421);
      writeU32(cv, 16, sum);
      writeU32(cv, 20, data.length);
      writeU32(cv, 24, data.length);
      writeU16(cv, 28, nameBytes.length);
      writeU16(cv, 30, 0);
      writeU16(cv, 32, 0);
      writeU16(cv, 34, 0);
      writeU16(cv, 36, 0);
      writeU32(cv, 38, 0);
      writeU32(cv, 42, offset);
      cd.set(nameBytes, 46);
      central.push(cd);

      offset += lfh.length + data.length;
    }

    const centralSize = central.reduce((s, a) => s + a.length, 0);
    const eocd = new Uint8Array(22);
    const ev = new DataView(eocd.buffer);
    writeU32(ev, 0, 0x06054b50);
    writeU16(ev, 4, 0);
    writeU16(ev, 6, 0);
    writeU16(ev, 8, entries.length);
    writeU16(ev, 10, entries.length);
    writeU32(ev, 12, centralSize);
    writeU32(ev, 16, offset);
    writeU16(ev, 20, 0);

    const total = offset + centralSize + eocd.length;
    const out = new Uint8Array(total);
    let pos = 0;
    for (const c of chunks) { out.set(c, pos); pos += c.length; }
    for (const c of central) { out.set(c, pos); pos += c.length; }
    out.set(eocd, pos);
    return out;
  }

  // ---------------------------------------------------------------- Markdown & Plain Helpers
  function buildMarkdown(text, title) {
    const head = title ? `# ${title}\n\n` : "";
    return `${head}${String(text || "").trim()}\n`;
  }

  // Parse Markdown pipe tables, CSV rows, or structured lists into 2D spreadsheet rows.
  function parseRowsForTable(text) {
    const lines = String(text || "").replace(/\r\n?/g, "\n").split("\n").map((l) => l.trim()).filter(Boolean);

    // 1. Markdown pipe tables
    const pipeLines = lines.filter((l) => l.includes("|") && !/^```/.test(l));
    if (pipeLines.length >= 2) {
      const rows = [];
      for (const ln of pipeLines) {
        if (/^\|?[\s:-]+\|[\s|:-]*$/.test(ln)) continue;
        const cells = ln.replace(/^\|/, "").replace(/\|$/, "").split("|").map((c) => c.trim());
        if (cells.length >= 2) rows.push(cells);
      }
      if (rows.length >= 2) return rows;
    }

    // 2. CSV lines (inside or outside code fence)
    const cleanLines = lines.filter((l) => !l.startsWith("```"));
    const csvLines = cleanLines.filter((l) => l.includes(",") && !/^https?:\/\//.test(l));
    if (csvLines.length >= 2 && csvLines.length >= cleanLines.length * 0.6) {
      return csvLines.map((l) => {
        const out = [];
        let cur = "";
        let inQ = false;
        for (let i = 0; i < l.length; i++) {
          const ch = l[i];
          if (ch === '"') inQ = !inQ;
          else if (ch === "," && !inQ) { out.push(cur.trim()); cur = ""; }
          else cur += ch;
        }
        out.push(cur.trim());
        return out;
      });
    }

    // 3. Numbered / bulleted items ("1. Name - Detail" or "1. Name: Detail")
    const listRows = [];
    for (const ln of cleanLines) {
      const m = ln.match(/^(?:(\d+)\.|[-*])\s+(.+)$/);
      if (m) {
        const idx = m[1] || String(listRows.length + 1);
        const body = m[2].replace(/\*\*/g, "").trim();
        const split = body.match(/^([^:—-]{2,48}?)(?:\s*[:—-]\s+)(.+)$/);
        if (split) listRows.push([idx, split[1].trim(), split[2].trim()]);
        else listRows.push([idx, body]);
      }
    }
    if (listRows.length >= 2) {
      const has3 = listRows.some((r) => r.length === 3);
      return [has3 ? ["#", "Topic", "Details"] : ["#", "Item"], ...listRows];
    }

    // 4. Fallback plain lines
    return [["Line", "Content"], ...cleanLines.map((l, i) => [String(i + 1), l.replace(/^#+\s*/, "").replace(/\*\*/g, "")])];
  }

  function buildCsv(text) {
    const rows = parseRowsForTable(text);
    return rows.map((r) => r.map((cell) => csvCell(cell)).join(",")).join("\n") + "\n";
  }
  // One CSV cell. A cell starting with = + - @ (or tab / carriage return) is run as a formula by
  // Excel and Sheets, so a crafted answer could plant =HYPERLINK(...) or DDE payloads; prefixing
  // a quote keeps it as text. Plain numbers such as -5 or -2.5 are left alone.
  function csvCell(cell) {
    const raw = String(cell ?? "");
    const s = /^[=+\-@\t\r]/.test(raw) && !/^-?\d+(?:\.\d+)?$/.test(raw) ? "'" + raw : raw;
    return /[",\n\r]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s;
  }

  // Shared line cleaner for Word & PDF prose: turns Markdown links and pipe table rows into clean text.
  const MD_SEP_LINE = /^\|?(?:\s*:?-{3,}:?\s*\|)+\s*:?-{3,}:?\s*\|?$/;
  function cleanExportProse(raw) {
    const t = String(raw || "").trim();
    if (!t) return "";
    if (MD_SEP_LINE.test(t) || /^(?:---|\*\*\*|___)$/.test(t)) return null;
    let out = t
      .replace(/\[([^\]]+)\]\(((?:[^()\s]|\([^()\s]*\))+)\)/g, "$1 ($2)")
      .replace(/\*\*(.+?)\*\*/g, "$1")
      .replace(/~~(.+?)~~/g, "$1")
      .replace(/`([^`]+)`/g, "$1");
    if (out.includes("|") && (out.startsWith("|") || out.split("|").length >= 3)) {
      out = out.replace(/^\||\|$/g, "").split("|").map((c) => c.trim()).filter(Boolean).join("  |  ");
    }
    return out;
  }

  // ---------------------------------------------------------------- Word (.docx) OOXML Builder
  function buildDocxBytes(text, title) {
    const lines = String(text || "").replace(/\r\n?/g, "\n").split("\n");
    const paras = [];
    const addPara = (txt, opts = {}) => {
      const runProps = [
        opts.bold ? "<w:b/>" : "",
        opts.size ? `<w:sz w:val="${opts.size}"/><w:szCs w:val="${opts.size}"/>` : '<w:sz w:val="22"/><w:szCs w:val="22"/>',
        opts.mono ? '<w:rFonts w:ascii="Consolas" w:hAnsi="Consolas"/>' : '<w:rFonts w:ascii="Calibri" w:hAnsi="Calibri"/>',
        opts.color ? `<w:color w:val="${opts.color}"/>` : "",
      ].join("");
      const pProps = opts.spaceAfter ? `<w:pPr><w:spacing w:after="${opts.spaceAfter}"/></w:pPr>` : '<w:pPr><w:spacing w:after="100"/></w:pPr>';
      paras.push(`<w:p>${pProps}<w:r><w:rPr>${runProps}</w:rPr><w:t xml:space="preserve">${escapeXml(txt)}</w:t></w:r></w:p>`);
    };

    if (title) addPara(title, { bold: true, size: 32, spaceAfter: 160, color: "141413" });
    let inCode = false;
    for (const raw of lines) {
      const ln = raw.trimEnd();
      if (ln.trim().startsWith("```")) { inCode = !inCode; continue; }
      if (!ln.trim()) { addPara("", { spaceAfter: 60 }); continue; }
      if (!inCode && /^#{1,4}\s+/.test(ln.trim())) {
        const heading = cleanExportProse(ln.trim().replace(/^#{1,4}\s+/, "")) || "";
        addPara(heading, { bold: true, size: 26, spaceAfter: 120 });
      } else if (inCode) {
        addPara(ln, { mono: true, size: 20, spaceAfter: 40, color: "2D2B27" });
      } else {
        const clean = cleanExportProse(ln.trim().replace(/^[-*]\s+/, "• "));
        if (clean !== null) addPara(clean);
      }
    }

    const docXml = `<?xml version="1.0" encoding="UTF-8" standalone="yes"?>`
      + `<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body>${paras.join("")}<w:sectPr/></w:body></w:document>`;
    const contentTypes = `<?xml version="1.0" encoding="UTF-8" standalone="yes"?>`
      + `<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">`
      + `<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>`
      + `<Default Extension="xml" ContentType="application/xml"/>`
      + `<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>`
      + `</Types>`;
    const rels = `<?xml version="1.0" encoding="UTF-8" standalone="yes"?>`
      + `<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">`
      + `<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>`
      + `</Relationships>`;
    const docRels = `<?xml version="1.0" encoding="UTF-8" standalone="yes"?>`
      + `<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"></Relationships>`;

    return buildZip([
      { name: "[Content_Types].xml", data: contentTypes },
      { name: "_rels/.rels", data: rels },
      { name: "word/_rels/document.xml.rels", data: docRels },
      { name: "word/document.xml", data: docXml },
    ]);
  }

  // ---------------------------------------------------------------- Excel (.xlsx) OOXML Builder
  function colLetter(idx) {
    let s = "";
    let n = idx + 1;
    while (n > 0) { const r = (n - 1) % 26; s = String.fromCharCode(65 + r) + s; n = Math.floor((n - 1) / 26); }
    return s;
  }

  function buildXlsxBytes(text, title) {
    const rows = parseRowsForTable(text);
    const sheetRows = rows.map((row, rIdx) => {
      const cells = row.map((val, cIdx) => {
        const ref = `${colLetter(cIdx)}${rIdx + 1}`;
        const raw = String(val ?? "");
        const styleAttr = rIdx === 0 ? ' s="1"' : "";
        if (rIdx > 0 && /^-?\d+(?:\.\d+)?$/.test(raw) && raw.length <= 15) {
          return `<c r="${ref}"${styleAttr}><v>${raw}</v></c>`;
        }
        return `<c r="${ref}" t="inlineStr"${styleAttr}><is><t xml:space="preserve">${escapeXml(raw)}</t></is></c>`;
      }).join("");
      return `<row r="${rIdx + 1}">${cells}</row>`;
    }).join("");

    const sheetXml = `<?xml version="1.0" encoding="UTF-8" standalone="yes"?>`
      + `<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheetData>${sheetRows}</sheetData></worksheet>`;
    const stylesXml = `<?xml version="1.0" encoding="UTF-8" standalone="yes"?>`
      + `<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">`
      + `<fonts count="2"><font><sz val="11"/><name val="Calibri"/></font><font><b/><sz val="11"/><name val="Calibri"/></font></fonts>`
      + `<fills count="2"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill></fills>`
      + `<borders count="1"><border><left/><right/><top/><bottom/><diagonal/></border></borders>`
      + `<cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>`
      + `<cellXfs count="2"><xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/><xf numFmtId="0" fontId="1" fillId="0" borderId="0" xfId="0" applyFont="1"/></cellXfs>`
      + `</styleSheet>`;
    const workbookXml = `<?xml version="1.0" encoding="UTF-8" standalone="yes"?>`
      + `<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">`
      + `<sheets><sheet name="${escapeXml((title || "Sheet1").slice(0, 28).replace(/[\\/*?:\[\]]/g, " ")) || "Sheet1"}" sheetId="1" r:id="rId1"/></sheets></workbook>`;
    const wbRels = `<?xml version="1.0" encoding="UTF-8" standalone="yes"?>`
      + `<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">`
      + `<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet1.xml"/>`
      + `<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>`
      + `</Relationships>`;
    const rootRels = `<?xml version="1.0" encoding="UTF-8" standalone="yes"?>`
      + `<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">`
      + `<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/>`
      + `</Relationships>`;
    const contentTypes = `<?xml version="1.0" encoding="UTF-8" standalone="yes"?>`
      + `<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">`
      + `<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>`
      + `<Default Extension="xml" ContentType="application/xml"/>`
      + `<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>`
      + `<Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>`
      + `<Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>`
      + `</Types>`;

    return buildZip([
      { name: "[Content_Types].xml", data: contentTypes },
      { name: "_rels/.rels", data: rootRels },
      { name: "xl/_rels/workbook.xml.rels", data: wbRels },
      { name: "xl/workbook.xml", data: workbookXml },
      { name: "xl/styles.xml", data: stylesXml },
      { name: "xl/worksheets/sheet1.xml", data: sheetXml },
    ]);
  }

  // ---------------------------------------------------------------- Multi-Page A4 PDF-1.4 Builder
  function toPdfAscii(str) {
    return String(str || "")
      .replace(/₹/g, "Rs. ")
      .replace(/[•●]/g, "* ")
      .replace(/[—–]/g, "-")
      .replace(/[“”]/g, '"')
      .replace(/[‘’]/g, "'")
      .replace(/[^\x20-\x7e]/g, " ")
      .replace(/\\/g, "\\\\")
      .replace(/\(/g, "\\(")
      .replace(/\)/g, "\\)");
  }

  function wrapPdfLines(text, maxCols = 84) {
    const rawLines = String(text || "").replace(/\r\n?/g, "\n").split("\n");
    const out = [];
    let inCode = false;
    for (const raw of rawLines) {
      if (/^```/.test(raw.trim())) { inCode = !inCode; continue; }
      if (!raw.trim()) { out.push({ text: "", bold: false }); continue; }
      if (inCode) {
        const lineStr = raw.trimEnd();
        for (let pos = 0; pos < lineStr.length; pos += maxCols) {
          out.push({ text: lineStr.slice(pos, pos + maxCols), bold: false });
        }
        continue;
      }
      const isHeading = /^#{1,4}\s+/.test(raw.trim());
      const stripped = isHeading ? raw.trim().replace(/^#{1,4}\s+/, "") : raw.trim().replace(/^[-*]\s+/, "* ");
      const content = cleanExportProse(stripped);
      if (content === null) continue;
      if (content.length <= maxCols) { out.push({ text: content, bold: isHeading }); continue; }
      const words = content.split(" ");
      let line = "";
      for (const w of words) {
        if ((line + (line ? " " : "") + w).length > maxCols) {
          if (line) out.push({ text: line, bold: isHeading });
          line = w;
        } else {
          line += (line ? " " : "") + w;
        }
      }
      if (line) out.push({ text: line, bold: isHeading });
    }
    return out;
  }

  function buildPdfBytes(text, title) {
    const wrapped = [];
    if (title) wrapped.push({ text: title, bold: true }, { text: "", bold: false });
    wrapped.push(...wrapPdfLines(text, 84));
    if (!wrapped.length) wrapped.push({ text: "(Empty document)", bold: false });

    const linesPerPage = 48;
    const pages = [];
    for (let i = 0; i < wrapped.length; i += linesPerPage) pages.push(wrapped.slice(i, i + linesPerPage));

    // PDF objects: 1=Catalog, 2=Pages, 3=Font F1 (Helvetica), 4=Font F2 (Helvetica-Bold), then per page: Page + Content
    const objs = [];
    const pageIds = [];
    let nextId = 5;
    const pageObjs = [];
    for (const pageLines of pages) {
      const pageId = nextId++;
      const contentId = nextId++;
      pageIds.push(pageId);
      const ops = ["BT"];
      let y = 792;
      for (const item of pageLines) {
        if (item.text) {
          const font = item.bold ? "/F2 12 Tf" : "/F1 10.5 Tf";
          ops.push(`${font} 1 0 0 1 50 ${y} Tm (${toPdfAscii(item.text)}) Tj`);
        }
        y -= 15.2;
      }
      ops.push("ET");
      const streamStr = ops.join("\n");
      pageObjs.push({
        id: pageId,
        body: `<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Resources << /Font << /F1 3 0 R /F2 4 0 R >> >> /Contents ${contentId} 0 R >>`,
      });
      pageObjs.push({
        id: contentId,
        body: `<< /Length ${streamStr.length} >>\nstream\n${streamStr}\nendstream`,
      });
    }

    objs.push({ id: 1, body: "<< /Type /Catalog /Pages 2 0 R >>" });
    objs.push({ id: 2, body: `<< /Type /Pages /Kids [${pageIds.map((id) => `${id} 0 R`).join(" ")}] /Count ${pageIds.length} >>` });
    objs.push({ id: 3, body: "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>" });
    objs.push({ id: 4, body: "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold >>" });
    objs.push(...pageObjs);

    let pdf = "%PDF-1.4\n";
    const offsets = [0];
    for (const o of objs) {
      offsets[o.id] = pdf.length;
      pdf += `${o.id} 0 obj\n${o.body}\nendobj\n`;
    }
    const xrefStart = pdf.length;
    pdf += `xref\n0 ${objs.length + 1}\n0000000000 65535 f \n`;
    for (let id = 1; id <= objs.length; id++) {
      pdf += `${String(offsets[id]).padStart(10, "0")} 00000 n \n`;
    }
    pdf += `trailer\n<< /Size ${objs.length + 1} /Root 1 0 R >>\nstartxref\n${xrefStart}\n%%EOF\n`;
    return encodeUtf8(pdf);
  }

  // ---------------------------------------------------------------- Unified Browser Download API
  const MIME_TYPES = {
    docx: "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    xlsx: "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    pdf: "application/pdf",
    md: "text/markdown;charset=utf-8",
    csv: "text/csv;charset=utf-8",
    text: "text/plain;charset=utf-8",
  };

  function generateFilePayload(content, filename, format) {
    const extMatch = String(filename || "").match(/\.([a-z0-9]+)$/i);
    const fmt = (format && format !== "auto" ? format : (extMatch ? extMatch[1] : "txt")).toLowerCase();
    const base = String(filename || "tiny_brains_output").replace(/\.[^.]+$/, "");
    const title = base.replace(/[_-]+/g, " ").replace(/\b\w/g, (c) => c.toUpperCase());

    if (fmt === "docx") return { bytes: buildDocxBytes(content, title), mime: MIME_TYPES.docx, filename: `${base}.docx` };
    if (fmt === "xlsx") return { bytes: buildXlsxBytes(content, title), mime: MIME_TYPES.xlsx, filename: `${base}.xlsx` };
    if (fmt === "pdf") return { bytes: buildPdfBytes(content, title), mime: MIME_TYPES.pdf, filename: `${base}.pdf` };
    if (fmt === "md") return { bytes: encodeUtf8(buildMarkdown(content, title)), mime: MIME_TYPES.md, filename: `${base}.md` };
    if (fmt === "csv") return { bytes: encodeUtf8(buildCsv(content)), mime: MIME_TYPES.csv, filename: `${base}.csv` };
    return { bytes: encodeUtf8(String(content || "")), mime: MIME_TYPES.text, filename: filename || `${base}.txt` };
  }

  function downloadFile(content, filename, format) {
    const payload = generateFilePayload(content, filename, format);
    if (typeof document === "undefined" || typeof Blob === "undefined") return payload;
    const blob = new Blob([payload.bytes], { type: payload.mime });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = payload.filename;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    setTimeout(() => URL.revokeObjectURL(url), 1000);
    return payload;
  }

  function detectFileRequest(prompt) {
    const t = String(prompt || "").trim();
    if (!t) return null;
    const verb = /\b(?:make|create|generate|write|give|build|convert|export|save|download|prepare|turn|put|produce|draft)\b/i.test(t);
    const noun = /\b(?:file|files|document|doc|sheet|spreadsheet|workbook|script|program|module|format|version)\b/i.test(t);
    const named = /\b[\w-]+\.[a-z0-9]{1,8}\b/i.test(t);
    const qLead = /^(?:what|why|how\s+(?:does|do|is|are)|when|who|explain|define|describe|difference)\b/i.test(t);
    if (!(verb || named || (noun && !qLead)) || (qLead && !verb && !named)) return null;
    const fmt = detectRequestedFormat(t);
    if (!fmt) return null;
    if (fmt === "xlsx" || fmt === "csv") return { kind: "table", format: fmt, ext: fmt };
    if (fmt === "pdf" || fmt === "docx" || fmt === "md") return { kind: "document", format: fmt, ext: fmt };
    return { kind: "code", ext: fmt };
  }

  return {
    extensionForLang,
    guessFilename,
    detectRequestedFormat,
    detectFileRequest,
    wantsInlineCode,
    buildMarkdown,
    buildCsv,
    buildDocxBytes,
    buildXlsxBytes,
    buildPdfBytes,
    generateFilePayload,
    downloadFile,
  };
});
