const API = window.location.origin;

const TAB_META = {
  profile: { title: "Client profile", subtitle: "One-time setup — static client information" },
  quarterly: { title: "Quarterly balances", subtitle: "Enter current account balances — math is automatic" },
  reports: { title: "Reports", subtitle: "Generate SACS and TCC PDFs" },
};

function $(id) {
  return document.getElementById(id);
}

function showSpinner() {
  $("spinner").classList.remove("hidden");
}

function hideSpinner() {
  $("spinner").classList.add("hidden");
}

function setStatus(msg, isError = false) {
  const el = $("status");
  el.innerText = msg;
  el.className = isError ? "status error" : "status";
}

function money(n) {
  return new Intl.NumberFormat("en-US", { style: "currency", currency: "USD", maximumFractionDigits: 0 }).format(n || 0);
}

function switchTab(name) {
  document.querySelectorAll(".tab").forEach((t) => t.classList.toggle("active", t.dataset.tab === name));
  document.querySelectorAll(".tab-panel").forEach((p) => p.classList.toggle("active", p.id === `tab-${name}`));
  $("pageTitle").innerText = TAB_META[name].title;
  $("pageSubtitle").innerText = TAB_META[name].subtitle;
  if (name === "reports") updatePreview();
}

function collectPayload() {
  return {
    profile: {
      id: $("id").value.trim(),
      name: $("name").value.trim(),
      spouse_name: $("spouse_name").value.trim(),
      dob: $("dob").value,
      age: $("age").value ? Number($("age").value) : null,
      ssn_last4: $("ssn_last4").value.trim(),
      monthly_salary: Number($("monthly_salary").value) || 0,
      expense_budget: Number($("expense_budget").value) || 0,
      has_retirement: $("has_retirement").checked,
      has_non_retirement: $("has_non_retirement").checked,
      has_joint: $("has_joint").checked,
      has_trust: $("has_trust").checked,
    },
    balances: {
      spouse1_ira: Number($("spouse1_ira").value) || 0,
      spouse1_roth: Number($("spouse1_roth").value) || 0,
      spouse2_ira: Number($("spouse2_ira").value) || 0,
      spouse2_roth: Number($("spouse2_roth").value) || 0,
      brokerage: Number($("brokerage").value) || 0,
      joint_account: Number($("joint_account").value) || 0,
      trust_balance: Number($("trust_balance").value) || 0,
      home_value: Number($("home_value").value) || 0,
      mortgage: Number($("mortgage").value) || 0,
      other_liabilities: Number($("other_liabilities").value) || 0,
      other_inflow: Number($("other_inflow").value) || 0,
      other_outflow: Number($("other_outflow").value) || 0,
    },
  };
}

function fillForm(data) {
  const p = data.profile;
  const b = data.balances;

  $("id").value = p.id || "";
  $("name").value = p.name || "";
  $("spouse_name").value = p.spouse_name || "";
  $("dob").value = p.dob || "";
  $("age").value = p.age ?? "";
  $("ssn_last4").value = p.ssn_last4 || "";
  $("monthly_salary").value = p.monthly_salary || "";
  $("expense_budget").value = p.expense_budget || "";
  $("has_retirement").checked = p.has_retirement !== false;
  $("has_non_retirement").checked = p.has_non_retirement !== false;
  $("has_joint").checked = !!p.has_joint;
  $("has_trust").checked = !!p.has_trust;

  $("spouse1_ira").value = b.spouse1_ira || "";
  $("spouse1_roth").value = b.spouse1_roth || "";
  $("spouse2_ira").value = b.spouse2_ira || "";
  $("spouse2_roth").value = b.spouse2_roth || "";
  $("brokerage").value = b.brokerage || "";
  $("joint_account").value = b.joint_account || "";
  $("trust_balance").value = b.trust_balance || "";
  $("home_value").value = b.home_value || "";
  $("mortgage").value = b.mortgage || "";
  $("other_liabilities").value = b.other_liabilities || "";
  $("other_inflow").value = b.other_inflow || "";
  $("other_outflow").value = b.other_outflow || "";

  if (data.calculations) renderCalculations(data.calculations);
}

function renderCalculations(c) {
  const rows = [
    ["Inflow", c.inflow],
    ["Outflow", c.outflow],
    ["Excess → Private Reserve", c.excess, true],
    ["Spouse 1 retirement", c.spouse1_retirement],
    ["Spouse 2 retirement", c.spouse2_retirement],
    ["Retirement total", c.retirement_total],
    ["Non-retirement total", c.non_retirement_total],
    ["Trust", c.trust_total],
    ["Home value", c.home_value],
    ["Liabilities", c.liabilities_total],
    ["Net worth", c.net_worth, true],
  ];

  $("calcPreview").innerHTML = rows
    .map(([label, val, highlight]) =>
      `<div class="calc-row${highlight ? " highlight" : ""}"><span>${label}</span><strong>${money(val)}</strong></div>`
    )
    .join("");
}

