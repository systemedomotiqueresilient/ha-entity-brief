// Entity Brief : panneau latéral (administrateurs uniquement), 0.10.0.
// Générer, télécharger et copier l'inventaire, sans Samba.
// JavaScript sans dépendance ni compilation. Tout texte venant du serveur est
// inséré avec textContent, jamais en HTML.

// Doit être identique à VERSION (const.py) : un test le vérifie
const PANEL_VERSION = "0.13.0";
// Au-delà, certaines IA refusent un collage : mieux vaut joindre le fichier
const COPY_WARN_BYTES = 150 * 1024;

const TEXTS = {
  fr: {
    title: "Entity Brief",
    intro: "L'inventaire décrit la structure de votre Home Assistant (étages, pièces, appareils, entités, packages) sans aucun état. Donnez-le à votre IA pour qu'elle écrive automatisations, scripts, scènes, blueprints ou packages avec les bons noms d'entités.",
    generateTitle: "Générer",
    scopeHint: "Rien de choisi : inventaire complet. Sinon, seulement ce qui correspond (une pièce OU une autre ; une pièce ET un domaine). Sur ordinateur, Ctrl + clic (⌘ + clic sur Mac) pour en choisir plusieurs.",
    floors: "Étages",
    areas: "Pièces",
    labels: "Étiquettes",
    domains: "Domaines",
    generate: "Générer l'inventaire",
    clear: "Tout désélectionner",
    working: "Génération en cours…",
    done: "Inventaire écrit : {path} ({size}). {devices} appareils, {entities} entités.",
    broken: "Packages cassés : ils citent des entités qui n'existent plus. Signalez-le à votre IA, elle saura les corriger :",
    openPk: "Ouvrir Package Keeper",
    files: "Fichiers d'inventaire",
    noFile: "Aucun fichier pour l'instant : générez l'inventaire.",
    download: "Télécharger",
    copy: "Copier",
    copied: "Copié dans le presse-papiers ({size}). Collez-le dans la conversation avec votre IA.",
    copyBig: "Ce fichier fait {size}. Certaines IA refusent un collage aussi long : si c'est le cas, téléchargez-le plutôt et joignez-le à la conversation. Copier quand même ?",
    copyFailed: "Copie impossible dans ce navigateur. Utilisez Télécharger.",
    howTitle: "Comment s'en servir",
    how: "1. Générez l'inventaire. 2. Téléchargez-le et joignez le fichier à votre conversation avec l'IA (ou copiez-le et collez-le). 3. Demandez ce que vous voulez : automatisation, script, scène, blueprint ou package. Pour une question sur une seule pièce, un inventaire ciblé suffit et coûte moins cher à l'IA.",
    folder: "Dossier : {dir}",
    error: "Erreur : {msg}",
    intTitle: "Fichier des intégrations",
    intHint: "Une fiche par intégration installée : version, adresse de son code, actions et leurs champs, entités désactivées, réparations. Il est réécrit avec chaque inventaire complet. Donnez-le à l'IA seulement pour une question sur une intégration. Rien de choisi : toutes les intégrations.",
    integrations: "Intégrations",
    intGenerate: "Générer le fichier des intégrations",
    intDone: "Fichier des intégrations écrit : {path} ({size}), {count} intégration(s).",
    autoTitle: "Automatisations de {areas}",
    autoHint: "Pour en corriger une avec votre IA : téléchargez son YAML et joignez-le avec l'inventaire ci-dessus. Le fichier commence par des consignes pour l'IA.",
    autoHintPk: "Pour en corriger une avec votre IA : téléchargez son YAML et joignez-le avec l'inventaire ci-dessus. Le fichier commence par des consignes pour l'IA. Package Keeper peut aussi la reprendre telle quelle dans un package.",
    autoNone: "Aucune automatisation dans cette sélection.",
    unavailable: "indisponible",
    autoDownload: "Télécharger le YAML",
    autoOpenPk: "Ouvrir dans Package Keeper",
    autoFailed: "Lecture impossible dans l'éditeur : cette automatisation vient sans doute d'un package ou d'un fichier YAML.",
    noAreaTitle: "Automatisations sans pièce ({n})",
    noAreaHint: "Donnez-leur une pièce pour les retrouver avec l'inventaire de cette pièce : ouvrez-la, puis menu ⋮ → Paramètres → Pièce.",
    open: "Ouvrir",
  },
  en: {
    title: "Entity Brief",
    intro: "The inventory describes the structure of your Home Assistant (floors, areas, devices, entities, packages) without any state. Give it to your AI so it writes automations, scripts, scenes, blueprints or packages with the right entity names.",
    generateTitle: "Generate",
    scopeHint: "Nothing selected: full inventory. Otherwise, only what matches (one area OR another; an area AND a domain). On a computer, Ctrl + click (⌘ + click on a Mac) to pick several.",
    floors: "Floors",
    areas: "Areas",
    labels: "Labels",
    domains: "Domains",
    generate: "Generate the inventory",
    clear: "Clear selection",
    working: "Generating…",
    done: "Inventory written: {path} ({size}). {devices} devices, {entities} entities.",
    broken: "Broken packages: they cite entities that no longer exist. Tell your AI, it can fix them:",
    openPk: "Open Package Keeper",
    files: "Inventory files",
    noFile: "No file yet: generate the inventory.",
    download: "Download",
    copy: "Copy",
    copied: "Copied to the clipboard ({size}). Paste it into your conversation with the AI.",
    copyBig: "This file is {size}. Some AIs refuse such a long paste: if so, download it instead and attach it to the conversation. Copy anyway?",
    copyFailed: "Copy is not possible in this browser. Use Download.",
    intTitle: "Integrations file",
    intHint: "One card per installed integration: version, address of its code, actions and their fields, disabled entities, repairs. It is rewritten with every full inventory. Give it to the AI only for a question about an integration. Nothing selected: all integrations.",
    integrations: "Integrations",
    intGenerate: "Generate the integrations file",
    intDone: "Integrations file written: {path} ({size}), {count} integration(s).",
    autoTitle: "Automations in {areas}",
    autoHint: "To fix one with your AI: download its YAML and attach it with the inventory above. The file starts with instructions for the AI.",
    autoHintPk: "To fix one with your AI: download its YAML and attach it with the inventory above. The file starts with instructions for the AI. Package Keeper can also take it over as is in a package.",
    autoNone: "No automation in this selection.",
    unavailable: "unavailable",
    autoDownload: "Download the YAML",
    autoOpenPk: "Open in Package Keeper",
    autoFailed: "Cannot read it in the editor: this automation probably comes from a package or a YAML file.",
    noAreaTitle: "Automations without an area ({n})",
    noAreaHint: "Give them an area to find them with that area's inventory: open it, then ⋮ menu → Settings → Area.",
    open: "Open",
    howTitle: "How to use it",
    how: "1. Generate the inventory. 2. Download it and attach the file to your conversation with the AI (or copy and paste it). 3. Ask for what you want: automation, script, scene, blueprint or package. For a question about a single area, a targeted inventory is enough and costs the AI less.",
    folder: "Folder: {dir}",
    error: "Error: {msg}",
  },
};

