// ChatGPT wrote the browser code for tracking, collection quantities, filters, notes and backups.
const get = id => document.getElementById(id)
const all = selector => Array.from(document.querySelectorAll(selector))
const items = JSON.parse(get("catalog").textContent)
const categories = JSON.parse(get("collection-types").textContent)
const weaponClasses = Array.from(get("item-class").options, option => option.value)
const maxQuantity = 999999
const people = all("[data-person]")
const areas = all("[data-area]").map(button => button.dataset.area)
const kinds = Array.from(get("item-type").options, option => option.value)
const storageKey = "before-you-proceed.limgrave.v1"
let state = {version: 1, done: [], notes: {}, custom: [], quantities: {}}
let area = "All areas"
let filter = "All"
let editing = null
let canSave = true
// Reveals are temporary. Only checked pickups open again on a fresh visit.
const hintChoices = new Map()

// Only accept this app's backup format. Never render player text as HTML.
function checkedBackup(text) {
  const data = JSON.parse(text)
  const short = (value, limit) => typeof value === "string" && value.length <= limit
  if (data.version !== 1 || !Array.isArray(data.custom) || !Array.isArray(data.done) ||
      !data.notes || typeof data.notes !== "object" || Array.isArray(data.notes)) {
    throw Error("Unknown format")
  }
  const ids = new Set(items.map(item => item.id))
  for (const item of data.custom) {
    if (!short(item.id, 60) || !/^mine-[0-9]+$/.test(item.id) || ids.has(item.id) ||
        !short(item.name, 80) || !item.name.trim() || !short(item.place, 80) || !item.place.trim() ||
        !short(item.hint, 500) || !areas.slice(1).includes(item.area) || !kinds.includes(item.kind)) {
      throw Error("Bad entry")
    }
    if (item.weapon_class !== undefined &&
        (item.kind !== "Weapon" || !weaponClasses.includes(item.weapon_class))) {
      throw Error("Unknown weapon class")
    }
    ids.add(item.id)
  }
  all("[data-action]").forEach(input => ids.add(input.dataset.action))
  if (data.done.some(id => !ids.has(id))) throw Error("Unknown step")
  for (const [id, note] of Object.entries(data.notes)) {
    if (!people.some(button => button.dataset.person === id) || !short(note, 1500)) throw Error("Bad note")
  }
  // Ignore extra fields, including any links supplied in a file.
  const custom = data.custom.map(({id, name, area, place, kind, hint, weapon_class}) =>
    ({id, name, area, place, kind, hint, weapon_class}))

  // Older saves have no quantities. Each checked location starts at one.
  const quantities = data.quantities === undefined ? {} : data.quantities
  if (!quantities || typeof quantities !== "object" || Array.isArray(quantities)) {
    throw Error("Invalid quantities")
  }
  const checked = items.concat(custom).filter(item => data.done.includes(item.id))
  const keys = new Set(checked.map(findKey))
  for (const [key, amount] of Object.entries(quantities)) {
    if (!keys.has(key) || !Number.isInteger(amount) || amount < 0 || amount > maxQuantity) {
      throw Error("Invalid quantity")
    }
  }
  return {version: 1, custom, done: [...new Set(data.done)], notes: data.notes, quantities}
}

function storageWarning() {
  canSave = false
  get("status").textContent = "Session only"
  get("notice").hidden = false
  get("notice").textContent = "Couldn’t save to this browser. Use Backup before closing this page."
}

function save() {
  if (!canSave) return
  try {
    localStorage.setItem(storageKey, JSON.stringify(state))
    get("status").textContent = "Saved on this device"
  } catch {
    storageWarning()
  }
}

function found(id) {
  return state.done.includes(id)
}

// A pickup and its matching quest step both read the same ID.
function mark(id, value) {
  const item = items.concat(state.custom).find(entry => entry.id === id)
  if (item && value !== found(id)) {
    const key = findKey(item)
    // Only manually changed totals need adjusting for another pickup.
    if (key in state.quantities) {
      const another = finds().some(entry => entry.id !== id && findKey(entry) === key)
      if (!value && !another) delete state.quantities[key]
      else if (value) state.quantities[key] = Math.min(maxQuantity, state.quantities[key] + 1)
      else state.quantities[key] = Math.max(0, state.quantities[key] - 1)
    }
  }
  hintChoices.delete(id)
  state.done = state.done.filter(key => key !== id)
  if (value) state.done.push(id)
  save()
}