function computeLocal() {
  const { profile: p, balances: b } = collectPayload();
  const inflow = p.monthly_salary + b.other_inflow;
  const outflow = p.expense_budget + b.other_outflow;
  const spouse1 = b.spouse1_ira + b.spouse1_roth;
  const spouse2 = b.spouse2_ira + b.spouse2_roth;
  const retirement = spouse1 + spouse2;
  const non_retirement = b.brokerage + b.joint_account;
  const trust = p.has_trust ? b.trust_balance : 0;
  const liabilities = b.mortgage + b.other_liabilities;
  const assets = retirement + non_retirement + trust + b.home_value;

  return {
    inflow,
    outflow,
    excess: inflow - outflow,
    spouse1_retirement: spouse1,
    spouse2_retirement: spouse2,
    retirement_total: retirement,
    non_retirement_total: non_retirement,
    trust_total: trust,
    home_value: b.home_value,
    liabilities_total: liabilities,
    net_worth: assets - liabilities,
  };
}

function updatePreview() {
  renderCalculations(computeLocal());
}

async function refreshClientList(selectId) {
  const res = await fetch(`${API}/clients`);
  const list = await res.json();
  const sel = $("clientSelect");
  sel.innerHTML = '<option value="">— New client —</option>';
  list.forEach((c) => {
    const opt = document.createElement("option");
    opt.value = c.id;
    opt.textContent = `${c.name} (${c.id})`;
    sel.appendChild(opt);
  });
  if (selectId) sel.value = selectId;
}

async function saveClient() {
  const payload = collectPayload();
  if (!payload.profile.id || !payload.profile.name) {
    setStatus("Client ID and name are required.", true);
    return;
  }

  showSpinner();
  setStatus("Saving...");

  try {
    const res = await fetch(`${API}/client`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || "Save failed");

    renderCalculations(data.calculations);
    await refreshClientList(payload.profile.id);
    setStatus("Client saved successfully.");
  } catch (err) {
    setStatus(err.message, true);
  } finally {
    hideSpinner();
  }
}

async function loadSelectedClient() {
  const id = $("clientSelect").value;
  if (!id) {
    document.querySelectorAll("input").forEach((el) => {
      if (el.type === "checkbox") el.checked = el.id.startsWith("has_ret") || el.id.startsWith("has_non");
      else el.value = "";
    });
    $("has_retirement").checked = true;
    $("has_non_retirement").checked = true;
    updatePreview();
    return;
  }

  showSpinner();
  try {
    const res = await fetch(`${API}/client/${id}`);
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || "Load failed");
    fillForm(data);
    setStatus(`Loaded ${data.profile.name}.`);
  } catch (err) {
    setStatus(err.message, true);
  } finally {
    hideSpinner();
  }
}

function showDownloadLinks(files) {
  const container = $("downloadLinks");
  container.innerHTML = "";

  const entries = files.sacs ? [
    { key: "sacs", label: "Download SACS PDF" },
    { key: "tcc", label: "Download TCC PDF" },
  ] : [{ key: "file", label: "Download PDF" }];

  entries.forEach(({ key, label }) => {
    const file = files[key] || files.file;
    if (!file) return;

    const dl = document.createElement("button");
    dl.className = "download";
    dl.textContent = label;
    dl.onclick = () => window.open(`${API}/download/${file}`, "_blank");
    container.appendChild(dl);

    const canva = document.createElement("button");
    canva.className = "canva";
    canva.textContent = label.replace("Download", "Export to Canva");
    canva.onclick = () => {
      window.open(`${API}/download/${file}`, "_blank");
      setStatus("PDF opened — upload it to Canva via Upload → PDF.");
    };
    container.appendChild(canva);
  });

  $("reportActions").classList.remove("hidden");
}

async function generateReport(type) {
  const id = $("id").value.trim();
  if (!id) {
    setStatus("Save a client first (Client ID required).", true);
    switchTab("profile");
    return;
  }

  showSpinner();
  setStatus("Generating reports...");

  try {
    await saveClientQuiet(id);
    const res = await fetch(`${API}/report/${id}/${type}`);
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || "Generation failed");

    if (data.calculations) renderCalculations(data.calculations);
    showDownloadLinks(data.files || { file: data.file });
    setStatus("Reports ready — download or export to Canva.");
  } catch (err) {
    setStatus(err.message, true);
  } finally {
    hideSpinner();
  }
}

async function saveClientQuiet(expectedId) {
  const payload = collectPayload();
  if (payload.profile.id !== expectedId) return;
  await fetch(`${API}/client`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
}

document.querySelectorAll("#tab-profile input, #tab-quarterly input").forEach((el) => {
  el.addEventListener("input", updatePreview);
});

async function initApp() {
  await refreshClientList("anderson-001");
  const sample = $("clientSelect").querySelector('option[value="anderson-001"]');
  if (sample) {
    await loadSelectedClient();
    setStatus("Sample client loaded — James & Sarah Anderson. Try the Reports tab.");
  } else {
    updatePreview();
  }
}

initApp();