const STYLE = `
  :host { display: block; height: 100%; overflow: auto; background: var(--primary-background-color); color: var(--primary-text-color); font-family: var(--paper-font-body1_-_font-family, sans-serif); }
  .top { display: flex; align-items: center; gap: 12px; height: var(--header-height, 56px); padding: 0 16px; background: var(--app-header-background-color, var(--primary-color)); color: var(--app-header-text-color, white); font-size: 20px; }
  .top .version { font-size: 14px; opacity: .7; }
  .head-embedded { padding: 12px 16px 0; font-size: 13px; color: var(--secondary-text-color); }
  .wrap { display: grid; grid-template-columns: 1fr minmax(260px, 380px); gap: 16px; padding: 16px; box-sizing: border-box; max-width: 1200px; }
  @media (max-width: 800px) { .wrap { grid-template-columns: 1fr; } }
  .card { background: var(--card-background-color); border-radius: 12px; padding: 16px; box-shadow: var(--ha-card-box-shadow, none); border: 1px solid var(--divider-color); }
  h2 { font-size: 18px; margin: 0 0 8px; font-weight: 500; }
  .muted { color: var(--secondary-text-color); font-size: 13px; }
  .grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(160px, 1fr)); gap: 12px; margin: 12px 0; }
  label { display: block; font-size: 13px; color: var(--secondary-text-color); margin-bottom: 4px; }
  select { font: inherit; width: 100%; padding: 4px; border-radius: 8px; border: 1px solid var(--divider-color); background: var(--card-background-color); color: var(--primary-text-color); }
  .bar { display: flex; flex-wrap: wrap; gap: 8px; margin: 8px 0; }
  button, a.button { font: inherit; padding: 8px 14px; border-radius: 8px; border: none; cursor: pointer; background: var(--primary-color); color: var(--text-primary-color, white); text-decoration: none; display: inline-block; }
  button.flat, a.flat { background: transparent; color: var(--primary-color); border: 1px solid var(--divider-color); }
  button:disabled { opacity: .5; cursor: default; }
  .msg { padding: 10px 12px; border-radius: 8px; margin: 8px 0; font-size: 14px; }
  .msg.ok { background: rgba(67,160,71,.12); }
  .msg.warn { background: rgba(255,152,0,.15); }
  .msg.err { background: rgba(219,68,55,.15); }
  ul { list-style: none; padding: 0; margin: 0; }
  li { padding: 8px 0; border-bottom: 1px solid var(--divider-color); }
  li .n { font-family: var(--code-font-family, monospace); font-size: 13px; word-break: break-all; }
  .bad { color: var(--error-color, #db4437); }
  summary { cursor: pointer; font-size: 15px; margin: 12px 0 4px; }
  pre { white-space: pre-wrap; font-family: var(--code-font-family, monospace); font-size: 12px; margin: 6px 0 0; }
`;

