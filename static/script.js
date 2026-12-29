const PRESETS = {
    "Hello.pas": `PROGRAM HELLOWORLD;\nBEGIN\n    WRITELN('Hello, world!');\nEND.`,
    "SumAndAverage.pas": `PROGRAM SUMANDAVERAGE;\nVAR num1, num2, num3: integer;\n    sum: integer;\n    avg: real;\nBEGIN\n    num1 := 10;\n    num2 := 20;\n    num3 := 30;\n    sum := num1 + num2 + num3;\n    avg := sum / 3;\n    WRITELN('Num1 is ', num1);\n    WRITELN('Num2 is ', num2);\n    WRITELN('Num3 is ', num3);\n    WRITELN('Sum 3 numbers is ', sum);\n    WRITELN('Average is ', avg)\nEND.`,
    "BigNumber.pas": `PROGRAM BIGNUMBER;\nVAR num1, num2, bignum: integer;\nBEGIN\n    num1 := 10;\n    num2 := 20;\n    IF (num1 > num2) THEN\n    BEGIN\n        bignum := num1;\n        WRITELN('Big Number is ', bignum);\n    END\n    ELSE\n    BEGIN\n        bignum := num2;\n        WRITELN('Big Number is ', bignum);\n    END;\nEND.`,
    "ListOddNumber.pas": `PROGRAM LISTODDNUMBER;\nVAR num, oddnum: integer;\nBEGIN\n    WRITELN('List of Odd Number 1-100:');\n    WRITELN;\n    FOR num := 1 TO 100 DO\n    BEGIN\n        IF (num MOD 2) <> 0 THEN\n        Begin\n            oddnum := num;\n            WRITE(oddnum, ' ');\n        End;\n    End;\nEND.`
};

const el = {
    editor: document.getElementById("code-editor"),
    lineNumbers: document.getElementById("line-numbers"),
    activeFilename: document.getElementById("active-filename"),
    cursorPos: document.getElementById("cursor-pos"),
    optRealFormat: document.getElementById("opt-real-format"),
    optMaxSteps: document.getElementById("opt-max-steps"),
    btnRun: document.getElementById("btn-run"),
    btnRunLabel: document.getElementById("btn-run-label"),
    btnClear: document.getElementById("btn-clear"),
    btnDownload: document.getElementById("btn-download"),
    fileUpload: document.getElementById("file-upload"),
    themeToggle: document.getElementById("theme-toggle"),
    themeIcon: document.getElementById("theme-icon"),
    globalStatus: document.getElementById("global-status"),
    globalStatusText: document.getElementById("global-status-text"),
    phaseLex: document.getElementById("phase-lex"),
    phaseSyn: document.getElementById("phase-syn"),
    phaseRun: document.getElementById("phase-run"),
    badgeOutput: document.getElementById("badge-output"),
    badgeTokens: document.getElementById("badge-tokens"),
    badgeAst: document.getElementById("badge-ast"),
    badgeVars: document.getElementById("badge-vars"),
    metaProgram: document.getElementById("meta-program"),
    metaElapsed: document.getElementById("meta-elapsed"),
    consoleOutput: document.getElementById("console-output"),
    errorStack: document.getElementById("error-stack"),
    btnCopyOutput: document.getElementById("btn-copy-output"),
    tokenSearch: document.getElementById("token-search"),
    tokenCategory: document.getElementById("token-category"),
    tokenSummary: document.getElementById("token-summary"),
    tokensEmpty: document.getElementById("tokens-empty"),
    tokensTable: document.getElementById("tokens-table"),
    tokensTbody: document.getElementById("tokens-tbody"),
    astModeTree: document.getElementById("ast-mode-tree"),
    astModeRaw: document.getElementById("ast-mode-raw"),
    btnAstExpand: document.getElementById("btn-ast-expand"),
    btnAstCollapse: document.getElementById("btn-ast-collapse"),
    btnCopyAst: document.getElementById("btn-copy-ast"),
    astEmpty: document.getElementById("ast-empty"),
    astTree: document.getElementById("ast-tree"),
    astRaw: document.getElementById("ast-raw"),
    varsSummary: document.getElementById("vars-summary"),
    varsEmpty: document.getElementById("vars-empty"),
    varsTable: document.getElementById("vars-table"),
    varsTbody: document.getElementById("vars-tbody"),
};