function fraction(list) {
  return list.filter(item => found(item.id)).length + " / " + list.length
}

function updateProgress() {
  const loot = items.concat(state.custom)
  get("loot-count").textContent = fraction(loot)
  get("progress").max = loot.length
  get("progress").value = loot.filter(item => found(item.id)).length
  for (const button of all("[data-area]")) {
    const name = button.dataset.area
    const local = loot.filter(item => name === "All areas" || item.area === name)
    button.querySelector("small").textContent = fraction(local)
    get("area-choice").options[areas.indexOf(name)].textContent = name + " · " + fraction(local)
  }
  let complete = 0
  for (const button of people) {
    const card = get("q-" + button.dataset.person)
    const steps = Array.from(card.querySelectorAll(".step"))
    const count = steps.filter(step => found(step.dataset.action)).length
    const option = get("person-choice").options[people.indexOf(button)]
    option.textContent = card.querySelector("h2").textContent + " · " + count + " / " + steps.length
    button.querySelector("small").textContent = count + " / " + steps.length
    card.querySelector(".quest-count").textContent = count + " of " + steps.length + " done"
    setCurrentStep(card, steps)
    if (count === steps.length) complete++
  }
  get("quest-count").textContent = complete + " / " + people.length
}

// Pick the earliest unfinished step, even if a later reward was already found.
function setCurrentStep(card, steps) {
  const current = steps.find(step => !found(step.dataset.action))
  const bars = card.querySelectorAll(".segments span")
  steps.forEach((step, index) => {
    step.hidden = step !== current
    step.querySelector(".directions").hidden = true
    bars[index].classList.toggle("filled", found(step.dataset.action))
    bars[index].classList.toggle("current", step === current)
  })
  card.querySelector(".ending").hidden = Boolean(current)
  const later = card.querySelector(".later")
  if (later && current) later.open = false
  card.querySelector(".step-actions").hidden = !current
  const reveal = card.querySelector(".reveal")
  const complete = card.querySelector(".complete")
  const undo = card.querySelector(".undo")

  // The last check may be a reward claimed in the loot tab, out of order.
  const lastId = state.done.filter(id => steps.some(step => step.dataset.action === id)).pop()
  const lastIndex = steps.findIndex(step => step.dataset.action === lastId)
  undo.hidden = lastIndex < 0
  if (!undo.hidden) {
    const linked = steps[lastIndex].querySelector("[data-jump]")
    undo.textContent = "Undo step " + (lastIndex + 1) + (linked ? " and uncheck pickup" : "")
    undo.onclick = () => {
      mark(lastId, false)
      updateProgress()
      showItems()
      reveal.focus({preventScroll: true})
    }
  }
  if (!current) return

  const hint = current.querySelector(".directions")
  function showHint(open) {
    hint.hidden = !open
    reveal.setAttribute("aria-expanded", open)
    reveal.querySelector("span").textContent = open ? "Hide hint" : "Reveal hint"
  }
  reveal.setAttribute("aria-controls", hint.id)
  showHint(false)
  reveal.onclick = () => showHint(hint.hidden)
  complete.onclick = () => {
    mark(current.dataset.action, true)
    updateProgress()
    showItems()
    const target = reveal.parentElement.hidden ? undo : reveal
    target.focus({preventScroll: true})
  }
}

function showQuest(person) {
  get("person-choice").value = person
  for (const button of people) {
    const selected = button.dataset.person === person
    button.setAttribute("aria-pressed", selected)
    get("q-" + button.dataset.person).hidden = !selected
  }
}

function switchTab(view) {
  get("loot").hidden = view !== "loot"
  get("quests").hidden = view !== "quests"
  get("collection").hidden = view !== "collection"
  get("loot-button").setAttribute("aria-pressed", view === "loot")
  get("quest-button").setAttribute("aria-pressed", view === "quests")
  get("collection-button").setAttribute("aria-pressed", view === "collection")
  get("add").hidden = view !== "loot"
  if (view === "collection") showCollection()
}

function goToNav() {
  document.querySelector("nav").scrollIntoView({block: "start"})
}

