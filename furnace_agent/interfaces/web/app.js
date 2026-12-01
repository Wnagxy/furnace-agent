"use strict";

const $ = (id) => document.getElementById(id);
const TERMINAL = new Set(["completed", "partial", "failed", "cancelled", "needs_input"]);
const STAGES = ["accepted", "outer", "hwp_retrieval", "executing", "inner", "validating", "outer_review", "risk_narrative", "finished"];
const STAGE_LABELS = {executing: "正在查询数据或调用计算程序",accepted: "问题已提交，等待处理", outer: "外层正在整理问题与工作指导", inner: "Hermes 正在检索资料、阅读原文并分析", validating: "正在核验引用与读取记录", outer_review: "外层正在复核回答完整性与证据边界", finished: "回答已完成"};
const STATE_LABELS = {completed: "回答已完成", partial: "已返回部分结果，请查看限制说明", failed: "任务未能完成", cancelled: "任务已取消", needs_input: "需要补充信息"};
const COMPOSER = {send:["发送","i-arrow"],creating:["正在创建聊天","i-creating"],
  running:["暂停分析","i-pause-analysis"],paused:["继续分析","i-resume-analysis"]};
STATE_LABELS.paused = "分析已暂停";
STAGE_LABELS.paused = "分析已暂停，点击继续分析恢复";
STAGE_LABELS.risk_narrative = "正在综合分析并核对回答依据";
STAGE_LABELS.waiting_remote = "等待算法结果，完成后自动继续分析";
STATE_LABELS.waiting_remote = "等待算法结果";
STAGE_LABELS.hwp_retrieval = "HWP 正在检索图谱与原文索引";
const RETRIEVAL_LABELS = {combined: "综合检索", wiki: "Wiki 搜索", hwp: "HWP 搜索"};
let currentUser = null;
let csrfToken = "";
let adminView = null;
let task = null;
let busy = false;
let startedAt = 0;
let pollTimer = null;
let clockTimer = null;
let currentSource = "";
let currentSourceLocator = "";
let sourceRequest = 0;
let viewEpoch = 0;
let historyOffset = null;
let activeQuestion = "";
let composing = false;
let changingTask = false;
let transcriptFor = null;

function element(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text !== undefined) node.textContent = text;
  return node;
}

function notice(message, error = false) {
  $("notice").textContent = message;
  $("notice").className = "notice" + (error ? " error" : "");
  $("notice").hidden = !message;
}

async function api(path, options = {}) {
  const controller = new AbortController();
  const timeout = setTimeout(() => controller.abort(), 30000);
  const method = (options.method || "GET").toUpperCase();
  const headers = {"Content-Type": "application/json", ...options.headers};
  if (csrfToken && method !== "GET" && method !== "HEAD") headers["X-CSRF-Token"] = csrfToken;
  try {
    const response = await fetch(path, {...options, signal: controller.signal, headers});
    const body = await response.json().catch(() => ({}));
    if (!response.ok) {
      const detail = typeof body.detail === "string" ? body.detail : "";
      if (response.status === 401) {
        // 首次访问（尚未登录）不提示“失效”，只有使用中会话丢失才提示。
        const lost = !!currentUser;
        showLogin(lost ? "登录已失效，请重新登录。" : "");
        throw new Error(lost ? "登录已失效，请重新登录。" : "请先登录。");
      }
      if (detail === "password_change_required") { openPasswordDialog(true); throw new Error("请先修改密码。"); }
      if (detail === "csrf_required") throw new Error("页面状态已过期，请刷新页面后重试。");
      if (detail === "admin_required") throw new Error("需要管理员权限。");
      if (response.status === 403) throw new Error("当前账号没有访问这项任务的权限。");
      if (response.status === 404) throw new Error("任务或证据不存在，可能已被清理。");
      throw new Error(typeof body.message === "string" ? body.message : (detail ? detail : "请求失败（HTTP " + response.status + "）。"));
    }
    return body;
  } catch (error) {
    if (error.name === "AbortError") throw new Error("服务响应超时。任务可能仍在运行，可以稍后刷新页面恢复查看。");
    if (error instanceof TypeError) throw new Error("无法连接项目服务，请检查项目服务终端是否仍在运行。");
    throw error;
  } finally { clearTimeout(timeout); }
}

// All record reads route through the owning account; admin cross-user views
// use the read-only admin endpoints instead of the normal workspace ones.
function taskBase(id) {
  return adminView ? "/admin/users/" + encodeURIComponent(adminView.id) + "/tasks/" + encodeURIComponent(id)
    : "/analysis/tasks/" + encodeURIComponent(id);
}

function showLogin(message = "") {
  currentUser = null; csrfToken = ""; adminView = null;
  viewEpoch++; stopTimers();
  $("login-message").textContent = message;
  $("login-screen").hidden = false;
  document.body.classList.add("logged-out");
  $("user-button").hidden = true; $("user-menu").hidden = true;
  $("admin-view-banner").hidden = true; $("question-form").hidden = false;
}

function enterWorkspace() {
  $("login-screen").hidden = true;
  document.body.classList.remove("logged-out");
  $("user-button").hidden = false;
  $("user-name").textContent = currentUser.display_name || currentUser.username;
  $("menu-admin").hidden = currentUser.role !== "admin";
  resetChat();
  $("history-list").replaceChildren();
}

function setBusy(value) {
  busy = value;
  if (adminView) { $("submit-button").disabled = true; $("cancel-button").hidden = true; $("retrieval-mode").disabled = true; return; }
  const mode = composing || (busy && !task?.state) ? "creating" : task?.state === "paused" ? "paused" : busy ? "running" : "send";
  const button = $("submit-button"), [label, icon] = COMPOSER[mode];
  button.dataset.mode = mode;
  button.type = mode === "send" ? "submit" : "button";
  button.title = label; button.setAttribute("aria-label", label);
  button.querySelector("use").setAttribute("href", "#" + icon);
  button.disabled = mode === "creating" || changingTask;
  $("retrieval-mode").disabled = mode !== "send";
  $("cancel-button").hidden = !["running", "paused"].includes(mode);
  $("cancel-button").disabled = changingTask;
}

function updateProgress(value) {
  $("progress").hidden = false;
  $("hwp-progress-step").hidden = (value.brief?.retrieval_mode || value.retrieval_mode || $("retrieval-mode").value) === "wiki";
  const terminal = TERMINAL.has(value.state);
  const stage = value.state === "completed" ? "finished" : (value.stage || "accepted");
  $("progress-title").textContent = terminal ? STATE_LABELS[value.state] : (STAGE_LABELS[stage] || "正在处理任务");
  if (value.state === "waiting_remote" && value.remote_wait_reason) {
    $("progress-title").textContent = value.remote_wait_reason;
  }
  if (!terminal && stage === "inner" && value.inner_attempt > 1) {
    $("progress-title").textContent = (value.inner_phase === "semantic_revision" ? "Hermes 正在按外层意见定点修改" : "Hermes 正在补读或修正引用") + "（第 " + value.inner_attempt + " 次执行）";
  }
  $("progress").classList.toggle("done", terminal);
  $("progress").classList.toggle("paused", value.state === "paused");
  const direct = value.request_context?.execution_plan?.length > 0;
  const index = STAGES.indexOf(stage);
  for (const item of $("progress-steps").children) {
    item.hidden = direct ? !["accepted","outer","executing","finished"].includes(item.dataset.stage) : item.dataset.stage === "executing" || (item.dataset.stage === "hwp_retrieval" && value.brief?.retrieval_mode === "wiki");
    const at = STAGES.indexOf(item.dataset.stage);
    item.className = at < index ? "passed" : at === index ? "current" : "";
  }
}

function knowledgeEvidence() { return (task?.evidence || []).filter((item) => item.kind === "knowledge"); }

function reference(id, label = null) {
  const all = knowledgeEvidence();
  const index = all.findIndex((item) => item.evidence_id === id);
  if (index < 0) return document.createTextNode("");
  const a = element("a", "reference-link", label || (/^E\d+$/.test(id) ? "证据 " + id : "来源 " + (index + 1)));
  a.href = "#evidence-" + encodeURIComponent(id);
  a.dataset.evidence = id;
  a.title = all[index].title + " · " + all[index].locator;
  return a;
}