const state = {
    currentFile: "SumAndAverage.pas",
    errorLines: new Set(),
    lastResult: null,
    astMode: "tree",
};

/* Theme */
function applyTheme(theme) {
    document.documentElement.setAttribute("data-theme", theme);
    localStorage.setItem("pascal-theme", theme);
    el.themeIcon.innerHTML = theme === "light"
    ? '<path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"></path>'
    : '<circle cx="12" cy="12" r="4"></circle><path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M6.34 17.66l-1.41 1.41M19.07 4.93l-1.41 1.41"></path>';
}

const savedTheme = localStorage.getItem("pascal-theme") || "dark";
applyTheme(savedTheme);
el.themeToggle.addEventListener("click", () => {
    const next = document.documentElement.getAttribute("data-theme") === "dark" ? "light" : "dark";
    applyTheme(next);
});

/* Tabs */
function switchTab(tabName) {
    document.querySelectorAll(".tab-btn").forEach((btn) => {
    btn.classList.toggle("active", btn.dataset.tab === tabName);
    });
    document.querySelectorAll(".tab-pane").forEach((pane) => {
    pane.classList.toggle("active", pane.id === `tab-${tabName}`);
    });
}

document.querySelectorAll(".tab-btn").forEach((btn) => {
    btn.addEventListener("click", () => switchTab(btn.dataset.tab));
});

document.querySelectorAll(".phase-chip").forEach((chip) => {
    chip.addEventListener("click", () => switchTab(chip.dataset.jump));
});

/* Editor line numbers & cursor tracking */
function updateLineNumbers() {
    const lines = el.editor.value.split("\n").length;
    const frag = document.createDocumentFragment();
    for (let i = 1; i <= lines; i++) {
    const div = document.createElement("div");
    div.className = "line-num" + (state.errorLines.has(i) ? " error-line" : "");
    div.textContent = String(i);
    frag.appendChild(div);
    }
    el.lineNumbers.textContent = "";
    el.lineNumbers.appendChild(frag);
    el.lineNumbers.scrollTop = el.editor.scrollTop;
}

function updateCursorPos() {
    const before = el.editor.value.slice(0, el.editor.selectionStart);
    const rows = before.split("\n");
    const ln = rows.length;
    const col = rows[rows.length - 1].length + 1;
    el.cursorPos.textContent = `Ln ${ln}, Col ${col}`;
}

el.editor.addEventListener("input", () => {
    if (state.errorLines.size > 0) {
    state.errorLines.clear();
    }
    updateLineNumbers();
    updateCursorPos();
});

el.editor.addEventListener("scroll", () => {
    el.lineNumbers.scrollTop = el.editor.scrollTop;
});

el.editor.addEventListener("click", updateCursorPos);
el.editor.addEventListener("keyup", updateCursorPos);

el.editor.addEventListener("keydown", (e) => {
    if (e.key === "Tab") {
    e.preventDefault();
    const start = el.editor.selectionStart;
    const end = el.editor.selectionEnd;
    const value = el.editor.value;
    el.editor.value = value.slice(0, start) + "    " + value.slice(end);
    el.editor.selectionStart = el.editor.selectionEnd = start + 4;
    updateLineNumbers();
    updateCursorPos();
    } else if ((e.ctrlKey || e.metaKey) && e.key === "Enter") {
    e.preventDefault();
    runCode();
    }
});

/* Presets */
function loadPreset(name) {
    if (!Object.prototype.hasOwnProperty.call(PRESETS, name)) return;
    state.currentFile = name;
    state.errorLines.clear();
    el.activeFilename.textContent = name;
    el.editor.value = PRESETS[name];
    document.querySelectorAll(".btn-preset").forEach((btn) => {
    btn.classList.toggle("active", btn.dataset.preset === name);
    });
    updateLineNumbers();
    updateCursorPos();
}