function makeRow(item) {
  const row = get("row").content.firstElementChild.cloneNode(true)
  const box = row.querySelector("input")
  box.id = "item-" + item.id
  box.checked = found(item.id)
  row.classList.toggle("done", box.checked)
  box.onchange = () => {
    mark(item.id, box.checked)
    updateProgress()
    showItems()
    const replacement = get(box.id)
    if (replacement) replacement.focus({preventScroll: true})
  }
  const label = row.querySelector("label")
  label.htmlFor = box.id
  label.textContent = item.name
  row.querySelector("small").textContent = item.kind
  const details = row.querySelector(".item-hint")
  details.id = "details-" + item.id
  details.querySelector("strong").textContent = item.place
  details.querySelector("p").textContent = item.hint
  details.querySelector("p").hidden = !item.hint
  const peek = row.querySelector(".peek")
  peek.setAttribute("aria-controls", details.id)
  function displayHint(open) {
    details.hidden = !open
    peek.setAttribute("aria-expanded", open)
    const title = open ? "Hide hint" : "Show hint"
    peek.querySelector("span").textContent = title
    peek.setAttribute("aria-label", title + " for " + item.name)
  }
  displayHint(hintChoices.has(item.id) ? hintChoices.get(item.id) : box.checked)
  peek.onclick = () => {
    hintChoices.set(item.id, details.hidden)
    displayHint(details.hidden)
  }
  if (item.lore_url) {
    const story = row.querySelector(".story")
    story.hidden = false
    story.href = item.lore_url
    story.querySelector("span").textContent = "Lore · " + item.story
    story.title = "May include spoilers beyond Limgrave"
  }
  const guide = row.querySelector(".guide")
  if (item.url) {
    guide.href = item.url
    guide.title = "Open " + new URL(item.url).hostname
    guide.setAttribute("aria-label", item.name + " guide, opens in a new tab")
  } else {
    row.classList.add('personal')
    guide.hidden = true
    const edit = row.querySelector(".edit")
    edit.hidden = false
    edit.onclick = () => editItem(item)
  }
  if (item.quest || item.related) {
    const link = row.querySelector(".link")
    link.hidden = false
    link.querySelector("span").textContent = item.quest || "Related · " + item.related
    link.onclick = () => {
      switchTab("quests")
      showQuest(item.quest_id || item.related_id)
      get("people").querySelector('[aria-pressed="true"]').scrollIntoView({block: "nearest", inline: "nearest"})
      goToNav()
    }
  }
  return row
}

