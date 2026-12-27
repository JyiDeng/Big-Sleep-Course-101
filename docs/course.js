"use strict";

function renderScores(mode) {
    const paired = mode === "paired";
    const data = JSON.parse(document.getElementById("pair-data").dataset.values);
    const counts = {};
    const total = data.old.length * (paired ? 1 : 2);
    for (const model of ["old", "new"]) {
        const row = document.getElementById(model);
        const target = row.querySelector(".grid");
        target.replaceChildren();
        counts[model] = 0;
        for (const correct of data[model]) {
            const cell = document.createElement("span");
            const hits = paired ? Number(correct === 2) : correct;
            counts[model] += hits;
            for (let i = 0; i < (paired ? 1 : 2); i += 1) {
                const dot = document.createElement("i");
                if (i < hits) dot.className = "lit";
                cell.append(dot);
            }
            target.append(cell);
        }
        const display = row.querySelector("strong");
        display.textContent = Math.round(counts[model] * 100 / total) + "%";
        display.setAttribute("aria-label", counts[model] + " / " + total);
    }
    document.querySelectorAll("[data-mode]").forEach(button => {
        button.setAttribute("aria-pressed", String(button.dataset.mode === mode));
    });
    const diff = counts.new - counts.old;
    const action = paired ? "通过" : "答对";
    const unit = paired ? " 组" : " 条";
    const text = diff === 0 ? "两版成绩相同" :
        "新版" + (diff < 0 ? "少" : "多") + action + " " + Math.abs(diff) + unit;
    document.getElementById("paired-result").textContent = total + unit + "里，" + text + "。";
    document.getElementById("pair-note").textContent = paired ?
        "一列两条都答对，才算整组通过。" :
        "每列代表一对视频。亮点表示答对的条数。";
}

function showDays(value) {
    return Number(value.toFixed(2)) + " 天";
}

function recalculate() {
    const get = id => document.getElementById(id);
    const p = Number(get("chance").value);
    const wait = Number(get("wait").value);
    const due = Number(get("due").value);
    const shared = Math.min(wait, 2);
    const early = wait + 3;
    const late = wait + 10;
    get("prob").value = p + "%";
    get("day").value = showDays(wait);
    get("deadline").value = showDays(due);
    const scenarios = [
        ["now", 10, 10],
        ["later", early, late],
        ["prepare", early - shared, late - shared]
    ];
    const stats = {};
    for (const [id, soon, last] of scenarios) {
        // Use integer hundredths of a day to preserve exact ties.
        const cost = p * soon + (100 - p) * last;
        const onTime = (soon <= due ? p : 0) + (last <= due ? 100 - p : 0);
        stats[id] = {cost, onTime};
        const row = get(id);
        row.querySelector("strong").textContent = showDays(cost / 100);
        row.querySelector(".track i").style.width = cost / 22 + "%";
        row.querySelector("b:last-child").textContent = onTime + "%";
    }
    const gain = stats.now.cost - stats.prepare.cost;
    const time = gain === 0 ? "两种方案平均用时一样" :
        "先做准备平均" + (gain > 0 ? "早 " : "晚 ") + showDays(Math.abs(gain) / 100) + "完成";
    get("advice").textContent = "与立即开始相比，" + time +
        "。先做准备的逾期概率为 " + (100 - stats.prepare.onTime) +
        "%，立即开始为 " + (100 - stats.now.onTime) + "%。";
    get("formula").textContent = "只等新版的平均用时为 " + p + "% × " + early +
        " ＋ " + (100 - p) + "% × " + late + " ＝ " + showDays(stats.later.cost / 100) +
        "。提前准备最多用掉等待中的 " + showDays(shared) +
        "，两种结果分别在第 " + (early - shared) + " 天和第 " + (late - shared) + " 天完成。";
}

if (document.getElementById("pair-data")) {
    document.querySelectorAll("[data-mode]").forEach(button => {
        button.addEventListener("click", () => renderScores(button.dataset.mode));
    });
    renderScores("single");
    const controls = document.getElementById("controls");
    controls.addEventListener("input", recalculate);
    controls.addEventListener("reset", event => {
        event.preventDefault();
        for (const range of controls.querySelectorAll("input")) {
            range.value = range.defaultValue;
        }
        recalculate();
    });
    recalculate();
}
function entryField(prompt) {
    const entry = document.createElement("textarea");
    entry.setAttribute("autocomplete", "off");
    entry.setAttribute("aria-label", prompt);
    entry.rows = 2;
    return entry;
}

