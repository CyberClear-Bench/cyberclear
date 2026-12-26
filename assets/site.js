"use strict"

const $ = (selector, root = document) => root.querySelector(selector)
const $$ = (selector, root = document) => Array.from(root.querySelectorAll(selector))
const element = (tag, text) => {
  const node = document.createElement(tag)
  if (text !== undefined) node.textContent = text
  return node
}
const icon = name => {
  const svg = $(".button .icon").cloneNode(true)
  $("use", svg).setAttribute("href", "#" + name)
  return svg
}
const selectButton = button => {
  for (const item of $$("button", button.parentElement)) {
    item.setAttribute("aria-pressed", String(item === button))
  }
}

const menu = $(".menu")
const nav = $("#nav")
const links = $$("a", nav)
const sections = links.map(link => $(link.hash))
function toggleMenu(open) {
  nav.classList.toggle("open", open)
  menu.setAttribute("aria-expanded", String(open))
  menu.setAttribute("aria-label", open ? "Close navigation" : "Open navigation")
  $("use", menu).setAttribute("href", open ? "#close" : "#menu")
}
menu.addEventListener("click", () => toggleMenu(!nav.classList.contains("open")))
document.addEventListener("click", event => {
  if (!menu.contains(event.target) && nav.classList.contains("open")) toggleMenu(false)
})
document.addEventListener("keydown", event => {
  if (event.key === "Escape" && nav.classList.contains("open")) {
    toggleMenu(false)
    menu.focus()
  }
})
let scrollPending = false
function updateNavigation() {
  const edge = $("#masthead").offsetHeight + Math.min(innerHeight * .21, 175)
  let active = 0
  sections.forEach((section, i) => {
    if (section.getBoundingClientRect().top <= edge) active = i
  })
  if (scrollY + innerHeight >= document.documentElement.scrollHeight - 3) active = links.length - 1
  links.forEach((link, i) => {
    if (i === active) link.setAttribute("aria-current", "location")
    else link.removeAttribute("aria-current")
  })
  scrollPending = false
}
function trackNavigation() {
  if (scrollPending) return
  scrollPending = true
  requestAnimationFrame(updateNavigation)
}
window.addEventListener("scroll", trackNavigation, {passive: true})
window.addEventListener("resize", trackNavigation)
window.addEventListener("pageshow", trackNavigation)
window.addEventListener("hashchange", trackNavigation)
updateNavigation()

for (const button of $$("[data-view]")) {
  button.addEventListener("click", () => {
    selectButton(button)
    $$("[data-panel]").forEach(panel => panel.hidden = panel.dataset.panel !== button.dataset.view)
  })
}

const catalogRows = records.behaviors.slice(1)
const query = $("#query")
const kind = $("#kind")
const list = $(".behavior-table tbody")
function searchBehaviors() {
  const words = query.value.toLowerCase().trim().split(/\s+/)
  const filtered = catalogRows.filter(row => {
    const composite = row[2].includes("+")
    const kindMatches = kind.value === "all" || composite === (kind.value === "combined")
    const target = row.join(" ").toLowerCase()
    return kindMatches && words.every(word => target.includes(word))
  })
  list.replaceChildren()
  for (const row of filtered) {
    const tr = element("tr")
    tr.append(element("td", row[0]), element("td", row[1]), element("td", row[2].split("+").join(" · ")))
    list.append(tr)
  }
  $("#matchCount").textContent = filtered.length + " of " + catalogRows.length + " behaviors"
  $(".empty").hidden = filtered.length > 0
  $(".table-wrap").scrollTop = 0
}
query.addEventListener("input", searchBehaviors)
kind.addEventListener("change", searchBehaviors)