function sourceForLink(target) {
  const normalized = target.replaceAll("\\", "/");
  if (/^source_[1-9]\d*$/.test(normalized)) {
    const id = task?.wiki_citation_mapping?.[normalized];
    return knowledgeEvidence().find(e => e.evidence_id === id && e.verified_full_text);
  }
  return knowledgeEvidence().find((e) => /^E\d+$/.test(e.evidence_id) ?
    new RegExp("\\b" + e.evidence_id + "\\b").test(normalized) :
    (normalized.includes(e.evidence_id) || (e.source_ref && normalized.includes(e.source_ref))));
}

// Only construct safe DOM nodes. Model HTML is always displayed as text.
function inline(node, text, linkEvidence = true) {
  const pattern = /(\*\*([^*]+)\*\*|`([^`]+)`|\[([^\]]+)\]\(([^)]+)\)|\[(E\d{3,}|source_[1-9]\d*)\])/g;
  let previous = 0;
  for (const match of text.matchAll(pattern)) {
    node.append(document.createTextNode(text.slice(previous, match.index)));
    if (match[2]) { const strong = element("strong"); inline(strong, match[2], linkEvidence); node.append(strong); }
    else if (match[3]) node.append(element("code", "", match[3]));
    else if (match[6]) {
      const evidence = linkEvidence && sourceForLink(match[6]);
      const label = match[6].startsWith("E") ? match[0] : null;
      node.append(evidence ? reference(evidence.evidence_id, label) : document.createTextNode(match[0]));
    }
    else {
      const evidence = linkEvidence && sourceForLink(match[5]);
      if (evidence) {
        const a = element("a", "", match[4]);
        a.href = "#evidence-" + encodeURIComponent(evidence.evidence_id);
        a.dataset.evidence = evidence.evidence_id;
        node.append(a);
      } else node.append(document.createTextNode(match[4] + "（" + match[5] + "）"));
    }
    previous = match.index + match[0].length;
  }
  node.append(document.createTextNode(text.slice(previous)));
}

function appendAnswerSources(host, result) {
  const selected = new Set(result?.knowledge_evidence_ids || []);
  const sources = knowledgeEvidence().filter(item => item.verified_full_text && selected.has(item.evidence_id));
  if (!sources.length) return;
  const section = element("section", "risk-reports");
  const list = element("ul");
  for (const source of sources) {
    const range = /^lines:(\d+)-(\d+)$/.exec(source.locator || "");
    const location = range ? "第 " + range[1] + "–" + range[2] + " 行" : source.locator;
    const row = element("li");
    row.append(reference(source.evidence_id, [source.title, location].filter(Boolean).join(" · ")));
    list.append(row);
  }
  section.append(element("h3", "", "参考原文"), list);
  host.append(section);
}

function markdown(container, text, linkEvidence = true) {
  const lines = text.replaceAll("\r", "").split("\n");
  let i = 0;
  while (i < lines.length) {
    const line = lines[i];
    if (!line.trim()) { i++; continue; }
    if (line.startsWith("```")) {
      const content = [];
      i++;
      while (i < lines.length && !lines[i].startsWith("```")) content.push(lines[i++]);
      const pre = element("pre");
      pre.append(element("code", "", content.join("\n")));
      container.append(pre); i++; continue;
    }
    const heading = line.match(/^(#{1,6})\s+(.+)/);
    if (heading) {
      const h = element("h" + Math.min(heading[1].length + 1, 4));
      inline(h, heading[2], linkEvidence); container.append(h); i++; continue;
    }
    if (line.includes("|") && i + 1 < lines.length && /^\s*\|?\s*:?-{3,}/.test(lines[i + 1])) {
      const table = element("table");
      const row = (value, header) => {
        const tr = element("tr");
        for (const cell of value.replace(/^\s*\||\|\s*$/g, "").split("|")) {
          const td = element(header ? "th" : "td"); inline(td, cell.trim(), linkEvidence); tr.append(td);
        }
        return tr;
      };
      const head = element("thead"); head.append(row(line, true)); table.append(head); i += 2;
      const body = element("tbody");
      while (i < lines.length && lines[i].includes("|") && lines[i].trim()) body.append(row(lines[i++], false));
      table.append(body); container.append(table); continue;
    }
    const list = line.match(/^\s*(?:([-*])|(\d+)[.、])\s+(.+)/);
    if (list) {
      const ul = element(list[2] ? "ol" : "ul");
      if (list[2]) ul.start = Number(list[2]);
      while (i < lines.length) {
        const item = lines[i].match(/^\s*(?:([-*])|(\d+)[.、])\s+(.+)/);
        if (!item || Boolean(item[2]) !== Boolean(list[2])) break;
        const li = element("li"); inline(li, item[3], linkEvidence); ul.append(li); i++;
      }
      container.append(ul); continue;
    }
    const p = element(line.startsWith("> ") ? "blockquote" : "p");
    inline(p, line.replace(/^> /, ""), linkEvidence); container.append(p); i++;
  }
}

function renderEvidence() {
  const evidence = knowledgeEvidence();
  $("evidence-count").textContent = evidence.length;
  if (!evidence.length) {
    $("evidence-list").replaceChildren(element("div", "evidence-empty", "本次暂无可展示的原文证据。"));
    return;
  }
  $("evidence-list").replaceChildren();
  evidence.forEach((item, index) => {
    const a = element("a", "evidence-card");
    a.href = "#evidence-" + encodeURIComponent(item.evidence_id);
    a.dataset.evidence = item.evidence_id;
    const top = element("div", "evidence-top");
    top.append(element("span", "evidence-number", /^E\d+$/.test(item.evidence_id) ? item.evidence_id : String(index + 1).padStart(2, "0")), element("span", "evidence-title", item.title));
    const location = /^lines:(\d+)-(\d+)$/.exec(item.locator || "");
    a.append(top, element("p", "", location ? "原文第 " + location[1] + "–" + location[2] + " 行" : item.locator),
      element("p", "", item.verified_full_text ? "读取与版本已核验" : "未完成读取核验"),
      element("span", "view-source", "查看对应原文 ↗"));
    $("evidence-list").append(a);
  });
}

function validationMessage(error) {
  if (typeof error === "string") return error;
  const wikiSummary = /(^|\/)(concepts|comparisons)\//.test((error.path || "").replaceAll("\\", "/"));
  const jsonFailure = /Expecting value|JSONDecodeError|Unterminated string|Extra data/.test(error.detail || "");
  const labels = {
    citation_not_original: "引用了Wiki整理页，需要回读raw/text下的论文原文",
    invalid_citation: wikiSummary ? "引用了Wiki整理页，需要回读raw/text下的论文原文" : "引用文件不属于本次可核验的论文原文，或引用路径无效",
    duplicate_citation_id: "引用编号重复",
    citation_not_read: "引用行段没有被完整读取",
    source_version_changed: "原文在本次执行期间发生变化",
    invalid_citation_range: "引用行号超出原文范围",
    invalid_inner_schema: "模型返回的结构不符合要求",
    invalid_inner_json: "模型未返回唯一、完整的JSON结果，无法解析答案格式",
    unknown_evidence_id: "回答使用了程序证据清单中不存在的编号",
    missing_answer_evidence: "回答没有选择可核验的原文证据",
    invalid_inner_result: jsonFailure ? "模型返回文本无法按JSON解析，属于答案格式错误" : "模型结果未通过校验"
  };
  const parts = [labels[error.code] || error.message || error.code || "校验未通过"];
  if (error.format_reason) parts.push(error.format_reason);
  if (error.line && error.column) parts.push("JSON第 " + error.line + " 行、第 " + error.column + " 列");
  if (error.path) parts.push("文件：" + error.path);
  if (error.citation_id) parts.push("引用：" + error.citation_id);
  if (error.unknown_ids?.length) parts.push("未知编号：" + error.unknown_ids.join("、"));
  if (error.missing_ranges?.length) parts.push("缺少读取行段：" + error.missing_ranges.map(([a, b]) => a === b ? String(a) : a + "–" + b).join("、"));
  return parts.join("；");
}

function findingStatus(item, kind) {
  if (kind === "hypotheses") return {
    label: item.interpretation === "unverified" ? "假说 / 推断，结论尚未证实" : "文献假说 / 分析推断",
    explanation: "这是结论性质，不是原文读取状态。即使来源已读取核验，也不表示该假说成立。"
  };
  if (item.interpretation === "unverified") return {
    label: "本条结论尚待核实",
    explanation: "标注针对结论的可靠性。原文是否实际读取，请查看来源卡片上的读取与版本状态。"
  };
  return null;
}