function chapterRecord(heading) {
    const table = heading.parentElement.querySelector("#exercise ~ .table-scroll table");
    const sheet = document.createElement("div");
    sheet.className = "record";
    const header = document.createElement("div");
    header.className = "record-header";
    const title = document.createElement("strong");
    title.textContent = "我的记录";
    const toggle = document.createElement("button");
    toggle.type = "button";
    const examples = document.createElement("div");
    examples.id = "record-fields";
    toggle.setAttribute("aria-controls", examples.id);
    function showSamples(show) {
        toggle.textContent = show ? "收起填写示例" : "查看填写示例";
        toggle.setAttribute("aria-expanded", String(show));
        for (const sample of examples.querySelectorAll("small")) sample.hidden = !show;
    }
    toggle.onclick = () => showSamples(toggle.getAttribute("aria-expanded") !== "true");
    header.append(title, toggle);
    for (const row of table.tBodies[0].rows) {
        const prompt = row.cells[0].textContent.trim();
        const field = document.createElement("label");
        const sample = document.createElement("small");
        sample.textContent = "例　" + row.cells[1].textContent;
        field.append(prompt, sample, entryField(prompt));
        examples.append(field);
    }
    // Let readers attempt the school exercise before seeing worked answers.
    showSamples(!heading.parentElement.querySelector("#exercise ~ details"));
    sheet.append(header, examples);
    table.closest(".table-scroll").replaceWith(sheet);
    return sheet;
}