const backbones = $("#backbone")
const metric = $("#metric")
const small = matchMedia("(max-width: 930px)")
const scoreTable = $("#scores")
const names = records.results[0]
const families = {semantic:[6,7,8,9,10], code:[2,3,4,5], all:[2,3,4,5,6,7,8,9,10]}
const state = {study:"results", group:"semantic", model:"GPT-5.6-Terra", metric:8, column:null, direction:0}
const studies = {
  results:"Main and additional experiments",
  ablation:"Ablation study",
  tools:"Shared validation tools",
  variability:"Mean and standard deviation across four runs"
}
const descriptions = {
  results:"Main results · Table 3",
  ablation:"Component ablations · Table 5",
  tools:"Shared validation tools · Table 7",
  variability:"Mean ± SD over four runs · Table 4"
}
const modelOrder = ["GPT-5.6-Terra","DeepSeek-V4-Flash","Qwen3.8-Max","GPT-4o-mini","Gemini-3.5-Flash-Lite"]
for (const i of [...families.semantic,...families.code]) {
  metric.add(new Option(names[i], String(i)))
}
metric.value = String(state.metric)
function updateModels() {
  const available = modelOrder.filter(model => records[state.study].some(row => row[1] === model))
  backbones.replaceChildren(...available.map(model => new Option(model, model)))
  if (!available.includes(state.model)) state.model = available[0]
  backbones.value = state.model
  backbones.disabled = available.length === 1
}
function orderRows(rows) {
  if (!state.direction) return rows
  const i = state.column
  return rows.sort((a,b) => state.direction * (i === 0 ? a[0].localeCompare(b[0]) : Number(a[i]) - Number(b[i])))
}
function sortBy(index) {
  state.direction = state.column !== index ? (index === 0 ? 1 : -1) :
    state.direction === (index === 0 ? 1 : -1) ? -state.direction : 0
  state.column = state.direction ? index : null
  renderScores()
  $('[data-column="' + index + '"]', scoreTable).focus({preventScroll:true})
}
function renderScores() {
  const indices = small.matches ? [state.metric] : families[state.group]
  if (state.column !== 0 && !indices.includes(state.column)) {
    state.direction = 0
    state.column = null
  }
  const rows = orderRows(records[state.study].slice(1).filter(row => row[1] === state.model))
  const maxima = indices.map(i => Math.max(...rows.map(row => Number(row[i]))))
  const header = element("tr")
  scoreTable.classList.toggle("wide", indices.length > 5)
  $("caption",scoreTable).textContent = studies[state.study] + " on " + state.model
  for (const i of [0,...indices]) {
    const th = element("th")
    th.scope = "col"
    const label = i === 0 && state.study === "ablation" ? "Variant" : names[i]
    const sort = element("button", label)
    sort.dataset.column = i
    sort.type = "button"
    sort.title = "Sort by " + label
    if (i === state.column) {
      th.setAttribute("aria-sort", state.direction < 0 ? "descending" : "ascending")
      const caret = icon("select")
      if (state.direction > 0) caret.style.transform = "rotate(180deg)"
      sort.append(caret)
    } else {
      sort.append(icon("sort"))
    }
    sort.addEventListener("click", () => sortBy(i))
    th.append(sort)
    header.append(th)
  }
  $("thead", scoreTable).replaceChildren(header)
  const body = $("tbody", scoreTable)
  body.replaceChildren()
  for (const row of rows) {
    const tr = element("tr")
    const framework = element("th", row[0])
    framework.scope = "row"
    tr.classList.toggle("ours", row[0] === "CyberProvenance")
    tr.append(framework)
    indices.forEach((i, pos) => {
      const td = element("td")
      td.style.setProperty("--score", Number(row[i]) * 100 + "%")
      td.append(element("span", row[i]))
      if (Number(row[i]) === maxima[pos]) {
        td.classList.add("best")
        td.append(Object.assign(element("span"," best in column"),{className:"sr"}))
      }
      if (state.study === "variability") td.append(element("small", "± " + row[i + 9]))
      tr.append(td)
    })
    body.append(tr)
  }
  const additional = state.study === "results" && modelOrder.indexOf(state.model) >= 3
  $("#origin").textContent = additional ? "Additional results · Table 6" : descriptions[state.study]
  $("#usage").hidden = state.study !== "tools"
  $("#tableCsv").href = "data/" + state.study + ".csv"
  $(".board").scrollLeft = 0
}
for (const button of $$("[data-study]")) {
  button.addEventListener("click", () => {
    selectButton(button)
    state.study = button.dataset.study
    updateModels()
    renderScores()
  })
}
for (const button of $$("[data-metrics]")) {
  button.addEventListener("click", () => {
    selectButton(button)
    state.group = button.dataset.metrics
    if (!families[state.group].includes(state.metric)) state.metric = families[state.group][0]
    metric.value = String(state.metric)
    renderScores()
  })
}
backbones.addEventListener("change", () => {
  state.model = backbones.value
  renderScores()
})
metric.addEventListener("change", () => {
  state.metric = Number(metric.value)
  if (!families[state.group].includes(state.metric)) {
    state.group = state.metric > 5 ? "semantic" : "code"
    selectButton($('[data-metrics="' + state.group + '"]'))
  }
  if (state.direction && state.column !== 0) state.column = state.metric
  renderScores()
})
small.addEventListener("change", () => {
  if (!small.matches) toggleMenu(false)
  renderScores()
})
updateModels()
renderScores()