function renderTask() {
  updateProgress(task);
  showChatQuestion(activeQuestion);
  const result = task.result;
  $("answer").replaceChildren();
  if (result?.blocks?.length) { /* Readable result summaries are rendered below. */ }
  else if (result?.answer) markdown($("answer"), result.answer);
  else $("answer").append(element("p", "", task.state === "cancelled" ? "本次任务已取消。" : "本次任务没有返回可展示的答案，请查看上方提示。"));
  $("copy-answer").hidden = !result?.answer;
  renderEvidence();
  const groups = [["证据与结论", result?.observations, "observations"], ["候选解释", result?.hypotheses, "hypotheses"], ["改善建议", result?.recommendations, "recommendations"]];
  $("findings").replaceChildren();
  let hasFindings = false;
  for (const [label, findings, kind] of groups) {
    if (!findings?.length) continue;
    hasFindings = true;
    const section = element("section", "findings");
    section.append(element("h3", "", label));
    for (const item of findings) {
      const card = element("div", "finding");
      card.append(element("div", "", item.text));
      for (const id of item.evidence_ids || []) card.append(reference(id));
      const status = findingStatus(item, kind);
      if (status) {
        const badge = element("small", "finding-status", status.label);
        badge.title = status.explanation;
        card.append(badge);
      }
      section.append(card);
    }
    $("findings").append(section);
  }
  $("findings").hidden = !hasFindings;
  const limitations = [...(result?.limitations || []), ...(result?.follow_up_questions || [])];
  $("limitations").replaceChildren();
  $("limitations").hidden = !limitations.length;
  $("limitations").className = "limitations";
  if (limitations.length) {
    $("limitations").append(element("h3", "", "适用条件与限制"));
    const ul = element("ul"); limitations.forEach((text) => ul.append(element("li", "", text)));
    $("limitations").append(ul);
  }
  const brief = task.brief;
  $("guidance").hidden = !brief;
  $("guidance-content").replaceChildren();
  if (brief) {
    const labels = {data_query: "数据查询", calculation: "指标计算", attribution: "原因分析", knowledge_qa: "知识问答", state_analysis: "状态分析", improvement: "改善建议", combined: "综合分析", general_chat: "普通聊天"};
    $("guidance-content").append(element("p", "", (labels[brief.intent] || brief.intent) + " · " + (brief.complexity === "complex" ? "复杂任务" : "简单任务")), element("p", "", brief.complexity_reason));
    const goals = element("ul"); (brief.goals || []).forEach((goal) => goals.append(element("li", "", goal)));
    $("guidance-content").append(goals, element("p", "", "工作技能：" + (brief.skills || []).map((s) => s.id).join("、")));
    if (brief.plan?.length) {
      const plan = element("ol"); brief.plan.forEach((step) => plan.append(element("li", "", step)));
      $("guidance-content").append(plan);
    }
  }
  $("result-meta").hidden = false;
  const timings = [];
  if (typeof task.outer_seconds === "number") timings.push("外层 " + Math.round(task.outer_seconds) + " 秒");
  if (typeof task.inner_seconds === "number") timings.push("内层 " + Math.round(task.inner_seconds) + " 秒");
  if (typeof task.hwp_seconds === "number") timings.push("HWP " + Math.round(task.hwp_seconds) + " 秒");
  if (typeof task.outer_review?.seconds === "number") timings.push("复核 " + Math.round(task.outer_review.seconds) + " 秒");
  $("result-meta").textContent = "任务 " + task.task_id + " · " + (RETRIEVAL_LABELS[brief?.retrieval_mode || "wiki"]) + " · " + knowledgeEvidence().length + " 段原文证据" + (timings.length ? " · " + timings.join(" / ") : "");
  const warnings = [];
  const review = task.outer_review;
  const reviewLabels = {not_requested: "前置程序校验未完成，未进入模型复核", skipped: "按配置跳过模型复核", running: "模型复核进行中", not_completed: "未完成模型复核", no_issues_found: "模型复核未发现问题（不代表专业结论或现场可实施性已确认）", issues_found: "模型复核发现问题"};
  if (review) {
    $("result-meta").textContent += " · " + (reviewLabels[review.status] || review.status);
    if (review.status === "not_completed") warnings.push("未完成模型复核：" + review.reason +
      (review.reason === "review_timeout" && typeof review.timeout_seconds === "number" ? "（本次上限 " + Math.round(review.timeout_seconds) + " 秒）" : ""));
    if (review.revision_status === "program_validated_not_rereviewed") warnings.push("已按复核反馈修改并通过程序校验；修改后的答案未再次模型复核。");
    if (review.revision_status === "shared_repair_budget_exhausted") warnings.push("修正预算已用于程序校验，复核问题尚未处理。");
    for (const [index, issue] of (review.issues || []).entries()) {
      warnings.push((index + 1) + "、" + issue.problem + (issue.suggested_checks.length ? "；建议：" + issue.suggested_checks.join("；") : ""));
    }
  }
  if (task.state !== "completed") warnings.push(STATE_LABELS[task.state] || "任务尚未完成");
  if (brief?.orchestration_degraded) {
    const code=brief.orchestration_error?.code;
    const reason=code === "outer_not_configured" ? "当前服务未启用外层模型，本次使用本地备用解析。"
      : code === "outer_invalid_output" ? "外层模型返回的格式不符合要求，本次使用备用解析。"
      : code === "outer_http_error" ? `外层模型接口返回HTTP ${brief.orchestration_error.status_code}，本次使用备用解析。`
      : code === "outer_connection_error" ? "外层模型连接失败或超时，本次使用备用解析。"
      : "外层模型调用未成功，本次使用备用解析。";
    warnings.push(reason);
  }
  if (task.error) warnings.push("执行信息：" + (task.error.code || task.error.message || "未知错误"));
  if (task.error) {
    const errors = task.error.details?.validation_errors || task.validation_errors || [];
    errors.forEach((error) => warnings.push("具体原因：" + validationMessage(error)));
  }
  const hasFinalAnswer = ["completed", "partial"].includes(task.state) &&
    Boolean(result?.answer || result?.blocks?.length || task.presentation);
  notice(hasFinalAnswer ? "" : warnings.join("\n"), task.state === "failed");
  const resultJumps = renderStructuredResult();
  $("chat-response").replaceChildren();
  const summary = result?.answer || (result?.blocks?.length ? result.blocks.map(b => {
    const view = ResultView.describe(b, task.request_context);
    return "### " + view.title + "\n\n" + view.paragraphs.join("\n\n");
  }).join("\n\n") : (task.remote_wait_reason || STATE_LABELS[task.state] || ""));
  markdown($("chat-response"), summary);
  $("chat-response").hidden = false;
  $("open-result").hidden = !result || task.brief?.intent === "general_chat";
  $("resume-clarification").hidden = (task.state !== "needs_input" && !task.retry_remote) || Boolean(adminView);
  $("resume-clarification").textContent = task.retry_remote ? "重试未完成的计算" : "补充信息";
  $("copy-answer").hidden = !result;
  renderFiles();
  if(["risk_analysis","circulation_erosion_risk"].includes(task.presentation?.intent)) {
    RiskView.render(task.presentation);
  } else if (resultJumps.length) {
    const links = element("div", "risk-row-links");
    for (const {label, open} of resultJumps) {
      const button = element("button", "text-button risk-inline-evidence", label + " ↗");
      button.onclick = open;
      links.append(button);
    }
    $("chat-response").append(links);
  }
  if (task.brief?.intent === "knowledge_qa") appendAnswerSources($("chat-response"), result);
  loadHistory().catch(error => notice(error.message, true));
  if (!adminView && task.state === "needs_input" && task.request_context?.clarifications?.length) showClarifications();
}

function stopTimers() { clearTimeout(pollTimer); clearInterval(clockTimer); }

function startClock() {
  clearInterval(clockTimer);
  const tick = () => { $("elapsed").textContent = "已用时 " + Math.max(0, Math.floor((Date.now() - startedAt) / 1000)) + " 秒"; };
  tick(); clockTimer = setInterval(tick, 1000);
}