function activateWorksheet() {
    const article = document.querySelector(".lesson");
    if (!article) return;
    const exercise = article.querySelector("#exercise");
    const blanks = [...article.querySelectorAll("td")].filter(td => td.textContent.trim() === "待填");
    if (!exercise && !blanks.length) return;
    const panel = document.createElement("div");
    panel.className = "worksheet-tools";
    const message = document.createElement("p");
    message.textContent = "记录只在当前页面显示。离开前请下载，之后可在文本文件里接着写。";
    const save = document.createElement("button");
    save.type = "button";
    save.className = "reset";
    save.textContent = "下载我的记录 ↓";
    panel.append(message, save);
    if (exercise) chapterRecord(exercise).append(panel);
    else article.querySelector(".jump").after(panel);
    for (const cell of blanks) {
        const table = cell.closest("table");
        const prompt = cell.parentElement.cells[0].textContent + " " + table.rows[0].cells[cell.cellIndex].textContent;
        cell.replaceChildren(entryField(prompt));
    }
    save.addEventListener("click", () => {
        const title = (exercise || article.querySelector("h1")).textContent;
        const lines = [title, ""];
        for (const entry of article.querySelectorAll("textarea")) {
            lines.push(entry.getAttribute("aria-label"), entry.value.trim(), "");
        }
        const url = URL.createObjectURL(new Blob([lines.join("\n")], {type: "text/plain;charset=utf-8"}));
        const link = document.createElement("a");
        link.href = url;
        link.download = title + ".txt";
        document.body.append(link);
        link.click();
        link.remove();
        setTimeout(() => URL.revokeObjectURL(url), 1000);
    });
}
activateWorksheet();
// All inputs are copies of the published appendix, including its rounding.
function populate(select, rows, label, start) {
    select.replaceChildren(...rows.map((row, i) => new Option(label(row), String(i))));
    select.selectedIndex = start;
}
function decimal(x) {
    return String(Math.round(x * 1000) / 1000);
}
function bars(node, pairs, unit) {
    const max = Math.max(...pairs.map(p => p[1]));
    node.replaceChildren(...pairs.map(([name, amount], i) => {
        const row = document.createElement("div");
        row.className = "bar bar" + i;
        const label = document.createElement("span");
        label.textContent = name;
        const line = document.createElement("i");
        line.style.width = amount / max * 100 + "%";
        const track = document.createElement("div");
        track.append(line);
        const value = document.createElement("b");
        value.textContent = decimal(amount) + " " + unit;
        row.append(label, track, value);
        return row;
    }));
}
for (const view of document.querySelectorAll(".model")) {
    const rows = JSON.parse(view.dataset.rows);
    const select = view.querySelector("select");
    populate(select, rows, r => r.months + " 个月", 7);
    const toggles = view.querySelectorAll("button");
    function update() {
        const r = rows[select.selectedIndex];
        const key = view.querySelector("[aria-pressed=true]").dataset.cost;
        const base = Number(r.months) * (key ? 2 : 1);
        const names = [
            "今天就开工",
            "等到第一次降价，当天开工",
            "按以往降价速度选定开工日，不再改期",
            "今天先估算工期，每次降价再决定要不要等"
        ];
        const values = [0, r[key+"always"], r[key+"fixed"], r[key+"release"]];
        const amounts = values.map(v => base * (100 - v) / 100);
        const unit = key ? "分" : "个月";
        view.querySelector(".measure").textContent = key ?
            "从今天起，等一个月计 1 分，工作一个月计 2 分。越低越好。" :
            "从今天算到做完。平均用时包括等待。";
        bars(view.querySelector(".bars"), names.map((n,i)=>[n,amounts[i]]), unit);
        const saved = base - amounts[3];
        const rule = "等一个月能省多少工作时间？预计超过" + (key ? "半" : "一") + "个月才等。";
        const diff = saved === 0 ? "与今天开工相同。" :
            "比今天开工" + (saved > 0 ? (key ? "少" : "早") : (key ? "多" : "晚")) +
            "约 " + decimal(Math.abs(saved)) + " " + unit + (key ? "。" : "做完。");
        const result = "第四种办法平均" + (key ? "得 " : "用 ") + decimal(amounts[3]) + " " + unit + "，" + diff;
        view.querySelector(".take").replaceChildren(rule, document.createElement("br"), result);
    }
    toggles.forEach(b=>b.onclick=()=>{
        toggles.forEach(t=>t.setAttribute("aria-pressed", String(t===b)));
        update();
    });
    select.onchange = update;
    update();
}
for (const view of document.querySelectorAll(".explore[data-rows]")) {
    const price = view.dataset.kind === "prices";
    const rows = JSON.parse(view.dataset.rows);
    const sel = view.querySelector("select");
    populate(sel, rows, r=>price?r.benchmark+" · "+r.threshold:r.model.replaceAll("_"," ")+" · "+r.date, price?30:16);
    function update() {
        const r = rows[sel.selectedIndex];
        const target = view.querySelector("div");
        const more = document.createElement("p");
        if (price) {
            bars(target,[["首次报价",+r.first_usd],["末次最低价",+r.last_usd]],"美元");
            more.textContent = (r.unit==="million_tokens"?"按每百万个文本单位":"按整套测试")+"计价。从 "+r.start+" 起观察 "+r.watched_months+" 个月，最后一次降价距起点 "+r.span_months+" 个月，共降价 "+(r.records-1)+" 次。";
        } else {
            bars(target,[["成功率 50%",+r.p50_minutes],["成功率 80%",+r.p80_minutes]],"分钟");
            more.textContent = "横条表示人类专家完成相应任务所需的时间。"+(r.record?"发布时，这个模型刷新了表中 50% 时间跨度的纪录。":"该模型发布时没有刷新 50% 时间跨度的纪录。");
        }
        target.append(more);
    }
    sel.onchange=update;
    update();
}
const effort = document.querySelector("#effort");
if (effort) {
    const result = effort.querySelector("output");
    const initial = result.textContent;
    effort.querySelector("[data-example]").onclick = () => {
        const example = [60, 10, 35, 5, 20, 4];
        effort.querySelectorAll("input").forEach((field, i) => { field.value = example[i]; });
        effort.requestSubmit();
    };
    effort.oninput = effort.onreset = () => { result.textContent = initial; };
    effort.onsubmit = event => {
        event.preventDefault();
        const [solo, brief, review, other, setup, n] = [...effort.querySelectorAll("input")].map(x=>x.valueAsNumber);
        const each = brief + review + other;
        const net = (solo-each)*n - setup;
        const note = net === 0 ? "两种方法总用时相同。" : "用 AI 共" + (net>0?"少":"多") + "用 " + Math.abs(net) + " 分钟。";
        const threshold = solo>each ? "如果每次花的时间相同，从第 " + (Math.floor(setup/(solo-each))+1) + " 次起，省下的时间就超过了最初设置所用的时间。" :
          "这次用 AI 没有节省时间。如果以后的用时相同，多做几次也不会更快。";
        result.textContent = "按 " + n + " 次计算，原方法用 " + solo*n + " 分钟，用 AI 共花 " + (setup+each*n) + " 分钟，已计入首次设置。" + note + threshold;
    };
}
