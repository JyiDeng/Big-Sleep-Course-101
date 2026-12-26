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