async function loadConversation(id, epoch) {
  if (transcriptFor === id) return;
  transcriptFor = id;
  try {
    const chat = await api(taskBase(id) + "/conversation");
    if (epoch !== viewEpoch || task?.task_id !== id) return;
    activeQuestion = chat.question;
    showChatQuestion(activeQuestion);
    const prior = $("prior-turns");
    prior.replaceChildren();
    for (const turn of chat.previous_turns) {
      const section = element("section", "prior-turn");
      section.append(element("div", "user-question", turn.question));
      const answer = element("div", "chat-response");
      if (turn.answer) markdown(answer, turn.answer, false);
      else answer.append(element("p", "", STATE_LABELS[turn.state] || "未返回答案"));
      section.append(answer);
      const link = element("a", "text-button", "打开该轮 ↗");
      link.href = "/?task=" + encodeURIComponent(turn.task_id);
      link.target = "_blank"; link.rel = "noopener";
      section.append(link); prior.append(section);
    }
    prior.hidden = !chat.previous_turns.length;
    $("chat-scroll").scrollTop = $("chat-scroll").scrollHeight;
  } catch (error) {
    if (epoch === viewEpoch && task?.task_id === id) { transcriptFor = null; notice(error.message, true); }
  }
}

async function poll() {
  const epoch = viewEpoch, id = task.task_id;
  try {
    const value = await api(taskBase(id));
    if (epoch !== viewEpoch) return;
    task = value;
    loadConversation(id, epoch);
    updateProgress(task);
    if (TERMINAL.has(task.state)) {
      stopTimers(); setBusy(false); renderTask();
    } else if (task.state === "paused") { stopTimers(); setBusy(false); }
    else { setBusy(true); pollTimer = setTimeout(poll, 2000); }
  } catch (error) {
    if (epoch !== viewEpoch) return;
    clearTimeout(pollTimer);
    $("progress").classList.add("done");
    $("progress-title").textContent = "状态查询中断，任务可能仍在运行";
    notice(error.message + " 已保留任务编号，将自动重试查询。", true);
    pollTimer = setTimeout(poll, 5000);
  }
}

async function submitQuestion(event) {
  event.preventDefault();
  if (busy || composing || changingTask || task?.state === "paused") return;
  const question = $("question").value.trim();
  const retrieval_mode = $("retrieval-mode").value;
  if (!question) { $("question").focus(); return; }
  if (!currentUser) { showLogin("请先登录。"); return; }
  const previous = task;
  const epoch = ++viewEpoch;
  composing = true; setBusy(true); notice("");
  try {
    const connection = previous?.session_id ? {session_id:previous.session_id, previous_turn_id:previous.task_id} : {};
    const created = await api("/analysis/tasks", {method: "POST", body: JSON.stringify({question, retrieval_mode, ...connection})});
    if (epoch !== viewEpoch) return;
    clearChatLink(); closeDrawers(); $("clarification-dialog").close();
    task = created; transcriptFor = null;
    composing = false; activeQuestion = question; showChatQuestion(question);
    for (const id of ["chat-response", "open-result", "resume-clarification", "findings", "limitations", "guidance", "result-meta", "copy-answer"]) $(id).hidden = true;
    $("answer").replaceChildren();
    $("evidence-count").textContent = "0";
    $("evidence-list").replaceChildren(element("div", "evidence-empty", "等待本次任务返回引用证据…"));
    startedAt = Date.now(); startClock(); updateProgress(task);
    $("question").value = "";
    loadHistory().catch(error => notice(error.message, true));
    sessionStorage.setItem("furnace-last-task", JSON.stringify({id: task.task_id, uid: currentUser.id, question, retrieval_mode, startedAt}));
    setBusy(true); await poll();
  } catch (error) { if (epoch !== viewEpoch) return; composing = false; setBusy(false); notice(error.message, true); }
}

async function showEvidence(id) {
  if (!task?.task_id) return;
  const request = ++sourceRequest;
  const dialog = $("source-dialog");
  $("source-title").textContent = "正在加载原文";
  $("source-meta").textContent = "";
  $("source-content").replaceChildren(element("div", "line-text", "正在读取本次任务保存的证据…"));
  currentSource = ""; currentSourceLocator = "";
  $("copy-source").disabled = true;
  openDrawer("source-dialog");
  try {
    const value = adminView ? (task.evidence || []).find((item) => item.evidence_id === id && item.kind === "knowledge")
      : await api(taskBase(task.task_id) + "/evidence/" + encodeURIComponent(id));
    if (!value) throw new Error("原文证据不存在。");
    if (!dialog.open || request !== sourceRequest) return;
    $("source-title").textContent = value.title;
    $("source-meta").textContent = value.source_ref + " · " + value.locator + " · " + (value.verified_full_text ? "读取与版本已核验" : "未完成读取核验") + (value.retrieval_routes?.length ? " · 检索途径 " + value.retrieval_routes.map(r=>r.toUpperCase()).join(" / ") : "") + " · 版本 " + value.version;
    currentSource = value.content;
    currentSourceLocator = value.locator || "";
    renderSourceView();
    $("source-content").scrollTop = 0; $("copy-source").disabled = false;
  } catch (error) { if (dialog.open && request === sourceRequest) { $("source-title").textContent = "原文暂不可用"; $("source-content").replaceChildren(element("div", "line-text", error.message)); } }
}

function renderSourceView() {
  const content = $("source-content");
  content.replaceChildren();
  if (window.renderSourceDocument && window.marked && window.DOMPurify && window.katex) {
    renderSourceDocument(content, currentSource);
  } else {
    const locator = /^lines:(\d+)-(\d+)$/.exec(currentSourceLocator);
    content.append(element("p", "source-render-fallback", "排版组件未加载，暂显示原始文本。"));
    currentSource.split(/\r?\n/).forEach((text, offset) => {
      const row = element("div", "source-line");
      row.append(element("span", "line-number", locator ? String(Number(locator[1]) + offset) : "·"), element("span", "line-text", text || " "));
      content.append(row);
    });
  }
  content.scrollTop = 0;
}


async function copy(text, button) {
  try {
    await navigator.clipboard.writeText(text);
    const original = button.textContent; button.textContent = "已复制";
    setTimeout(() => { button.textContent = original; }, 1600);
  } catch { notice("浏览器未允许复制，请手动选中文字复制。", true); }
}

$("question-form").addEventListener("submit", submitQuestion);
$("question").addEventListener("keydown", (event) => {
  // Enter may still belong to the IME even when isComposing has cleared.
  if (event.key !== "Enter" || event.isComposing || event.keyCode === 229) return;
  if (event.altKey) {
    event.preventDefault();
    const input = event.currentTarget;
    const {selectionStart, selectionEnd, maxLength} = input;
    if (maxLength < 0 || input.value.length - (selectionEnd - selectionStart) < maxLength) {
      input.setRangeText("\n", selectionStart, selectionEnd, "end");
    }
    return;
  }
  if (event.shiftKey && !event.ctrlKey && !event.metaKey) return;
  event.preventDefault();
  const submit = $("submit-button");
  if (!event.repeat && !submit.disabled && submit.dataset.mode === "send") {
    $("question-form").requestSubmit();
  }
});
document.addEventListener("click", (event) => {
  const close = event.target.closest("[data-close]");
  if (close) $(close.dataset.close).close();
  const suggestion = event.target.closest("[data-question]");
  if (suggestion && !busy) { $("question").value = suggestion.dataset.question; $("question").focus(); }
  const link = event.target.closest("[data-evidence]");
  if (link) { event.preventDefault(); showEvidence(link.dataset.evidence); }
  if (!event.target.closest(".user-menu-wrap")) $("user-menu").hidden = true;
});

$("login-password-toggle").onclick = () => {
  const input = $("login-password"), show = input.type === "password";
  input.type = show ? "text" : "password";
  const button = $("login-password-toggle");
  button.setAttribute("aria-pressed", String(show));
  button.setAttribute("aria-label", show ? "隐藏密码" : "显示密码");
  button.title = show ? "隐藏密码" : "显示密码";
  $("login-eye-use").setAttribute("href", show ? "#i-eye-off" : "#i-eye");
};
$("login-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  const button = $("login-submit");
  button.disabled = true; button.textContent = "正在登录…"; $("login-message").textContent = "";
  try {
    const response = await fetch("/auth/login", {method: "POST", headers: {"Content-Type": "application/json"},
      body: JSON.stringify({username: $("login-username").value.trim(), password: $("login-password").value})});
    const body = await response.json().catch(() => ({}));
    if (!response.ok) throw new Error(typeof body.detail === "string" ? body.detail : "登录失败（HTTP " + response.status + "）。");
    currentUser = body.user; csrfToken = body.csrf_token;
    $("login-password").value = "";
    enterWorkspace();
    if (body.must_change_password) { openPasswordDialog(true); return; }
    await loadHistory(); await openLinkedTask();
  } catch (error) {
    $("login-message").textContent = error instanceof TypeError ? "无法连接项目服务，请稍后重试。" : error.message;
  } finally { button.disabled = false; button.textContent = "登录"; }
});

