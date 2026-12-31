// Offline prompt builder. Only the Copy button interacts with the clipboard.
(() => {
  const el = id => document.getElementById(id);
  const en = document.documentElement.lang === "en";
  const panel = el("picker");
  const example = document.querySelector("main pre.text");
  if (!panel || !example) return;
  const origin = el("origin"), target = el("target"), subset = el("subset");
  const result = el("request"), status = el("feedback"), copy = el("copy");
  function refresh() {
    const custom = origin.value === "custom";
    el("custom-source").hidden = !custom;
    const src = custom ? el("other-url").value.trim() : origin.value;
    status.textContent = "";
    copy.disabled = false;
    if (custom && !/^(?:https:\/\/|git@|ssh:\/\/(?:git@)?)[a-zA-Z0-9.-]+[/:][a-zA-Z0-9._~%/-]+$/.test(src)) {
      copy.disabled = true;
      result.textContent = en ? "Use a Git URL without credentials or query parameters." :
        "请填写不含凭据或查询参数的 Git 仓库地址。";
      return;
    }
    const key = subset.value;
    const category = subset.selectedOptions[0].textContent;
    const all = key === "all";
    const single = subset.selectedOptions[0].closest("optgroup")?.id === "individual";
    const to = target.value;
    if (en) {
      const scope = all ? "all skills" : single ? "only " + key : "only the " + category + " skills (group " + key + ")";
      const where = src || "the current repository";
      result.textContent = "Install " + scope + " from " + where + " for " + (to || "me") +
        " and verify the installation using INSTALL.en.md.";
    } else {
      const label = /^[A-Z]/.test(category) ? " " + category + " " : category;
      const scope = all ? "全部技能" : single ? " " + key : label + "类技能";
      const where = src ? " " + src + " 里的" : "当前仓库的";
      result.textContent = "请帮我" + (to ? "在 " + to + " " : "") + (all ? "安装" : "只安装") +
        where + scope + "，并按 INSTALL.md 核验。";
    }
  }
  panel.addEventListener("input", refresh);
  panel.addEventListener("change", refresh);
  copy.addEventListener("click", async () => {
    const text = result.textContent;
    let ok = false;
    try {
      await navigator.clipboard.writeText(text);
      ok = true;
    } catch {
      const range = document.createRange();
      range.selectNodeContents(result);
      const selection = window.getSelection();
      selection.removeAllRanges();
      selection.addRange(range);
      try { ok = document.execCommand("copy"); } catch {}
    }
    status.textContent = ok ? (en ? "Copied. Paste it into your client." : "已复制，粘贴到客户端即可") :
      (en ? "Prompt selected. Copy it manually." : "已选中指令，请手动复制");
  });
  refresh();
  example.after(panel);
  example.hidden = true;
  panel.hidden = false;
})();