document.querySelectorAll(".btn-preset").forEach((btn) => {
    btn.addEventListener("click", () => loadPreset(btn.dataset.preset));
});

el.btnClear.addEventListener("click", () => {
    state.currentFile = "Untitled.pas";
    state.errorLines.clear();
    el.activeFilename.textContent = state.currentFile;
    el.editor.value = "";
    document.querySelectorAll(".btn-preset").forEach((b) => b.classList.remove("active"));
    updateLineNumbers();
    updateCursorPos();
    el.editor.focus();
});

el.fileUpload.addEventListener("change", (e) => {
    const file = e.target.files && e.target.files[0];
    if (!file) return;
    const reader = new FileReader();
    reader.onload = () => {
    state.currentFile = file.name;
    state.errorLines.clear();
    el.activeFilename.textContent = file.name;
    el.editor.value = String(reader.result || "");
    document.querySelectorAll(".btn-preset").forEach((b) => b.classList.remove("active"));
    updateLineNumbers();
    updateCursorPos();
    };
    reader.readAsText(file, "utf-8");
    e.target.value = "";
});

el.btnDownload.addEventListener("click", () => {
    const blob = new Blob([el.editor.value], { type: "text/plain;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = state.currentFile || "program.pas";
    document.body.appendChild(a);
    a.click();
    a.remove();
    URL.revokeObjectURL(url);
});

/* Status Helpers */
function setGlobalStatus(mode, text) {
    el.globalStatus.className = "status-pill" + (mode ? ` ${mode}` : "");
    el.globalStatusText.textContent = text;
}

function flashCopyButton(btn, labelAfter = "Tersalin") {
    const original = btn.innerHTML;
    btn.textContent = labelAfter;
    setTimeout(() => {
    btn.innerHTML = original;
    }, 1200);
}

el.btnCopyOutput.addEventListener("click", () => {
    const text = state.lastResult ? state.lastResult.output : "";
    if (!text) return;
    navigator.clipboard.writeText(text).then(() => flashCopyButton(el.btnCopyOutput));
});

el.btnCopyAst.addEventListener("click", () => {
    const text = state.lastResult ? state.lastResult.ast_text : "";
    if (!text) return;
    navigator.clipboard.writeText(text).then(() => flashCopyButton(el.btnCopyAst));
});

/* Render Output & Errors */
function extractErrorLines(result) {
    const lines = new Set();
    const all = [...(result.lexical_errors || []), ...(result.syntax_errors || [])];
    for (const msg of all) {
    const match = /at line\s+(\d+)/i.exec(msg);
    if (match) lines.add(parseInt(match[1], 10));
    }
    return lines;
}

function makeErrorCard(title, items) {
    const card = document.createElement("div");
    card.className = "error-card";
    const header = document.createElement("div");
    header.className = "error-card-title";
    header.textContent = `${title} (${items.length})`;
    const list = document.createElement("ul");
    list.className = "error-card-list";
    for (const msg of items) {
    const li = document.createElement("li");
    li.textContent = msg;
    list.appendChild(li);
    }
    card.appendChild(header);
    card.appendChild(list);
    return card;
}

function renderOutput(result) {
    const lexErrs = result.lexical_errors || [];
    const synErrs = result.syntax_errors || [];
    const runErrs = result.runtime_errors || [];
    const totalErrs = lexErrs.length + synErrs.length + runErrs.length;

    if (result.program_name) {
    el.metaProgram.textContent = `PROGRAM ${result.program_name}`;
    el.metaProgram.classList.remove("hidden");
    } else {
    el.metaProgram.classList.add("hidden");
    }

    el.metaElapsed.textContent = `${result.elapsed_ms.toFixed(2)} ms`;

    el.consoleOutput.textContent = "";
    if (result.output && result.output.length > 0) {
    el.consoleOutput.textContent = result.output;
    } else if (result.success) {
    const note = document.createElement("span");
    note.className = "console-placeholder";
    note.textContent = "(Program selesai dijalankan tanpa output.)";
    el.consoleOutput.appendChild(note);
    } else {
    const note = document.createElement("span");
    note.className = "console-placeholder";
    note.textContent = "(Eksekusi berhenti karena error. Lihat detail di bawah.)";
    el.consoleOutput.appendChild(note);
    }

    el.errorStack.textContent = "";
    if (totalErrs > 0) {
    el.errorStack.classList.remove("hidden");
    if (lexErrs.length) el.errorStack.appendChild(makeErrorCard("Lexical Errors", lexErrs));
    if (synErrs.length) el.errorStack.appendChild(makeErrorCard("Syntax Errors", synErrs));
    if (runErrs.length) el.errorStack.appendChild(makeErrorCard("Runtime Errors", runErrs));
    } else {
    el.errorStack.classList.add("hidden");
    }

    el.badgeOutput.textContent = totalErrs > 0 ? `${totalErrs} err` : "OK";
    el.badgeOutput.classList.toggle("err", totalErrs > 0);
}

/* Render Tokens */
function renderTokens() {
    const result = state.lastResult;
    const allTokens = result ? (result.tokens || []) : [];
    const query = el.tokenSearch.value.trim().toLowerCase();
    const category = el.tokenCategory.value;

    const filtered = allTokens.filter((tok) => {
    if (category !== "all" && tok.category !== category) return false;
    if (!query) return true;
    return (
        tok.type.toLowerCase().includes(query) ||
        tok.value.toLowerCase().includes(query) ||
        String(tok.line).includes(query)
    );
    });

    el.badgeTokens.textContent = String(allTokens.length);
    const uniqueTypes = new Set(allTokens.map((t) => t.type)).size;
    el.tokenSummary.textContent = `${filtered.length} / ${allTokens.length} token · ${uniqueTypes} tipe`;

    if (allTokens.length === 0) {
    el.tokensEmpty.textContent = result
        ? "Tidak ada token yang dihasilkan."
        : "Belum ada token. Jalankan kode untuk melihat hasil Lexical Analyzer.";
    el.tokensEmpty.classList.remove("hidden");
    el.tokensTable.classList.add("hidden");
    return;
    }

    if (filtered.length === 0) {
    el.tokensEmpty.textContent = "Tidak ada token yang cocok dengan filter.";
    el.tokensEmpty.classList.remove("hidden");
    el.tokensTable.classList.add("hidden");
    return;
    }

    el.tokensEmpty.classList.add("hidden");
    el.tokensTable.classList.remove("hidden");

    const frag = document.createDocumentFragment();
    for (const tok of filtered) {
    const tr = document.createElement("tr");

    const tdIdx = document.createElement("td");
    tdIdx.className = "td-dim";
    tdIdx.textContent = String(tok.index);

    const tdType = document.createElement("td");
    const badge = document.createElement("span");
    badge.className = `tok-badge ${tok.category}`;
    badge.textContent = tok.type;
    tdType.appendChild(badge);

    const tdVal = document.createElement("td");
    tdVal.className = "td-mono";
    tdVal.textContent = tok.value;

    const tdLine = document.createElement("td");
    tdLine.className = "td-dim";
    tdLine.style.textAlign = "right";
    tdLine.textContent = String(tok.line);

    tr.appendChild(tdIdx);
    tr.appendChild(tdType);
    tr.appendChild(tdVal);
    tr.appendChild(tdLine);
    frag.appendChild(tr);
    }
    el.tokensTbody.textContent = "";
    el.tokensTbody.appendChild(frag);
}

el.tokenSearch.addEventListener("input", renderTokens);
el.tokenCategory.addEventListener("change", renderTokens);

/* Render AST Tree */
function isAstNode(item) {
    return Array.isArray(item) && item.length > 0 && typeof item[0] === "string";
}

function formatPrimitive(val) {
    const span = document.createElement("span");
    if (val === null || val === undefined) {
    span.className = "ast-val-null";
    span.textContent = "None";
    } else if (typeof val === "number") {
    span.className = "ast-val-num";
    span.textContent = String(val);
    } else if (typeof val === "string") {
    span.className = "ast-val-str";
    span.textContent = JSON.stringify(val);
    } else {
    span.textContent = String(val);
    }
    return span;
}

function buildAstDom(node, depth = 0) {
    const wrapper = document.createElement("div");
    wrapper.className = "ast-node";

    if (node === null || node === undefined || typeof node !== "object") {
    const leaf = document.createElement("div");
    leaf.className = "ast-leaf";
    leaf.appendChild(formatPrimitive(node));
    wrapper.appendChild(leaf);
    return wrapper;
    }

    if (isAstNode(node)) {
    const tag = node[0];
    const rest = node.slice(1);
    const hasNested = rest.some((x) => Array.isArray(x));

    if (!hasNested) {
        const leaf = document.createElement("div");
        leaf.className = "ast-leaf";
        const tagEl = document.createElement("span");
        tagEl.className = "ast-tag";
        tagEl.textContent = tag;
        leaf.appendChild(tagEl);
        rest.forEach((arg) => {
        leaf.appendChild(formatPrimitive(arg));
        });
        wrapper.appendChild(leaf);
        return wrapper;
    }

    const details = document.createElement("details");
    details.open = depth < 3;
    const summary = document.createElement("summary");
    summary.className = "ast-summary";

    const caret = document.createElement("span");
    caret.className = "ast-caret";
    caret.textContent = "▶";
    const tagEl = document.createElement("span");
    tagEl.className = "ast-tag";
    tagEl.textContent = tag;
    summary.appendChild(caret);
    summary.appendChild(tagEl);

    const inlinePrimitives = rest.filter((x) => !Array.isArray(x) && x !== null);
    if (inlinePrimitives.length > 0) {
        const inline = document.createElement("span");
        inline.className = "ast-inline";
        inline.textContent = inlinePrimitives.map((x) => JSON.stringify(x)).join(", ");
        summary.appendChild(inline);
    }

    details.appendChild(summary);
    rest.forEach((child) => {
        if (child === null || typeof child !== "object") return;
        if (Array.isArray(child) && !isAstNode(child)) {
        if (child.length === 0) return;
        const listDetails = document.createElement("details");
        listDetails.open = depth < 2;
        listDetails.className = "ast-node";
        const listSummary = document.createElement("summary");
        listSummary.className = "ast-summary";
        const lc = document.createElement("span");
        lc.className = "ast-caret";
        lc.textContent = "▶";
        const lt = document.createElement("span");
        lt.className = "ast-inline";
        lt.textContent = `[list · ${child.length}]`;
        listSummary.appendChild(lc);
        listSummary.appendChild(lt);
        listDetails.appendChild(listSummary);
        child.forEach((item) => listDetails.appendChild(buildAstDom(item, depth + 2)));
        details.appendChild(listDetails);
        } else {
        details.appendChild(buildAstDom(child, depth + 1));
        }
    });
    wrapper.appendChild(details);
    return wrapper;
    }

    // Plain array
    node.forEach((item) => wrapper.appendChild(buildAstDom(item, depth + 1)));
    return wrapper;
}

function updateAstView() {
    const result = state.lastResult;
    const hasAst = result && result.ast !== null && result.ast !== undefined;

    el.astModeTree.classList.toggle("active", state.astMode === "tree");
    el.astModeRaw.classList.toggle("active", state.astMode === "raw");
    el.btnAstExpand.classList.toggle("hidden", state.astMode !== "tree");
    el.btnAstCollapse.classList.toggle("hidden", state.astMode !== "tree");

    if (!hasAst) {
    el.badgeAst.textContent = result ? "ERR" : "-";
    el.badgeAst.classList.toggle("err", Boolean(result));
    el.astEmpty.textContent = result
        ? "AST tidak tersedia karena terdapat error pada tahap Lexical atau Syntax."
        : "Belum ada AST. Jalankan kode yang valid untuk melihat pohon sintaks.";
    el.astEmpty.classList.remove("hidden");
    el.astTree.classList.add("hidden");
    el.astRaw.classList.add("hidden");
    return;
    }

    el.badgeAst.textContent = "OK";
    el.badgeAst.classList.remove("err");
    el.astEmpty.classList.add("hidden");

    if (state.astMode === "tree") {
    el.astTree.textContent = "";
    el.astTree.appendChild(buildAstDom(result.ast, 0));
    el.astTree.classList.remove("hidden");
    el.astRaw.classList.add("hidden");
    } else {
    el.astRaw.textContent = result.ast_text || "";
    el.astRaw.classList.remove("hidden");
    el.astTree.classList.add("hidden");
    }
}

el.astModeTree.addEventListener("click", () => {
    state.astMode = "tree";
    updateAstView();
});
el.astModeRaw.addEventListener("click", () => {
    state.astMode = "raw";
    updateAstView();
});
el.btnAstExpand.addEventListener("click", () => {
    el.astTree.querySelectorAll("details").forEach((d) => { d.open = true; });
});
el.btnAstCollapse.addEventListener("click", () => {
    el.astTree.querySelectorAll("details").forEach((d, idx) => { d.open = idx === 0; });
});

/* Render Variables */
function renderVariables(result) {
    const vars = result ? (result.variables_detail || []) : [];
    el.badgeVars.textContent = String(vars.length);
    el.varsSummary.textContent = `${vars.length} variabel`;

    if (vars.length === 0) {
    el.varsEmpty.textContent = result
        ? "Program ini tidak memiliki deklarasi variabel."
        : "Tidak ada variabel yang dideklarasikan atau program belum dijalankan.";
    el.varsEmpty.classList.remove("hidden");
    el.varsTable.classList.add("hidden");
    return;
    }

    el.varsEmpty.classList.add("hidden");
    el.varsTable.classList.remove("hidden");

    const frag = document.createDocumentFragment();
    for (const v of vars) {
    const tr = document.createElement("tr");

    const tdName = document.createElement("td");
    tdName.className = "td-mono";
    tdName.style.fontWeight = "650";
    tdName.textContent = v.name;

    const tdType = document.createElement("td");
    const tBadge = document.createElement("span");
    tBadge.className = "tok-badge keyword";
    tBadge.textContent = v.type;
    tdType.appendChild(tBadge);

    const tdVal = document.createElement("td");
    tdVal.className = "td-mono";
    tdVal.textContent = v.formatted;
    if (v.assigned && v.value !== null && String(v.value) !== v.formatted) {
        const sub = document.createElement("span");
        sub.className = "var-sub";
        sub.textContent = `raw: ${v.value}`;
        tdVal.appendChild(sub);
    }

    const tdState = document.createElement("td");
    const sBadge = document.createElement("span");
    sBadge.className = `state-badge ${v.assigned ? "assigned" : "unassigned"}`;
    sBadge.textContent = v.assigned ? "Assigned" : "Unassigned";
    tdState.appendChild(sBadge);

    tr.appendChild(tdName);
    tr.appendChild(tdType);
    tr.appendChild(tdVal);
    tr.appendChild(tdState);
    frag.appendChild(tr);
    }
    el.varsTbody.textContent = "";
    el.varsTbody.appendChild(frag);
}

/* Update Pipeline Chips */
function updatePipeline(result) {
    const lexErrCount = (result.lexical_errors || []).length;
    const synErrCount = (result.syntax_errors || []).length;
    const runErrCount = (result.runtime_errors || []).length;
    const tokCount = (result.tokens || []).length;

    el.phaseLex.className = `phase-chip ${lexErrCount > 0 ? "err" : "ok"}`;
    el.phaseLex.textContent = lexErrCount > 0
    ? `1. Lexical (${lexErrCount} err)`
    : `1. Lexical (${tokCount})`;

    if (lexErrCount > 0 && result.ast === null && synErrCount === 0) {
    el.phaseSyn.className = "phase-chip skip";
    el.phaseSyn.textContent = "2. Syntax (dilewati)";
    } else if (synErrCount > 0 || result.ast === null) {
    el.phaseSyn.className = "phase-chip err";
    el.phaseSyn.textContent = `2. Syntax (${synErrCount} err)`;
    } else {
    el.phaseSyn.className = "phase-chip ok";
    el.phaseSyn.textContent = "2. Syntax (OK)";
    }

    if (result.ast === null) {
    el.phaseRun.className = "phase-chip skip";
    el.phaseRun.textContent = "3. Runtime (dilewati)";
    } else if (runErrCount > 0) {
    el.phaseRun.className = "phase-chip err";
    el.phaseRun.textContent = `3. Runtime (${runErrCount} err)`;
    } else {
    el.phaseRun.className = "phase-chip ok";
    el.phaseRun.textContent = "3. Runtime (OK)";
    }
}

/* Run Code against FastAPI POST /run */
async function runCode() {
    const code = el.editor.value;
    const pascalRealFormat = el.optRealFormat.checked;
    let maxSteps = parseInt(el.optMaxSteps.value, 10);
    if (Number.isNaN(maxSteps) || maxSteps < 1) maxSteps = 100000;
    if (maxSteps > 1000000) maxSteps = 1000000;
    el.optMaxSteps.value = String(maxSteps);

    el.btnRun.disabled = true;
    el.btnRunLabel.textContent = "Menjalankan...";
    setGlobalStatus("running", "Menjalankan...");

    try {
    const res = await fetch("/run", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
        code,
        pascal_real_format: pascalRealFormat,
        max_steps: maxSteps,
        }),
    });

    if (!res.ok) {
        const text = await res.text();
        throw new Error(`HTTP ${res.status}: ${text}`);
    }

    const data = await res.json();
    state.lastResult = data;
    state.errorLines = extractErrorLines(data);

    updateLineNumbers();
    renderOutput(data);
    renderTokens();
    updateAstView();
    renderVariables(data);
    updatePipeline(data);

    if (data.success) {
        setGlobalStatus("ok", `Sukses · ${data.elapsed_ms.toFixed(2)} ms`);
    } else {
        const errTotal =
        (data.lexical_errors || []).length +
        (data.syntax_errors || []).length +
        (data.runtime_errors || []).length;
        setGlobalStatus("err", `${errTotal} error · ${data.elapsed_ms.toFixed(2)} ms`);
    }
    switchTab("output");
    } catch (err) {
    const hint = location.protocol === "file:"
        ? "Jalankan server FastAPI terlebih dahulu (uvicorn main:app --reload) lalu buka http://127.0.0.1:8000."
        : `Gagal terhubung ke backend FastAPI: ${err.message}`;

    el.consoleOutput.textContent = "";
    el.errorStack.textContent = "";
    el.errorStack.classList.remove("hidden");
    el.errorStack.appendChild(makeErrorCard("Connection Error", [hint]));
    setGlobalStatus("err", "Gagal terhubung");
    switchTab("output");
    } finally {
    el.btnRun.disabled = false;
    el.btnRunLabel.textContent = "Jalankan";
    }
}