let forcedPassword = false;
function openPasswordDialog(forced = false) {
  forcedPassword = forced;
  $("password-hint").hidden = !forced;
  $("password-close").hidden = forced;
  $("password-message").textContent = "";
  $("password-form").reset();
  if (!$("password-dialog").open) $("password-dialog").showModal();
}
$("password-dialog").addEventListener("cancel", (event) => { if (forcedPassword) event.preventDefault(); });
$("password-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  if ($("password-new").value !== $("password-confirm").value) { $("password-message").textContent = "两次输入的新密码不一致。"; return; }
  const button = $("password-submit");
  button.disabled = true; $("password-message").textContent = "";
  try {
    const body = await api("/auth/change-password", {method: "POST", body: JSON.stringify({
      current_password: $("password-current").value, new_password: $("password-new").value})});
    currentUser = body.user; csrfToken = body.csrf_token;
    forcedPassword = false;
    $("password-dialog").close();
    $("user-name").textContent = currentUser.display_name || currentUser.username;
    await loadHistory();
  } catch (error) { $("password-message").textContent = error.message; }
  finally { button.disabled = false; }
});

async function logout() {
  try { await api("/auth/logout", {method: "POST"}); } catch { /* 本地状态仍需清理 */ }
  resetChat();
  $("history-list").replaceChildren(element("p", "history-empty", "登录后查看历史记录"));
  $("history-more").hidden = true;
  showLogin("已退出登录。");
}
$("user-button").onclick = () => { $("user-menu").hidden = !$("user-menu").hidden; };
$("menu-password").onclick = () => { $("user-menu").hidden = true; openPasswordDialog(false); };
$("menu-logout").onclick = () => { $("user-menu").hidden = true; logout(); };
$("menu-admin").onclick = () => { $("user-menu").hidden = true; openAdmin(); };

let editingUser = null;
async function openAdmin() {
  $("admin-message").textContent = "";
  $("admin-dialog").showModal();
  try { await refreshAdminUsers(); } catch (error) { $("admin-message").textContent = error.message; }
}
async function refreshAdminUsers() {
  const body = await api("/admin/users");
  const tbody = $("admin-users-body");
  tbody.replaceChildren();
  for (const user of body.items) {
    const tr = element("tr");
    tr.append(element("td", "", user.username), element("td", "", user.display_name),
      element("td", "", user.role === "admin" ? "管理员" : "测试人员"),
      element("td", "", user.enabled ? "启用" : "已停用"),
      element("td", "", String(user.session_count)),
      element("td", "", user.last_login_at ? new Date(user.last_login_at).toLocaleString() : "从未登录"));
    const passwordCell = element("td", "admin-password");
    if (user.initial_password) {
      const code = element("code", "", user.initial_password);
      const copyButton = element("button", "text-button", "复制");
      copyButton.type = "button"; copyButton.onclick = () => copy(user.initial_password, copyButton);
      passwordCell.append(code, copyButton);
    } else passwordCell.textContent = user.must_change_password ? "未记录（重置后可见）" : "已修改";
    tr.append(passwordCell);
    const actions = element("td", "admin-actions");
    const edit = element("button", "text-button", "编辑");
    edit.type = "button"; edit.onclick = () => openAdminEdit(user);
    const records = element("button", "text-button", "查看记录");
    records.type = "button"; records.onclick = () => { $("admin-dialog").close(); enterAdminView(user); };
    actions.append(edit, records);
    tr.append(actions);
    tbody.append(tr);
  }
}
$("admin-create-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  const data = Object.fromEntries(new FormData(event.target));
  const payload = {username: data.username.trim(), display_name: data.display_name.trim(), role: data.role};
  if (data.password) payload.password = data.password;
  try {
    const body = await api("/admin/users", {method: "POST", body: JSON.stringify(payload)});
    $("admin-message").textContent = "已创建 " + body.user.username +
      (body.initial_password ? "，初始密码：" + body.initial_password + "（首次登录需修改）" : "（首次登录需修改密码）");
    event.target.reset();
    await refreshAdminUsers();
  } catch (error) { $("admin-message").textContent = error.message; }
});
function openAdminEdit(user) {
  editingUser = user;
  const form = $("admin-edit-form");
  form.username.value = user.username;
  form.display_name.value = user.display_name;
  form.role.value = user.role;
  $("admin-edit-toggle").textContent = user.enabled ? "停用账号" : "启用账号";
  $("admin-edit-message").textContent = "";
  $("admin-edit-dialog").showModal();
}
$("admin-edit-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  const data = Object.fromEntries(new FormData(event.target));
  try {
    await api("/admin/users/" + encodeURIComponent(editingUser.id), {method: "PATCH", body: JSON.stringify({
      username: data.username.trim(), display_name: data.display_name.trim(), role: data.role})});
    $("admin-edit-dialog").close();
    await refreshAdminUsers();
  } catch (error) { $("admin-edit-message").textContent = error.message; }
});
$("admin-edit-toggle").onclick = async () => {
  try {
    await api("/admin/users/" + encodeURIComponent(editingUser.id), {method: "PATCH", body: JSON.stringify({enabled: !editingUser.enabled})});
    $("admin-edit-dialog").close();
    await refreshAdminUsers();
  } catch (error) { $("admin-edit-message").textContent = error.message; }
};
$("admin-edit-reset").onclick = async () => {
  try {
    const body = await api("/admin/users/" + encodeURIComponent(editingUser.id) + "/reset-password", {method: "POST", body: JSON.stringify({})});
    $("admin-edit-message").textContent = "已重置" + (body.initial_password ? "，新初始密码：" + body.initial_password : "") +
      "；该用户旧会话已失效，下次登录需改密。";
    await refreshAdminUsers();
  } catch (error) { $("admin-edit-message").textContent = error.message; }
};

function enterAdminView(user) {
  adminView = user;
  resetChat();
  $("history-list").replaceChildren();
  $("admin-view-label").textContent = "正在查看 " + (user.display_name || user.username) + " 的记录（只读）";
  $("admin-view-banner").hidden = false;
  $("question-form").hidden = true;
  loadHistory().catch((error) => notice(error.message, true));
}
function exitAdminView() {
  adminView = null;
  $("admin-view-banner").hidden = true;
  $("question-form").hidden = false;
  resetChat();
  $("history-list").replaceChildren();
  loadHistory().catch((error) => notice(error.message, true));
}
$("admin-view-exit").onclick = exitAdminView;

async function controlTask(action) {
  if (!task?.task_id || changingTask || adminView) return;
  const id = task.task_id, epoch = ++viewEpoch;
  transcriptFor = null;
  changingTask = true; stopTimers(); setBusy(busy); notice("");
  try {
    const value = await api(taskBase(id) + "/" + action, {method:"POST"});
    if (epoch !== viewEpoch) return;
    task = {...task, ...value};
    if (action === "resume") startedAt = Date.now();
  } catch (error) { if (epoch === viewEpoch) notice(error.message, true); }
  finally {
    if (epoch === viewEpoch) {
      changingTask = false;
      const running = task.state !== "paused" && !TERMINAL.has(task.state);
      setBusy(running); updateProgress(task);
      if (running) startClock();
      await poll();
    }
  }
}
$("submit-button").addEventListener("click", () => {
  if ($("submit-button").dataset.mode === "running") controlTask("pause");
  if ($("submit-button").dataset.mode === "paused") controlTask("resume");
});
$("cancel-button").addEventListener("click", () => controlTask("cancel"));
$("copy-answer").addEventListener("click", () => copy(readableAnswer(), $("copy-answer")));
$("copy-source").addEventListener("click", () => copy(currentSource, $("copy-source")));