class EntityBriefPanel extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this._state = { overview: null, selection: { floors: [], areas: [], labels: [], domains: [], integrations: [] }, result: null, message: null, busy: false };
  }

  set hass(hass) {
    const first = !this._hass;
    this._hass = hass;
    if (first) this._init();
  }
  set narrow(_value) {}
  set panel(_value) {}
  // Hub SDR (0.10.1) : la coquille du hub dessine la barre de titre et le menu,
  // et gère le rechargement après une mise à jour
  set hub(value) {
    this._hub = value;
    if (this._root) this._render();
  }
  set section(_value) {}

  get _embedded() {
    return Boolean(this._hub?.embedded);
  }

  get t() {
    const lang = (this._hass?.language || "en").startsWith("fr") ? "fr" : "en";
    return TEXTS[lang];
  }

  _fmt(text, values = {}) {
    return text.replace(/\{(\w+)\}/g, (_, key) => values[key] ?? "");
  }

  _size(bytes) {
    const fr = this.t === TEXTS.fr;
    if (bytes >= 1024 * 1024) return `${(bytes / 1024 / 1024).toFixed(1)} ${fr ? "Mo" : "MB"}`;
    return `${Math.max(1, Math.round(bytes / 1024))} ${fr ? "Ko" : "KB"}`;
  }

  _el(tag, attrs = {}, ...children) {
    const el = document.createElement(tag);
    for (const [key, value] of Object.entries(attrs)) {
      if (key === "onclick") el.addEventListener("click", value);
      else if (key === "text") el.textContent = value;
      else if (value === true) el.setAttribute(key, "");
      else if (value !== false && value != null) el.setAttribute(key, value);
    }
    for (const child of children) if (child) el.append(child);
    return el;
  }

  async _ws(type, data = {}) {
    return this._hass.callWS({ type: `entity_brief/${type}`, ...data });
  }

  async _init() {
    this.shadowRoot.replaceChildren();
    this.shadowRoot.append(this._el("style", { text: STYLE }));
    this._root = this._el("div");
    this.shadowRoot.append(this._root);
    this._hass.connection?.addEventListener?.("ready", () => this._refresh());
    document.addEventListener("visibilitychange", () => {
      if (document.visibilityState === "visible" && this.isConnected) this._refresh();
    });
    await this._refresh();
  }

  async _refresh() {
    try {
      this._state.overview = await this._ws("overview");
    } catch (err) {
      this._state.message = { kind: "err", text: this._fmt(this.t.error, { msg: err.message }) };
    }
    this._render();
  }

  async _generate() {
    const s = this._state;
    s.busy = true;
    s.message = { kind: "ok", text: this.t.working };
    this._render();
    try {
      const scope = {};
      for (const [key, values] of Object.entries(s.selection)) if (key !== "integrations" && values.length) scope[key] = values;
      s.result = await this._ws("generate", scope);
      s.lastAreas = scope.areas || [];
      s.message = null;
      s.overview = await this._ws("overview");
    } catch (err) {
      s.result = null;
      s.message = { kind: "err", text: this._fmt(this.t.error, { msg: err.message }) };
    } finally {
      s.busy = false;
      this._render();
    }
  }

  // Fichier des intégrations (0.12.0) : toutes, ou seulement celles choisies
  async _generateIntegrations() {
    const s = this._state;
    s.busy = true;
    s.message = { kind: "ok", text: this.t.working };
    this._render();
    try {
      const data = s.selection.integrations.length ? { integrations: s.selection.integrations } : {};
      s.result = { ...(await this._ws("generate_integrations", data)), kind: "integrations" };
      s.message = null;
      s.overview = await this._ws("overview");
    } catch (err) {
      s.result = null;
      s.message = { kind: "err", text: this._fmt(this.t.error, { msg: err.message }) };
    } finally {
      s.busy = false;
      this._render();
    }
  }

  // Automatisation de l'éditeur (0.13.0) : configuration lue par l'API de l'éditeur de HA,
  // mise en YAML par le serveur avec les consignes pour l'IA, téléchargée par le navigateur
  async _downloadAutomation(auto) {
    const t = this.t;
    try {
      let config;
      try {
        config = await this._hass.callApi("GET", `config/automation/config/${encodeURIComponent(auto.id)}`);
      } catch (_err) {
        throw new Error(t.autoFailed);
      }
      const { text } = await this._ws("automation_yaml", { config });
      const url = URL.createObjectURL(new Blob([text], { type: "text/yaml;charset=utf-8" }));
      const link = this._el("a", { href: url, download: `${auto.entity_id.replace(/^automation\./, "automation_")}.yaml` });
      this.shadowRoot.append(link);
      link.click();
      link.remove();
      setTimeout(() => URL.revokeObjectURL(url), 1000);
    } catch (err) {
      this._state.message = { kind: "err", text: this._fmt(t.error, { msg: err.message }) };
      this._render();
    }
  }

  _autoRow(auto, { pk = false, open = false } = {}) {
    const t = this.t;
    return this._el("li", {},
      this._el("div", { text: auto.unavailable ? `${auto.name} · ${t.unavailable}` : auto.name, class: auto.unavailable ? "bad" : null }),
      this._el("div", { class: "muted n", text: auto.entity_id }),
      this._el("div", { class: "bar" },
        open ? this._el("a", { class: "button flat", href: `/config/automation/edit/${encodeURIComponent(auto.id)}`, text: t.open }) : null,
        open ? null : this._el("button", { class: "flat", text: t.autoDownload, onclick: () => this._downloadAutomation(auto) }),
        pk ? this._el("a", { class: "button flat", href: `/package-keeper?automation=${encodeURIComponent(auto.id)}`, text: t.autoOpenPk }) : null));
  }

  // Étape suivante d'un export par pièce (0.13.0)
  _renderAutomations() {
    const s = this._state;
    const o = s.overview;
    if (!s.result || s.result.kind === "integrations" || !s.lastAreas?.length || !o?.automations) return null;
    const t = this.t;
    const names = s.lastAreas.map((id) => o.choices.areas.find((a) => a.id === id)?.name || id).join(", ");
    const autos = o.automations.filter((a) => s.lastAreas.includes(a.area));
    const box = this._el("div", {}, this._el("h2", { text: this._fmt(t.autoTitle, { areas: names }) }));
    if (!autos.length) {
      box.append(this._el("p", { class: "muted", text: t.autoNone }));
      return box;
    }
    box.append(this._el("p", { class: "muted", text: o.package_keeper ? t.autoHintPk : t.autoHint }));
    const list = this._el("ul");
    for (const auto of autos) list.append(this._autoRow(auto, { pk: o.package_keeper }));
    box.append(list);
    return box;
  }

  // Les adresses signées expirent au bout de 5 minutes : on en redemande une
  async _freshUrl(name) {
    const overview = await this._ws("overview");
    this._state.overview = overview;
    return overview.files.find((f) => f.name === name);
  }

  async _download(name) {
    try {
      const file = await this._freshUrl(name);
      if (!file) return;
      const link = this._el("a", { href: file.url, download: file.name });
      this.shadowRoot.append(link);
      link.click();
      link.remove();
    } catch (err) {
      this._state.message = { kind: "err", text: this._fmt(this.t.error, { msg: err.message }) };
      this._render();
    }
  }

  async _copy(name) {
    const t = this.t;
    try {
      const file = await this._freshUrl(name);
      if (!file) return;
      if (file.size > COPY_WARN_BYTES && !confirm(this._fmt(t.copyBig, { size: this._size(file.size) }))) return;
      const response = await fetch(file.url, { credentials: "same-origin" });
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      const text = await response.text();
      if (!(await this._writeClipboard(text))) {
        this._state.message = { kind: "err", text: t.copyFailed };
      } else {
        this._state.message = { kind: "ok", text: this._fmt(t.copied, { size: this._size(file.size) }) };
      }
    } catch (err) {
      this._state.message = { kind: "err", text: this._fmt(t.error, { msg: err.message }) };
    }
    this._render();
  }

  async _writeClipboard(text) {
    try {
      if (navigator.clipboard && window.isSecureContext) {
        await navigator.clipboard.writeText(text);
        return true;
      }
    } catch (_err) {
      // repli ci-dessous (http local, navigateur ancien)
    }
    const area = this._el("textarea");
    area.value = text;
    area.style.position = "fixed";
    area.style.opacity = "0";
    this.shadowRoot.append(area);
    area.select();
    let ok = false;
    try {
      ok = document.execCommand("copy");
    } catch (_err) {
      ok = false;
    }
    area.remove();
    return ok;
  }

  _select(key, label, items) {
    const s = this._state;
    const select = this._el("select", { multiple: true, size: Math.min(6, Math.max(3, items.length)), "aria-label": label });
    for (const item of items) {
      const option = this._el("option", { value: item.id, text: item.name });
      option.selected = s.selection[key].includes(item.id);
      select.append(option);
    }
    select.addEventListener("change", () => {
      s.selection[key] = [...select.selectedOptions].map((o) => o.value);
    });
    return this._el("div", {}, this._el("label", { text: label }), select);
  }

  _renderResult() {
    const t = this.t;
    const s = this._state;
    const box = this._el("div");
    if (s.message) box.append(this._el("div", { class: `msg ${s.message.kind}`, text: s.message.text }));
    const r = s.result;
    if (!r) return box;
    box.append(this._el("div", { class: "msg ok", text: r.kind === "integrations"
      ? this._fmt(t.intDone, { path: r.path, size: this._size(r.size_bytes), count: r.integrations ?? 0 })
      : this._fmt(t.done, { path: r.path, size: this._size(r.size_bytes), devices: r.devices ?? 0, entities: r.entities ?? 0 }) }));
    const broken = Object.entries(r.broken_packages || {});
    if (broken.length) {
      const warn = this._el("div", { class: "msg warn", text: t.broken });
      warn.append(this._el("pre", { text: broken.map(([name, ids]) => `• ${name} : ${ids.join(", ")}`).join("\n") }));
      if (s.overview?.package_keeper) warn.append(this._el("a", { href: "/package-keeper", class: "button flat", text: t.openPk }));
      box.append(warn);
    }
    box.append(this._el("div", { class: "bar" },
      this._el("button", { text: t.download, onclick: () => this._download(r.name) }),
      this._el("button", { class: "flat", text: t.copy, onclick: () => this._copy(r.name) })));
    return box;
  }

  _render() {
    if (!this._root) return;
    const t = this.t;
    const s = this._state;
    const o = s.overview;
    this._root.replaceChildren();
    // Dans le Hub SDR, la barre de titre est celle du hub : on garde la version
    this._root.append(this._el("div", { class: this._embedded ? "head-embedded" : "top" },
      this._embedded ? null : this._el("span", { text: t.title }),
      this._el("span", { class: "version", text: `v${PANEL_VERSION}` })));
    const wrap = this._el("div", { class: "wrap" });
    this._root.append(wrap);

    const main = this._el("div", { class: "card" },
      this._el("h2", { text: t.generateTitle }),
      this._el("p", { class: "muted", text: t.intro }),
      this._el("p", { class: "muted", text: t.scopeHint }));
    if (o) {
      const grid = this._el("div", { class: "grid" });
      for (const key of ["floors", "areas", "labels", "domains"]) {
        if (o.choices[key]?.length) grid.append(this._select(key, t[key], o.choices[key]));
      }
      main.append(grid);
    }
    main.append(this._el("div", { class: "bar" },
      this._el("button", { text: t.generate, disabled: s.busy || !o, onclick: () => this._generate() }),
      this._el("button", { class: "flat", text: t.clear, disabled: s.busy, onclick: () => {
        s.selection = { floors: [], areas: [], labels: [], domains: [], integrations: [] };
        this._render();
      } })));
    if (o?.choices?.integrations) {
      main.append(this._el("h2", { text: t.intTitle }),
        this._el("p", { class: "muted", text: t.intHint }));
      if (o.choices.integrations.length) {
        main.append(this._el("div", { class: "grid" }, this._select("integrations", t.integrations, o.choices.integrations)));
      }
      main.append(this._el("div", { class: "bar" },
        this._el("button", { text: t.intGenerate, disabled: s.busy, onclick: () => this._generateIntegrations() })));
    }
    main.append(this._renderResult());
    const autos = this._renderAutomations();
    if (autos) main.append(autos);
    wrap.append(main);

    const side = this._el("div", { class: "card" }, this._el("h2", { text: t.files }));
    if (o) side.append(this._el("div", { class: "muted", text: this._fmt(t.folder, { dir: o.output_path.replace(/\/[^/]*$/, "") }) }));
    if (!o?.files?.length) {
      side.append(this._el("p", { class: "muted", text: t.noFile }));
    } else {
      const list = this._el("ul");
      for (const file of o.files) {
        const date = new Date(file.modified * 1000).toLocaleString(this._hass.language || undefined);
        list.append(this._el("li", {},
          this._el("div", { class: "n", text: file.name }),
          this._el("div", { class: "muted", text: `${this._size(file.size)} · ${date}` }),
          this._el("div", { class: "bar" },
            this._el("button", { class: "flat", text: t.download, onclick: () => this._download(file.name) }),
            this._el("button", { class: "flat", text: t.copy, onclick: () => this._copy(file.name) }))));
      }
      side.append(list);
    }
    side.append(this._el("h2", { text: t.howTitle }), this._el("p", { class: "muted", text: t.how }));
    // Automatisations sans pièce (0.13.0) : l'utilisateur leur en donne une lui-même
    const noArea = (o?.automations || []).filter((a) => !a.area);
    if (noArea.length) {
      const details = this._el("details", {}, this._el("summary", { text: this._fmt(t.noAreaTitle, { n: noArea.length }) }));
      const list = this._el("ul");
      for (const auto of noArea) list.append(this._autoRow(auto, { open: true }));
      details.append(this._el("p", { class: "muted", text: t.noAreaHint }), list);
      side.append(details);
    }
    wrap.append(side);
  }
}

if (!customElements.get("entity-brief-panel")) {
  customElements.define("entity-brief-panel", EntityBriefPanel);
}
