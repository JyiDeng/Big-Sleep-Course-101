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
function activateWorksheet() {
    const article = document.querySelector(".lesson");
    if (!article || !["handoff.html", "review.html"].includes(location.pathname.split("/").pop())) return;
    const blanks = [...article.querySelectorAll("td")].filter(td => td.textContent.trim() === "待填");
    if (!blanks.length) return;
    const panel = document.createElement("div");
    panel.className = "worksheet-tools";
    const message = document.createElement("p");
    message.textContent = "可以直接填写。页面不上传也不保存答案，离开前请下载文本。";
    const save = document.createElement("button");
    save.type = "button";
    save.className = "reset";
    save.textContent = "下载我的记录 ↓";
    panel.append(message, save);
    article.querySelector(".jump").after(panel);
    for (const cell of blanks) {
        const entry = document.createElement("textarea");
        entry.placeholder = "在这里填写";
        entry.setAttribute("autocomplete", "off");
        entry.setAttribute("spellcheck", "false");
        entry.rows = 2;
        const table = cell.closest("table");
        const prompt = cell.parentElement.cells[0].textContent + " " + table.rows[0].cells[cell.cellIndex].textContent;
        entry.setAttribute("aria-label", prompt);
        cell.replaceChildren(entry);
    }
    save.addEventListener("click", () => {
        const title = article.querySelector("h1").textContent;
        const lines = [title, ""];
        for (const entry of article.querySelectorAll("textarea")) {
            lines.push(entry.getAttribute("aria-label"), entry.value.trim() || "未填写", "");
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
        const names = ["立刻开始","总等下一次降价","提前定日期","按剩余工期决定"];
        const values = [0, r[key+"always"], r[key+"fixed"], r[key+"release"]];
        const amounts = values.map(v => base * (100 - v) / 100);
        const unit = key ? "月当量" : "个月";
        bars(view.querySelector(".bars"), names.map((n,i)=>[n,amounts[i]]), unit);
        const saved = base - amounts[3];
        const label = key ? "总成本按等待月数加两倍工作月数计。" : "用时包含等待。";
        const result = saved === 0 ? "与立刻开始相同" : "比立刻开始" + (saved>0?"少":"多") + "约 " + decimal(Math.abs(saved)) + " " + unit;
        view.querySelector(".take").textContent = label + "按剩余工期决定，平均" + result + "。";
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
            more.textContent = "横条表示人类专家完成相应任务所需的时间。"+(r.record?"发布时，这个模型刷新了表中 50% 时间跨度的纪录。":"该模型发布时，表中已有模型的 50% 时间跨度更长。");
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
    effort.oninput = effort.onreset = () => { result.textContent = initial; };
    effort.onsubmit = event => {
        event.preventDefault();
        const [solo, brief, review, other, setup, n] = [...effort.querySelectorAll("input")].map(x=>x.valueAsNumber);
        const each = brief + review + other;
        const net = (solo-each)*n - setup;
        const note = net === 0 ? "两种方法总用时相同。" : "协作共" + (net>0?"少":"多") + "用 " + Math.abs(net) + " 分钟。";
        const threshold = solo>each ? "用时不变时，从第 " + (Math.floor(setup/(solo-each))+1) + " 次起，累计节约的时间超过配置用时。" :
          "单次协作用时没有减少，重复使用也不会节省总时间。";
        result.textContent = "按 " + n + " 次计算，原方法用 " + solo*n + " 分钟，协作用 " + (setup+each*n) + " 分钟，包含一次性配置。" + note + threshold + "一次观察不能说明以后每次都一样。";
    };
}