async function restore() {
  const saved = JSON.parse(sessionStorage.getItem("furnace-last-task") || "null");
  try {
    const me = await api("/auth/me");
    if (me.service_token) { showLogin(); return; }
    currentUser = me.user; csrfToken = me.csrf_token;
    enterWorkspace();
    if (currentUser.must_change_password) { openPasswordDialog(true); return; }
    await loadHistory();
    if (await openLinkedTask()) return;
    if (saved?.id && saved.uid === currentUser.id) {
      activeQuestion = saved.question; showChatQuestion(activeQuestion);
      $("retrieval-mode").value = RETRIEVAL_LABELS[saved.retrieval_mode] ? saved.retrieval_mode : "wiki";
      updateRetrievalHint();
      task = {task_id: saved.id}; startedAt = saved.startedAt || Date.now(); setBusy(true); startClock(); await poll();
    }
  } catch { /* api() 已在 401 时切回登录页 */ }
}
async function openLinkedTask() {
  const id=new URLSearchParams(location.search).get('task');
  if(!id) return false;
  const linked=await api('/analysis/tasks/'+encodeURIComponent(id));
  await selectHistory({task_id:id,question:linked.request_context?.original_question || linked.brief?.question || '',
    retrieval_mode:linked.brief?.retrieval_mode || 'wiki',created_at:linked.created_at});
  return true;
}
function updateRetrievalHint() {
  const mode = $("retrieval-mode").value;
  $("retrieval-hint").textContent = mode === "combined" ? "HWP 优先，Wiki 按需补充" : mode === "hwp" ? "通过图谱与语义检索定位论文原文" : "通过主题知识定位论文原文";
  sessionStorage.setItem("furnace-retrieval-mode", mode);
}
$("retrieval-mode").value = "combined";
$("retrieval-mode").addEventListener("change", updateRetrievalHint);
updateRetrievalHint();


function readableAnswer() {
  if(task?.presentation?.intent === "risk_analysis") return task.presentation.conclusion;
  if(!task?.result?.blocks?.length) return task?.result?.answer || "";
  const lines=[];
  for(const block of task.result.blocks) {
    const v=ResultView.describe(block,task.request_context);
    lines.push(v.title,v.scope,v.period,...v.paragraphs,...v.cards.map(c=>c.join("：")),...v.notes,"");
  }
  lines.push(...(task.result.limitations||[]),...(task.result.follow_up_questions||[]));
  return lines.filter(Boolean).join("\n");
}

function resultDetails(label, value) {
  const details=element("details","result-details");
  details.append(element("summary","",label),element("pre","",JSON.stringify(value,null,2)));
  return details;
}

function resultTable(columns, rows, summary) {
  const wrap=element("div","result-table-wrap"),table=element("table"),head=element("tr");
  if(summary) table.append(element("caption","result-table-caption",summary));
  for(const key of columns) head.append(element("th","",ResultView.label(key)));
  table.append(head);
  const appendRows=items=>{for(const row of items){const tr=element("tr");for(const key of columns)tr.append(element("td","",ResultView.cell(key,row[key])));table.append(tr);}};
  appendRows(rows);wrap.append(table);return {wrap,appendRows};
}

function renderStructuredResult() {
  const jumps = [];
  function addJump(label, table, indexes = []) {
    jumps.push({label, open: () => {
      openDrawer("result-dialog");
      if (table.wrap.parentElement.tagName === "DETAILS") table.wrap.parentElement.open = true;
      const rows = table.wrap.querySelector("table").rows;
      for (const row of table.wrap.querySelectorAll(".evidence-row-selected")) row.classList.remove("evidence-row-selected");
      for (const index of indexes) rows[index+1].classList.add("evidence-row-selected");
      const target = indexes.length ? rows[indexes[0]+1] : table.wrap;
      target.scrollIntoView({block:"nearest",inline:"nearest"});
    }});
  }
  const direct=Boolean(task.request_context?.execution_plan?.length);
  const evidencePanel=document.querySelector(".evidence-panel");
  evidencePanel.hidden=false;
  document.querySelector(".result-layout").style.gridTemplateColumns=evidencePanel.hidden ? "minmax(0, 1fr)" : "";
  if(direct) $("result-meta").textContent="历史数据与程序计算 · 任务 " + task.task_id;
  for(const block of task.result?.blocks||[]) {
    const data=block.data, v=ResultView.describe(block,task.request_context);
    const section=element("section","structured-result readable-result");
    section.append(element("h3","",v.title));
    if(data.result_ref) {
      const download=element("button","secondary","下载完整分析结果");
      download.onclick=async()=>{try { const result=await api(`${taskBase(task.task_id)}/results/${encodeURIComponent(data.result_ref)}`);const url=URL.createObjectURL(new Blob([JSON.stringify(result,null,2)],{type:"application/json"}));const a=document.createElement("a");a.href=url;a.download=data.result_ref+".json";a.click();URL.revokeObjectURL(url);} catch(e){download.textContent="下载失败："+e.message;}};
      section.append(download);
    }

    if(v.scope) section.append(element("p","result-scope",v.scope));
    if(v.period) section.append(element("p","result-period",v.period));
    if (data.kind === "risk_assessment" && task.presentation?.answer_items?.length) {
      const presentation = task.presentation;
      const sharedParagraph = presentation.numbered ? null : element("p","result-summary");
      if (sharedParagraph) section.append(sharedParagraph);
      for (const [index,item] of presentation.answer_items.entries()) {
        const paragraph = sharedParagraph || element("p","result-summary");
        paragraph.append(document.createTextNode((sharedParagraph ? "" : (index+1)+"、")+item.text));
        RiskView.appendEvidenceLinks(paragraph,item.evidence_links);
        if (!sharedParagraph) section.append(paragraph);
      }
    } else {
      for(const line of v.paragraphs) section.append(element("p","result-summary",line));
    }
    if(v.cards.length){const cards=element("div","result-metrics");for(const [label,value] of v.cards){const card=element("div","result-metric");card.append(element("span","",label),element("strong","",value));cards.append(card);}section.append(cards);}
    if(v.notes.length){const notes=element("ul","result-notes");for(const line of v.notes)notes.append(element("li","",line));section.append(notes);}
    if(v.rows.length && v.columns.length) {
      const table=resultTable(v.columns,v.rows);
      if(block.type==="data_table") {
        section.append(table.wrap);
        addJump("查看" + v.title, table);
        if(data.next_offset!==null && data.next_offset!==undefined){const button=element("button","text-button","加载下一页");let offset=data.next_offset;
          button.onclick=async()=>{button.disabled=true;try{const next=await api(`${taskBase(task.task_id)}/data?offset=${offset}`);table.appendRows(next.rows);offset=next.next_offset;button.hidden=offset===null;}catch(error){notice(error.message,true);}finally{button.disabled=false;}};section.append(button);}
      } else {
        const details=element("details","result-details");details.append(element("summary","",`查看逐小时明细（${v.rows.length}条）`),table.wrap);section.append(details);
        const metric = data.metric === "d4" ? "D4_trial" : data.metric === "sidewall" ? "gradient_c_per_m" : null;
        if (metric) {
          const valid = v.rows.map((row,index) => ({row,index})).filter(({row}) =>
            Number.isFinite(row[metric]) && (metric !== "D4_trial" || row.input_valid !== false));
          if (valid.length) {
            const sorted = [...valid].sort((a,b) => a.row[metric]-b.row[metric]);
            const anchors = [sorted[0], sorted.at(-1)];
            if (metric === "gradient_c_per_m") {
              anchors.push([...valid].sort((a,b) => String(a.row.time).localeCompare(String(b.row.time))).at(-1));
            }
            addJump("查看" + v.title + "的数值依据", table, [...new Set(anchors.map(row => row.index))].sort((a,b) => a-b));
          } else {
            addJump("查看" + v.title + "的输入状态", table);
          }
        }

      }
    }
    for(const [key,rows] of Object.entries(data.artifacts||{})) {
      if(Array.isArray(rows) && rows.length && typeof rows[0]==="object" && rows[0]!==null) {
        const names={current:"当前残厚",thickness:"残厚与热流记录",daily:"日异常分数",hourly:"小时异常分数",events:"异常事件",candidates:"候选原因"};
        const table = resultTable(Object.keys(rows[0]).slice(0,8),rows);
        const details=element("details","result-details");
        details.append(element("summary","",`查看${names[key]||key}（已返回${rows.length}条）`),table.wrap);
        section.append(details);
        if (["current","thickness","events","candidates"].includes(key)) addJump("查看" + names[key], table);

      }
    }
    section.append(resultDetails("查看原始结果与来源（JSON）",data));
    $("answer").append(section);
  }
  if(task.request_context) $("answer").append(resultDetails("查看问题解析与已确认条件",task.request_context));
  return jumps;
}