// Match both apostrophe styles so "bloodhound's" works on any keyboard.
function normalize(text) {
  return text.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/['’]/g, "").trim()
}

// Collection uses the same checked IDs as loot and quests. Copies of an
// item share a quantity, but each location still has its own checkmark.
function findKey(item) {
  return item.kind + "|" + normalize(item.name)
}

function finds() {
  return items.concat(state.custom).filter(item => found(item.id))
}

function collectionRows() {
  const rows = new Map()
  for (const item of finds()) {
    const key = findKey(item)
    if (!rows.has(key)) {
      rows.set(key, {key, name: item.name, type: categories[item.kind], pickups: []})
    }
    const row = rows.get(key)
    row.pickups.push(item)
    if (item.weapon_class && !row.weapon) row.weapon = item.weapon_class
  }
  return Array.from(rows.values()).sort((a, b) => a.name.localeCompare(b.name))
}

function quantityControls(element, row) {
  const field = element.querySelector("input")
  const minus = element.querySelector(".minus")
  const plus = element.querySelector(".plus")
  field.setAttribute("aria-label", "Quantity of " + row.name)
  minus.setAttribute("aria-label", "Decrease " + row.name)
  plus.setAttribute("aria-label", "Increase " + row.name)

  function display() {
    const amount = row.key in state.quantities ? state.quantities[row.key] : row.pickups.length
    field.value = amount
    minus.disabled = amount === 0
    plus.disabled = amount === maxQuantity
  }
  function change(amount) {
    if (Number.isInteger(amount) && amount >= 0 && amount <= maxQuantity) {
      state.quantities[row.key] = amount
      save()
    }
    display()
  }
  field.max = maxQuantity
  field.onchange = () => change(field.valueAsNumber)
  field.onkeydown = event => {
    if (event.key === "Enter") field.blur()
  }
  minus.onclick = () => change(field.valueAsNumber - 1)
  plus.onclick = () => change(field.valueAsNumber + 1)
  display()
}

function makeFind(row) {
  const entry = get("find-entry").content.firstElementChild.cloneNode(true)
  entry.querySelector("strong").textContent = row.name
  const places = entry.querySelector(".find-places")
  const button = places.querySelector("button")
  button.remove()
  for (const item of row.pickups) {
    const link = button.cloneNode(true)
    link.querySelector("span").textContent = item.area + " · " + item.place
    link.title = "Show this pickup in the loot tracker"
    link.onclick = () => {
      clearFilters()
      area = item.area
      get("search").value = item.name
      showItems()
      switchTab("loot")
      const box = get("item-" + item.id)
      box.scrollIntoView({block: "center"})
      box.focus({preventScroll: true})
    }
    places.append(link)
  }
  quantityControls(entry, row)
  return entry
}

function selectFindType(type) {
  get("find-type").value = type
  get("find-class").value = ""
  for (const button of all("[data-find-type]")) {
    button.setAttribute("aria-pressed", button.dataset.findType === type)
  }
  renderFinds()
}

// Only offer types and classes the player has discovered.
function showCollection() {
  const rows = collectionRows()
  const type = get("find-type")
  const weapon = get("find-class")
  const previousType = type.value
  const previousClass = weapon.value
  get("find-types").textContent = ""
  type.textContent = ""
  for (const name of new Set(["All finds", "Weapons", ...Object.values(categories)])) {
    const count = rows.filter(row => name === "All finds" || row.type === name).length
    if (!count && name !== "All finds") continue
    type.append(new Option(name + " · " + count, name))
    const button = document.createElement("button")
    button.dataset.findType = name
    button.textContent = name
    const number = document.createElement("small")
    number.textContent = count
    button.append(number)
    button.onclick = () => selectFindType(name)
    get("find-types").append(button)
  }
  weapon.textContent = ""
  weapon.append(new Option("All weapon classes", ""))
  const classes = rows.filter(row => row.type === "Weapons").map(weaponGroup)
  for (const name of Array.from(new Set(classes)).sort()) weapon.append(new Option(name, name))
  type.value = previousType
  if (!type.value) type.value = "All finds"
  selectFindType(type.value)
  if (type.value === "Weapons" && classes.includes(previousClass)) {
    weapon.value = previousClass
    renderFinds()
  }
}

function weaponGroup(row) {
  return row.weapon || "Other weapons"
}

function renderFinds() {
  const rows = collectionRows()
  const query = normalize(get("find-search").value)
  const type = get("find-type").value
  const weapon = get("find-class")
  weapon.hidden = type !== "Weapons" || weapon.options.length < 3
  const groups = new Map()
  let count = 0
  for (const row of rows) {
    if (type !== "All finds" && type !== row.type) continue
    const isWeapon = row.type === "Weapons"
    const group = isWeapon ? weaponGroup(row) : row.type
    if (!weapon.hidden && weapon.value && group !== weapon.value) continue
    const matches = row.pickups.some(item =>
      normalize([row.name, group, row.type, item.kind, item.area, item.place].join(" ")).includes(query))
    if (!matches) continue
    if (!groups.has(group)) groups.set(group, [])
    groups.get(group).push(row)
    count++
  }
  const list = get("find-list")
  list.textContent = ""
  // Keep the weapon classes together at the top.
  const weapons = []
  const others = []
  for (const name of Array.from(groups.keys()).sort()) {
    if (groups.get(name)[0].type === "Weapons") weapons.push(name)
    else others.push(name)
  }
  for (const name of weapons.concat(others)) {
    const section = get("find-group").content.firstElementChild.cloneNode(true)
    const entries = groups.get(name)
    const symbol = weapons.includes(name) ? "sword-icon" : name === "Shields" ? "shield-icon" : "bag"
    section.querySelector("use").setAttribute("href", "#" + symbol)
    section.querySelector("h2").textContent = name
    section.querySelector("small").textContent = entries.length === 1 ? "1 item" : entries.length + " items"
    for (const row of entries) section.append(makeFind(row))
    list.append(section)
  }
  get("find-count").textContent = count + (count === 1 ? " entry" : " entries")
  get("find-reset").hidden = !query && type === "All finds"
  get("quantity-help").hidden = !count
  const empty = get("find-empty")
  empty.hidden = count > 0
  empty.querySelector("h2").textContent = rows.length ? "No matching finds" : "Your first find goes here"
  empty.querySelector("p").textContent = rows.length
    ? "Try a different name or clear the filters."
    : "Check off loot, collect a quest reward or log an unlisted item as found."
  get("browse-loot").hidden = rows.length > 0
}

get("find-type").onchange = () => selectFindType(get("find-type").value)
get("find-class").onchange = renderFinds
get("find-search").oninput = renderFinds
get("find-reset").onclick = () => {
  get("find-search").value = ""
  selectFindType("All finds")
}
get("browse-loot").onclick = () => {
  clearFilters()
  showItems()
  switchTab("loot")
  goToNav()
}

function showItems() {
  get("area-choice").value = area
  const query = normalize(get("search").value)
  const kind = get("type").value
  const loot = items.concat(state.custom)
  const groups = new Map()
  let count = 0
  for (const item of loot) {
    if (area !== "All areas" && area !== item.area) continue
    if (kind && kind !== item.kind) continue
    if (filter === "Missing" && found(item.id)) continue
    if (filter === "Found" && !found(item.id)) continue
    if (filter === "My entries" && item.url) continue
    // Keep known place searches useful without matching words from hidden clues.
    const text = [item.name, item.area, item.kind, item.weapon_class].join(" ")
    const knownPlace = query.length >= 3 && normalize(item.place).includes(query)
    if (!normalize(text).includes(query) && !knownPlace) continue
    const key = item.area
    if (!groups.has(key)) groups.set(key, [])
    groups.get(key).push(item)
    count++
  }
  for (const button of all("[data-area]")) button.setAttribute("aria-pressed", area === button.dataset.area)
  for (const button of all(".filters button")) button.setAttribute("aria-pressed", filter === button.textContent)
  get("list").textContent = ""
  for (const group of groups.values()) {
    const section = get("location").content.firstElementChild.cloneNode(true)
    const first = group[0]
    section.querySelector("h2").textContent = first.area
    const local = loot.filter(item => item.area === first.area)
    section.querySelector("small").textContent = fraction(local) + " found"
    for (const item of group) section.append(makeRow(item))
    get("list").append(section)
  }
  get("count").textContent = count + (count === 1 ? " item" : " items")
  get("empty").hidden = count > 0
  get("empty-text").textContent = filter === "My entries" && !state.custom.length
    ? "Choose Log unlisted item to add a pickup that isn’t listed."
    : "Try another search or clear the filters."
}

function clearFilters() {
  area = "All areas"
  filter = "All"
  get("type").value = ""
  get("search").value = ""
}

function suggestPlaces() {
  const locations = get("locations")
  locations.textContent = ""
  const known = items.filter(item => found(item.id) || hintChoices.get(item.id))
  const local = known.concat(state.custom).filter(item => item.area === get("item-area").value)
  for (const name of new Set(local.map(item => item.place))) locations.append(new Option(name, name))
}

function editItem(item) {
  editing = item
  get("editor-title").textContent = item ? "Edit item" : "Log unlisted item"
  get("log-help").hidden = Boolean(item)
  get("duplicate").hidden = true
  get("item-name").value = item ? item.name : ""
  get("item-area").value = item ? item.area : (area === "All areas" ? areas[1] : area)
  get("item-place").value = item ? item.place : ""
  get("item-type").value = item ? item.kind : get("type").value || "Other"
  get("class-label").hidden = get("item-type").value !== "Weapon"
  get("item-class").value = item && item.weapon_class || ""
  get("item-note").value = item ? item.hint : ""
  get("found").checked = item ? found(item.id) : true
  get("remove").hidden = !item
  suggestPlaces()
  get("editor").showModal()
  get("item-name").focus()
}

get("entry").onsubmit = event => {
  event.preventDefault()
  const item = {
    id: editing ? editing.id : "mine-" + Date.now(),
    name: get("item-name").value.trim(),
    area: get("item-area").value,
    place: get("item-place").value.trim(),
    kind: get("item-type").value,
    hint: get("item-note").value.trim()
  }
  if (item.kind === "Weapon" && get("item-class").value) {
    item.weapon_class = get("item-class").value
  }
  if (!item.name || !item.place) return
  const listed = items.concat(state.custom).some(entry =>
    entry.id !== item.id && entry.area === item.area &&
    normalize(entry.name) === normalize(item.name) && normalize(entry.place) === normalize(item.place))
  if (listed) {
    get("duplicate").hidden = false
    return
  }
  // Carry the total over when renaming a single personal entry.
  let carry
  if (editing && found(item.id) && findKey(editing) !== findKey(item)) {
    const previous = finds().filter(entry => findKey(entry) === findKey(editing))
    if (previous.length === 1) carry = state.quantities[findKey(editing)]
    mark(item.id, false)
  }
  if (editing) state.custom[state.custom.indexOf(editing)] = item
  else state.custom.push(item)
  mark(item.id, get("found").checked)
  if (carry !== undefined && found(item.id)) {
    const key = findKey(item)
    const copies = finds().filter(entry => findKey(entry) === key).length
    const total = (key in state.quantities ? state.quantities[key] : copies) - 1 + carry
    state.quantities[key] = Math.max(0, Math.min(maxQuantity, total))
    save()
  }
  get("editor").close()
  clearFilters()
  filter = "My entries"
  updateProgress()
  showItems()
  get("item-" + item.id).scrollIntoView({block: "center"})
}

get("remove").onclick = () => {
  if (!editing || !confirm("Delete this personal entry?")) return
  mark(editing.id, false)
  state.custom = state.custom.filter(item => item.id !== editing.id)
  save()
  get("editor").close()
  updateProgress()
  showItems()
}

get("entry").oninput = () => { get("duplicate").hidden = true }
get("item-area").onchange = suggestPlaces
get("item-type").onchange = () => {
  get("class-label").hidden = get("item-type").value !== "Weapon"
}
get("add").onclick = () => editItem(null)
get("search").oninput = showItems
get("type").onchange = showItems
get("clear").onclick = () => {
  clearFilters()
  showItems()
}
get("loot-button").onclick = () => switchTab("loot")
get("quest-button").onclick = () => switchTab("quests")
get("collection-button").onclick = () => switchTab("collection")
for (const button of all(".close")) button.onclick = () => button.closest("dialog").close()
for (const button of all(".filters button")) {
  button.onclick = () => {
    filter = button.textContent
    showItems()
  }
}
for (const button of all("[data-area]")) {
  button.onclick = () => {
    area = button.dataset.area
    showItems()
    goToNav()
  }
}
get("area-choice").onchange = () => {
  area = get("area-choice").value
  showItems()
}
get("person-choice").onchange = () => showQuest(get("person-choice").value)
for (const button of people) button.onclick = () => showQuest(button.dataset.person)
for (const link of all("[data-jump]")) {
  link.onclick = () => {
    const item = items.find(entry => entry.id === link.dataset.jump)
    clearFilters()
    get("search").value = item.name
    showItems()
    switchTab("loot")
    goToNav()
  }
}
for (const field of all("[data-notes]")) {
  field.oninput = () => {
    state.notes[field.dataset.notes] = field.value
    save()
  }
}

function refresh() {
  for (const field of all("[data-notes]")) field.value = state.notes[field.dataset.notes] || ""
  updateProgress()
  showItems()
}

get("backups").onclick = () => {
  get("message").textContent = ""
  get("backup").showModal()
}
get("download").onclick = () => {
  const json = JSON.stringify(state, null, 2)
  const link = document.createElement("a")
  link.href = URL.createObjectURL(new Blob([json], {type: "application/json"}))
  link.download = "limgrave-progress.json"
  link.click()
  setTimeout(() => URL.revokeObjectURL(link.href), 5000)
}
get("restore").onclick = () => get("file").click()
get("file").onchange = async () => {
  const file = get("file").files[0]
  if (!file) return
  get("file").value = ""
  try {
    const imported = checkedBackup(await file.text())
    if (!confirm("Replace your current progress and notes with this backup?")) return
    hintChoices.clear()
    state = imported
    save()
    clearFilters()
    refresh()
    if (!get("collection").hidden) {
      get("find-search").value = ""
      get("find-type").value = "All finds"
      showCollection()
    }
    get("backup").close()
  } catch {
    get("message").textContent = "That file isn’t a valid Limgrave backup. Choose a JSON file downloaded here."
  }
}

try {
  const saved = localStorage.getItem(storageKey)
  if (saved) state = checkedBackup(saved)
  save()
} catch {
  storageWarning()
}
refresh()