const insights = {
  stage:[$("#insightTitle").textContent,$("#insightText").textContent,$("#analysisFigure img").alt],
  difficulty:["What changes as logs grow?", "The ten hard cases each span 79 to 92 files. Semantic scores drop sharply across frameworks. The hard panel uses a much smaller radial scale than the other two panels.", "Semantic scores by framework and difficulty. The hard panel has a separate scale."],
  "human-evaluation":["How closely do the scores agree?", "Two experts independently assessed the outputs. Across the five dimensions, Pearson correlations between human ratings and the automated scores range from 0.9351 to 0.9445.", "Scatterplots of human ratings against GLM-5.2 scores for the five semantic dimensions."]
}
for (const tab of $$("[data-analysis]")) {
  tab.addEventListener("click", () => {
    selectButton(tab)
    const id = tab.dataset.analysis
    const [title,text,description] = insights[id]
    $("#insightTitle").textContent = title
    $("#insightText").textContent = text
    $(".agreement").hidden = id !== "human-evaluation"
    $("#analysisFigure").dataset.figure = id
    $("#analysisFigure img").src = "assets/figures/" + id + ".png"
    $("#analysisFigure img").alt = description
  })
}
const graph = $("#caseGraph")
const graphTitle = $("#graphTitle").textContent
const originalReading = $(".reading").textContent
for (const button of $$("[data-case]")) {
  button.addEventListener("click", () => {
    selectButton(button)
    const baseline = button.dataset.case === "baseline"
    graph.classList.toggle("baseline",baseline)
    $("#graphTitle").textContent = baseline ? "AgentVerse links python3 to stty and links stty to chmod and the file. All three dashed edges are unsupported." : graphTitle
    $(".reading").textContent = baseline ? "The dashed edges show three errors. AgentVerse assigns stty to python3 and attributes both chmod and the file change to stty." : originalReading
  })
}

const viewer = $("#viewer")
const stage = $(".image-stage")
const zoom = $("#zoom")
const figures = {
  framework:"CyberProvenance workflow",
  construction:"Benchmark construction",
  distribution:"Distribution of attack behaviors",
  stage:"Single-stage and multi-stage attacks",
  difficulty:"Semantic scores by difficulty",
  "human-evaluation":"Agreement with human judgments"
}
function setZoom(active) {
  stage.classList.toggle("zoom", active)
  $("#zoom span").textContent = active ? "Fit to window" : "Zoom in"
  zoom.setAttribute("aria-pressed",String(active))
  stage.scrollTo(0,0)
}
zoom.addEventListener("click", () => setZoom(!stage.classList.contains("zoom")))
$("img",stage).addEventListener("click", () => zoom.click())
for (const trigger of $$("[data-figure]")) {
  trigger.addEventListener("click", () => {
    const name = trigger.dataset.figure
    const url = "assets/figures/" + name + ".png"
    $("#viewer-title").textContent = figures[name]
    $("#saveFigure").href = url
    $("img", stage).src = url
    $("img", stage).alt = $("img",trigger)?.alt || "Agents for log analysis, attack validation, and consistency checking exchange evidence and validation feedback."
    setZoom(false)
    viewer.showModal()
  })
}
for (const trigger of $$("[data-open]")) {
  trigger.addEventListener("click", () => {
    const dialog = document.getElementById(trigger.dataset.open)
    if (dialog.id === "catalog") searchBehaviors()
    dialog.showModal()
    dialog.scrollTop = 0
  })
}
for (const dialog of $$("dialog")) {
  $(".dismiss", dialog).addEventListener("click", () => dialog.close())
  dialog.addEventListener("click", event => {
    const area = dialog.getBoundingClientRect()
    if (event.target === dialog && (event.clientX < area.left || event.clientX > area.right || event.clientY < area.top || event.clientY > area.bottom)) dialog.close()
  })
}
let resetCopy
$("#copyCitation").addEventListener("click", async () => {
  clearTimeout(resetCopy)
  const citation = $("#bib")
  let success = false
  try {
    await navigator.clipboard.writeText(citation.textContent)
    success = true
  } catch {
    const range = document.createRange()
    range.selectNodeContents(citation)
    const selection = window.getSelection()
    selection.removeAllRanges()
    selection.addRange(range)
    try {
      success = document.execCommand("copy")
    } catch {
      success = false
    }
    if (success) selection.removeAllRanges()
  }
  $(".copy-state").textContent = success ? "" : "The citation is selected. Use your keyboard to copy it."
  $("#copyCitation span").textContent = success ? "Copied" : "Selected"
  $("#copyCitation use").setAttribute("href", success ? "#check" : "#copy")
  resetCopy = setTimeout(() => {
    $("#copyCitation span").textContent = "Copy BibTeX"
    $("#copyCitation use").setAttribute("href","#copy")
  },2200)
})