function positionClarifications() {
  const rect = $("question-form").getBoundingClientRect();
  const dialog = $("clarification-dialog");
  dialog.style.left = rect.left + "px";
  dialog.style.width = rect.width + "px";
  dialog.style.bottom = (innerHeight - rect.top + 12) + "px";
  dialog.style.maxHeight = Math.max(140, rect.top - 88) + "px";
}
function updateClarificationSubmit() {
  $("clarification-submit").disabled = ![...$("clarification-fields").querySelectorAll("input")].some(input => input.value.trim());
}
function showClarifications() {
  const container=$("clarification-fields"); container.replaceChildren();
  for(const q of task.request_context.clarifications) {
    const row=element("div","clarification-row"), label=element("label","",q.question);
    const input=element("input"); input.name=q.field; input.id="clarify-"+q.field;
    label.htmlFor=input.id; row.append(label);
    const choices=element("div","clarification-options");
    for(const [index,option] of (q.options || []).entries()) {
      const text=typeof option === "string" ? option : option.label;
      const value=typeof option === "string" ? option : option.value;
      const button=element("button","clarification-choice"); button.type="button";
      button.append(element("span","choice-number",String(index+1)),element("span","choice-label",text),element("span","choice-arrow","→"));
      button.setAttribute("aria-pressed","false");
      button.onclick=()=>{
        const submit=$("clarification-submit");
        const direct=q.field === "trial_consent" && task.request_context.clarifications.length === 1;
        if(direct && $("clarification-form").dataset.submitting) return;
        input.value=value;
        for(const sibling of choices.children){sibling.classList.remove("selected");sibling.setAttribute("aria-pressed","false");}
        button.classList.add("selected");button.setAttribute("aria-pressed","true");updateClarificationSubmit();
        if(direct) $("clarification-form").requestSubmit(submit);
      };
      choices.append(button);
    }
    row.append(choices);
    input.placeholder="或自行撰写回复";
    input.addEventListener("input",()=>{
      for(const button of choices.children){button.classList.remove("selected");button.setAttribute("aria-pressed","false");}
      updateClarificationSubmit();
    });
    row.append(input); container.append(row);
  }
  $("clarification-message").textContent="";
  updateClarificationSubmit();positionClarifications();
  if(!$("clarification-dialog").open) $("clarification-dialog").show();
}

$("clarification-form").addEventListener("submit",async(event)=>{
  event.preventDefault(); const parent=task, button=event.submitter, epoch=viewEpoch;
  const form=event.currentTarget;
  if(form.dataset.submitting) return;
  const answers=Object.fromEntries([...new FormData(event.target)].filter(([,value])=>String(value).trim()));
  if(!Object.keys(answers).length){$("clarification-message").textContent="请至少补充一项，或选择稍后补充查看已有结果。";return;}
  form.dataset.submitting="true"; button.disabled=true;
  composing = true; setBusy(true);
  try {
    const continued=await api("/analysis/tasks",{method:"POST",body:JSON.stringify({
      question:parent.request_context.original_question, retrieval_mode:parent.brief?.retrieval_mode || "wiki",
      session_id:parent.session_id,parent_task_id:parent.task_id,clarification_answers:answers})});
    if(epoch !== viewEpoch) return;
    task=continued; composing=false;
    $("clarification-dialog").close(); startedAt=Date.now();
    sessionStorage.setItem("furnace-last-task",JSON.stringify({id:task.task_id,uid:currentUser.id,question:activeQuestion,startedAt}));
    setBusy(true);startClock();await poll();
  } catch(error){if(epoch === viewEpoch) {composing=false;setBusy(false);$("clarification-message").textContent=error.message;}} finally{delete form.dataset.submitting;button.disabled=false;}
});

// Reader content is mounted in HTML so long results cannot displace the composer.

function showChatQuestion(question) {
  $("welcome").hidden = true;
  $("user-question").textContent = question;
  $("user-question").hidden = false;
  $("chat-title").textContent = question || "聊天";
  $("chat-title").title = question || "聊天";
}
let lastReader = "result-dialog";
function closeDrawers() {
  for (const id of ["source-dialog", "result-dialog"]) $(id).close();
  document.body.classList.remove("drawer-open");
  syncReader();
  sourceRequest++;
}
function openDrawer(id) {
  lastReader = id; closeResourceMenus();
  for (const other of ["source-dialog", "result-dialog"]) if(other !== id) $(other).close();
  if (!$(id).open) $(id).show();
  document.body.classList.add("drawer-open");
  syncReader();
}
for (const id of ["source-dialog", "result-dialog"]) $(id).addEventListener("close", () => {
  if (!$("source-dialog").open && !$("result-dialog").open) document.body.classList.remove("drawer-open");
  syncReader();
});
document.addEventListener("keydown", e => {if(e.key === "Escape") {closeResourceMenus(); closeDrawers(); $("clarification-dialog").close();}});
$("open-result").onclick = () => openDrawer("result-dialog");
$("resume-clarification").onclick = () => task?.retry_remote ? controlTask("resume") : showClarifications();
function clearChatLink() { if (location.search) history.replaceState(null, "", location.pathname); }
function resetChat() {
  $("retrieval-mode").value = "combined"; updateRetrievalHint();
  viewEpoch++; stopTimers(); closeDrawers(); $("clarification-dialog").close();
  composing = changingTask = false; transcriptFor = null;
  $("prior-turns").replaceChildren(); $("prior-turns").hidden = true;
  task = null; activeQuestion = ""; currentSource = ""; lastReader = "result-dialog"; setBusy(false); notice("");
  sessionStorage.removeItem("furnace-last-task");
  $("welcome").hidden = false; $("chat-title").textContent = "新聊天";
  for(const id of ["user-question","chat-response","open-result","progress","resume-clarification"]) $(id).hidden = true;
  document.querySelector(".evidence-panel").hidden = false;
  $("evidence-list").replaceChildren(element("p", "history-empty", "暂无原文证据"));
  $("evidence-count").textContent = "0";
  $("files-list").replaceChildren(element("p", "history-empty", "暂无文件"));
  closeResourceMenus();
  for(const item of $("history-list").querySelectorAll(".history-item.active")) item.classList.remove("active");
}
$("new-chat").onclick = () => {if (adminView) {exitAdminView();} clearChatLink(); resetChat(); $("question").value = ""; $("question").focus(); document.body.classList.remove("mobile-history");};
$("sidebar-close").onclick = () => {document.body.classList.add("sidebar-collapsed");syncReader();};
$("sidebar-toggle").onclick = () => {document.body.classList.remove("sidebar-collapsed");syncReader();};
async function loadHistory(append = false) {
  if (!currentUser) return;
  const credential = currentUser.id + ":" + (adminView?.id || "");
  const list = $("history-list");
  // Rebuilding the rows resets scrollTop; keep the reader where they were.
  const scroll = list.scrollTop;
  const base = adminView ? "/admin/users/" + encodeURIComponent(adminView.id) + "/sessions?offset=" : "/analysis/tasks?offset=";
  const page = await api(base + (append ? historyOffset || 0 : 0));
  if (credential !== (currentUser?.id || "") + ":" + (adminView?.id || "")) return;
  if (!append) list.replaceChildren();
  for(const item of page.items) {
    const row = element("div", "history-row");
    row.dataset.sessionId = item.session_id;
    const button = element("button", "history-item" + (task?.task_id === item.task_id ? " active" : ""));
    button.title = item.question;
    button.append(element("span", "", item.question), element("small", "", new Date(item.created_at).toLocaleDateString() + " · " + (STATE_LABELS[item.state] || "处理中")));
    button.onclick = () => {clearChatLink(); selectHistory(item);};
    row.append(button);
    if (!adminView) {
      const remove = element("button", "history-delete");
      remove.type = "button";
      remove.title = "删除该聊天记录";
      remove.setAttribute("aria-label", "删除该聊天记录");
      remove.innerHTML = '<svg><use href="#i-trash"/></svg>';
      remove.onclick = (event) => {event.stopPropagation(); askDeleteHistory(item, row);};
      row.append(remove);
    }
    list.append(row);
  }
  if (!list.children.length) list.append(element("p", "history-empty", "暂无记录"));
  list.scrollTop = scroll;
  historyOffset = page.next_offset;
  $("history-more").hidden = historyOffset === null;
}
$("history-more").onclick = async () => {$("history-more").disabled=true;try {await loadHistory(true);} catch(e){notice(e.message,true);} finally {$("history-more").disabled=false;}};
let pendingDelete = null;
function askDeleteHistory(item, row) {
  pendingDelete = {item, row};
  $("delete-question").textContent = item.question;
  $("delete-message").textContent = "";
  $("delete-confirm").disabled = false;
  $("delete-dialog").showModal();
}
$("delete-confirm").onclick = async () => {
  if (!pendingDelete) return;
  const {item, row} = pendingDelete;
  $("delete-confirm").disabled = true; $("delete-message").textContent = "";
  try {
    await api("/analysis/sessions/" + encodeURIComponent(item.session_id), {method: "DELETE"});
    $("delete-dialog").close();
    row.remove();
    if (!$("history-list").children.length) $("history-list").append(element("p", "history-empty", "暂无记录"));
    if (task?.session_id === item.session_id) {clearChatLink(); resetChat();}
    notice("已删除该聊天记录。");
    pendingDelete = null;
  } catch (error) {
    $("delete-message").textContent = error.message;
  } finally { $("delete-confirm").disabled = false; }
};
async function selectHistory(item) {
  resetChat(); activeQuestion = item.question; showChatQuestion(item.question);
  document.body.classList.remove("mobile-history");
  $("question").value = "";
  $("retrieval-mode").value = item.retrieval_mode; updateRetrievalHint();
  task = {task_id:item.task_id}; startedAt = new Date(item.created_at).getTime();
  if (!adminView) sessionStorage.setItem("furnace-last-task",JSON.stringify({id:item.task_id,uid:currentUser.id,question:item.question,retrieval_mode:item.retrieval_mode,startedAt}));
  setBusy(true); startClock(); await poll();
}