el.btnRun.addEventListener("click", runCode);

(() => {
    const ed = el.editor;
    const KEY = "pascal-draft";
    ed.setAttribute("wrap", "off");

    const save = () => {
        try {
            localStorage.setItem(KEY, JSON.stringify({ name: state.currentFile, code: ed.value }));
        } catch {}
    };
    const markStale = () => {
        if (state.lastResult && !el.btnRun.disabled) setGlobalStatus("", "Kode berubah, jalankan ulang");
    };
    const refresh = () => { updateLineNumbers(); updateCursorPos(); };

    try {
        const draft = JSON.parse(localStorage.getItem(KEY));
        if (draft && typeof draft.code === "string") {
            ed.value = draft.code;
            state.currentFile = draft.name;
            el.activeFilename.textContent = draft.name;
            document.querySelectorAll(".btn-preset").forEach((b) =>
                b.classList.toggle("active", PRESETS[b.dataset.preset] === draft.code));
            refresh();
        }
    } catch {}

    ed.addEventListener("input", () => { save(); markStale(); });
    window.addEventListener("pagehide", save);

    // Konfirmasi sebelum kode buatan sendiri tertimpa
    const guard = (container, selector) => {
        container.addEventListener("click", (e) => {
            if (!e.target.closest(selector)) return;
            const custom = ed.value.trim() && !Object.values(PRESETS).includes(ed.value);
            if (custom && !confirm("Kode yang Anda ubah akan hilang. Lanjutkan?")) {
                e.stopPropagation();
            } else {
                setTimeout(() => { save(); markStale(); });
            }
        }, true);
    };
    guard(document.querySelector(".preset-bar"), ".btn-preset");
    guard(el.btnClear.parentElement, "#btn-clear");

    // Tab, Shift+Tab, dan auto-indent yang tetap bisa di-Undo
    const insert = (text) => document.execCommand("insertText", false, text);
    let escaped = false;

    ed.parentElement.addEventListener("keydown", (e) => {
        if (e.key === "Escape") { escaped = true; return; }
        if (e.ctrlKey || e.metaKey || e.altKey || e.isComposing) return;
        const { selectionStart: start, selectionEnd: end, value } = ed;
        const lineStart = value.lastIndexOf("\n", start - 1) + 1;

        if (e.key === "Tab") {
            e.stopPropagation();
            if (escaped) { escaped = false; return; } // Esc lalu Tab: keluar editor
            e.preventDefault();
            if (!e.shiftKey && !value.slice(start, end).includes("\n")) {
                insert("    ");
                return;
            }
            const effectiveEnd = end > start && value[end - 1] === "\n" ? end - 1 : end;
            let lineEnd = value.indexOf("\n", effectiveEnd);
            if (lineEnd < 0) lineEnd = value.length;
            const block = value.slice(lineStart, lineEnd);
            const next = e.shiftKey ? block.replace(/^ {1,4}/gm, "") : block.replace(/^/gm, "    ");
            if (next === block) return;
            ed.setSelectionRange(lineStart, lineEnd);
            insert(next);
            ed.setSelectionRange(lineStart, lineStart + next.length);
        } else if (e.key === "Enter") {
            e.preventDefault();
            const line = value.slice(lineStart, start);
            let indent = line.match(/^ */)[0];
            if (/\b(begin|var|then|else|do)\s*$/i.test(line)) indent += "    ";
            insert("\n" + indent);
        }
        if (e.key !== "Shift") escaped = false;
    }, true);

    // Cegah eksekusi ganda lewat Ctrl+Enter
    const originalRun = runCode;
    runCode = () => (el.btnRun.disabled ? Promise.resolve() : originalRun());
    el.btnRun.removeEventListener("click", originalRun);
    el.btnRun.addEventListener("click", () => runCode());

    // Klik pesan error untuk lompat ke barisnya
    const lineOf = (node) => Number((/\bline\s+(\d+)/i.exec(node.textContent) || [])[1]);
    new MutationObserver(() => {
        el.errorStack.querySelectorAll("li").forEach((li) => {
            if (!lineOf(li)) return;
            li.classList.add("jumpable");
            li.tabIndex = 0;
        });
    }).observe(el.errorStack, { childList: true });

    const jump = (e) => {
        const li = e.target.closest("li.jumpable");
        if (!li || (e.type === "keydown" && e.key !== "Enter")) return;
        const rows = ed.value.split("\n");
        const n = Math.min(lineOf(li), rows.length);
        const pos = rows.slice(0, n - 1).join("\n").length + (n > 1 ? 1 : 0);
        ed.focus();
        ed.setSelectionRange(pos, pos + rows[n - 1].length);
        ed.scrollTop = Math.max(0, (n - 4) * parseFloat(getComputedStyle(ed).lineHeight));
        updateCursorPos();
    };
    el.errorStack.addEventListener("click", jump);
    el.errorStack.addEventListener("keydown", jump);
})();

/* Initial load */
loadPreset("SumAndAverage.pas");