function closeResourceMenus() {
  for (const name of ["evidence", "files"]) {
    $(name + "-menu").hidden = true;
    $(name + "-toggle").setAttribute("aria-expanded", "false");
  }
}
for (const name of ["evidence", "files"]) $(name + "-toggle").onclick = () => {
  const opening = $(name + "-menu").hidden;
  closeResourceMenus();
  $(name + "-menu").hidden = !opening;
  $(name + "-toggle").setAttribute("aria-expanded", String(opening));
};
document.addEventListener("click", event => {
  if (!event.target.closest(".resource-menu, .reader-tools")) closeResourceMenus();
});
function renderFiles() {
  const list = $("files-list"); list.replaceChildren();
  if (!task?.result) {list.append(element("p", "history-empty", "暂无文件"));return;}
  const entry = (label, action) => {
    const button = element("button", "file-entry", label);
    button.onclick = action; list.append(button);
  };
  entry("结果文档", () => {openDrawer("result-dialog"); $("result-document").scrollTop = 0;});
  for (const [index, block] of (task.result.blocks || []).entries()) {
    const title = ResultView.describe(block, task.request_context).title;
    entry(title, () => {openDrawer("result-dialog"); $("answer").querySelectorAll(".structured-result")[index]?.scrollIntoView({block:"start"});});
    if (block.data?.result_ref) {
      const taskId = task.task_id, ref = block.data.result_ref;
      entry(ref + ".json", async () => {
        openDrawer("source-dialog"); const request = ++sourceRequest;
        $("source-title").textContent = ref + ".json"; $("source-meta").textContent = "";
        $("source-content").textContent = "加载中…"; $("copy-source").disabled = true;
        try {
          const result = await api(`${taskBase(taskId)}/results/${encodeURIComponent(ref)}`);
          if (request !== sourceRequest || !$("source-dialog").open) return;
          currentSource = JSON.stringify(result,null,2);
          $("source-content").replaceChildren(element("pre", "json-document", currentSource));
          $("copy-source").disabled = false;
        } catch(error) {if(request === sourceRequest) $("source-content").textContent = error.message;}
      });
    }
  }
}
let readerWidth = Number(localStorage.getItem("furnace-reader-width")) || 620;
let readerRestoreWidth = 620;
let sidebarWidth = Number(localStorage.getItem("furnace-sidebar-width")) || 272;
function syncReader() {
  const collapsed = document.body.classList.contains("sidebar-collapsed");
  const openReader = document.body.classList.contains("drawer-open");
  const sidebarMax = Math.max(220, Math.min(520, innerWidth - 420 - (openReader ? 320 : 0)));
  const actualSidebar = Math.min(Math.max(220, sidebarWidth), sidebarMax);
  document.documentElement.style.setProperty("--sidebar-width", actualSidebar + "px");
  $("sidebar-resize").hidden = collapsed;
  $("sidebar-resize").setAttribute("aria-valuenow", String(Math.round(actualSidebar)));
  $("sidebar-resize").setAttribute("aria-valuemin", "220");
  $("sidebar-resize").setAttribute("aria-valuemax", String(sidebarMax));
  const maximum = innerWidth;
  const width = Math.min(Math.max(320, readerWidth), maximum);
  const full = width >= maximum;
  document.body.classList.toggle("reader-full-width",openReader && full);
  const expand = $("source-expand");
  expand.setAttribute("aria-pressed",String(full));
  expand.title = full ? "还原明细宽度" : "全屏查看明细";
  expand.setAttribute("aria-label",expand.title);
  expand.textContent = full ? "⇤" : "⛶";
  document.documentElement.style.setProperty("--reader-width", width + "px");
  const open = document.body.classList.contains("drawer-open");
  $("reader-resize").hidden = !open;
  $("reader-resize").setAttribute("aria-valuenow", String(Math.round(width)));
  $("reader-resize").setAttribute("aria-valuemin", String(Math.min(320,maximum)));
  $("reader-resize").setAttribute("aria-valuemax", String(maximum));
  $("reader-toggle").setAttribute("aria-expanded", String(open));
  positionClarifications();
}
$("reader-toggle").onclick = () => {
  if (document.body.classList.contains("drawer-open")) closeDrawers();
  else if (task?.result || currentSource) openDrawer(lastReader);
  else $("files-toggle").click();
};
const resizeHandle = $("reader-resize");
$("source-expand").onclick = () => {
  if (readerWidth >= innerWidth) {
    readerWidth = Math.min(readerRestoreWidth, Math.round(innerWidth * .85));
  } else {
    readerRestoreWidth = readerWidth;
    readerWidth = innerWidth;
  }
  syncReader();
};
resizeHandle.addEventListener("pointerdown", event => {
  if(event.button !== 0) return;
  if(readerWidth<innerWidth) readerRestoreWidth=readerWidth;
  resizeHandle.setPointerCapture(event.pointerId);
  document.body.classList.add("resizing-reader"); event.preventDefault();
});
resizeHandle.addEventListener("pointermove", event => {
  if (!resizeHandle.hasPointerCapture(event.pointerId)) return;
  readerWidth = event.clientX <= 8 ? innerWidth : innerWidth - event.clientX;
  syncReader();
});
function finishResize() {
  document.body.classList.remove("resizing-reader");
  readerWidth = parseFloat(getComputedStyle(document.documentElement).getPropertyValue("--reader-width"));
  localStorage.setItem("furnace-reader-width", String(readerWidth));
}
resizeHandle.addEventListener("pointerup", finishResize);
resizeHandle.addEventListener("lostpointercapture", finishResize);
resizeHandle.addEventListener("keydown", event => {
  if (!["ArrowLeft", "ArrowRight"].includes(event.key)) return;
  event.preventDefault(); readerWidth += event.key === "ArrowLeft" ? 32 : -32; syncReader(); finishResize();
});
const sidebarHandle = $("sidebar-resize");
sidebarHandle.addEventListener("pointerdown", event => {
  if(event.button !== 0) return;
  sidebarHandle.setPointerCapture(event.pointerId);
  document.body.classList.add("resizing-sidebar");event.preventDefault();
});
sidebarHandle.addEventListener("pointermove", event => {
  if(!sidebarHandle.hasPointerCapture(event.pointerId)) return;
  sidebarWidth=event.clientX;syncReader();
});
function finishSidebarResize() {
  document.body.classList.remove("resizing-sidebar");
  sidebarWidth=parseFloat(getComputedStyle(document.documentElement).getPropertyValue("--sidebar-width"));
  localStorage.setItem("furnace-sidebar-width",String(sidebarWidth));
}
sidebarHandle.addEventListener("pointerup",finishSidebarResize);
sidebarHandle.addEventListener("lostpointercapture",finishSidebarResize);
sidebarHandle.addEventListener("keydown", event => {
  if(!["ArrowLeft","ArrowRight"].includes(event.key)) return;
  event.preventDefault();sidebarWidth += event.key === "ArrowRight" ? 24 : -24;syncReader();finishSidebarResize();
});
new ResizeObserver(positionClarifications).observe($("question-form"));
window.addEventListener("resize", syncReader);
syncReader(); renderFiles(); restore();
