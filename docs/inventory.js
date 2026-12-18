function rankings(heading) {
  const overall = heading.id === "active-listings"
  const tables = [...document.querySelectorAll("article table")].filter(table =>
    [...table.tHead.rows[0].cells].some(cell => cell.textContent === "Score")
  )
  if (!tables.length) return

  const table = tables[0]
  const archive = document.querySelector("article #archive")
  const wrapper = node => node.closest(".md-typeset__scrollwrap") || node
  const columns = overall
    ? ["score", "vehicle", "price", "offer", "payment", "mileage", "findings", "dealer"]
    : ["make", "model", "trim", "vin", "price", "offer", "mileage", "findings", "dealer", "payment", "score"]
  const mileageIndex = columns.indexOf("mileage")
  const header = table.tHead.rows[0]
  const mileageHeader = document.createElement("th")
  mileageHeader.textContent = "Mileage"
  header.cells[mileageIndex].before(mileageHeader)
  table.dataset.rankings = ""

  const listings = []
  for (const source of tables) {
    const archived = archive && (archive.compareDocumentPosition(source) & Node.DOCUMENT_POSITION_FOLLOWING)
    for (const row of source.tBodies[0].rows) {
      const link = row.cells[mileageIndex].querySelector("a")
      const [distance, verdict] = link.textContent.split(" · ")
      const miles = row.insertCell(mileageIndex)
      miles.textContent = "—"
      if (/^[\d,]+ mi$/.test(distance)) {
        miles.textContent = distance
        link.textContent = link.textContent.slice(distance.length + 3)
      }
      link.dataset.verdict = verdict
      if (archived) {
        const badge = document.createElement("span")
        badge.className = "archive-badge"
        badge.textContent = "Archived"
        link.before(badge)
      }

      const values = Object.fromEntries(columns.map((key, i) => [key, row.cells[i].textContent.trim()]))
      const name = overall ? row.cells[1].querySelector("a").textContent : values.model
      const year = name.match(/\b\d{4}\b/)?.[0]
      const model = year ? name.split(year)[1].trim() : name
      const checks = values.score.endsWith("*") ? "pending" : "verified"
      const search = [...row.cells].map(cell => cell.innerText).join(" ") + " " + link.pathname
      for (const key of ["score", "price", "offer", "payment", "mileage"]) {
        const digits = values[key].replace(/\D/g, "")
        values[key] = digits ? Number(digits) : null
      }
      listings.push({ row, values, model, year, verdict, checks,
        status: archived ? "archived" : "active", search: search.toLowerCase() })
    }
  }

  // Keep the static Markdown tables available to readers without JavaScript.
  const empty = heading.nextElementSibling
  if (empty.textContent === "No active listings.") empty.remove()
  heading.after(wrapper(table))
  if (overall) {
    heading.firstChild.textContent = "Listings"
    for (const anchor of document.querySelectorAll('nav a[href="#active-listings"]')) {
      anchor.textContent = "Listings"
    }
  }
  if (archive) {
    const shortcut = document.createElement("a")
    shortcut.href = "?status=archived#" + heading.id
    shortcut.textContent = "View archived listings (" + listings.filter(item => item.status === "archived").length + ")"
    archive.after(shortcut)
    for (const source of tables.slice(1)) wrapper(source).remove()
  }

  const form = document.createElement("form")
  form.className = "inventory-filters"
  form.innerHTML = `
    <div class="inventory-bar">
      <label>Search listings<input name="query" type="search" placeholder="VIN, dealer, trim or keyword"></label>
      <label>Availability<select name="status">
        <option value="active">Active</option><option value="archived">Archived</option>
        <option value="both">Both</option>
      </select></label>
      <button type="reset">Reset filters</button>
    </div>
    <details>
      <summary>Filters</summary>
      <div class="inventory-fields">
        <label>Model<select name="model"><option value="">All models</option></select></label>
        <label>Verdict<select name="verdict"><option value="">All verdicts</option></select></label>
        <label>Outstanding checks<select name="checks">
          <option value="">All</option><option value="pending">Pending (*)</option>
          <option value="verified">Verified (no star)</option>
        </select></label>
        <fieldset><legend>Year</legend></fieldset>
        <label>Min asking ($)<input type="number" min="0" name="min"></label>
        <label>Max asking ($)<input type="number" min="0" name="max"></label>
        <label>Max mileage<input type="number" min="0" name="miles"></label>
        <label>Min score<input type="number" min="1" max="100" name="score"></label>
        <div class="payment-limit">
          <label>Max monthly ($)<input type="number" min="0" name="monthly"></label>
          <button type="button" value="250">$250</button>
          <button type="button" value="500">$500</button>
        </div>
      </div>
    </details>
    <output aria-live="polite"></output>`
  heading.after(form)
  const fields = form.elements
  const choices = key => [...new Set(listings.map(item => item[key]).filter(Boolean))].sort()
  for (const key of ["model", "verdict"]) {
    for (const value of choices(key)) fields[key].add(new Option(value, value))
  }
  for (const year of choices("year").reverse()) {
    const label = document.createElement("label")
    const input = document.createElement("input")
    input.type = "checkbox"
    input.name = "year"
    input.value = year
    label.append(input, " " + year)
    form.querySelector("fieldset").append(label)
  }

  const url = new URL(location.href)
  const params = url.searchParams
  const controls = form.querySelectorAll("input, select")
  for (const control of controls) {
    const name = control.name
    if (name === "year") control.checked = params.getAll(name).includes(control.value)
    else if (params.has(name)) {
      control.value = params.get(name)
      if (control.selectedIndex === -1) control.selectedIndex = 0
    }
  }
  const details = form.querySelector("details")
  details.open = [...details.querySelectorAll("input, select")].some(el => params.has(el.name))

  let sort = columns.includes(params.get("sort")) ? params.get("sort") : "score"
  let descending = params.get("dir") !== "asc"
  const headers = [...header.cells]
  headers.forEach((cell, index) => {
    const button = document.createElement("button")
    button.textContent = cell.textContent
    button.onclick = () => {
      const key = columns[index]
      descending = key === sort ? !descending : key === "score"
      sort = key
      render()
    }
    cell.replaceChildren(button)
  })

  function render() {
    const filters = new FormData(form)
    const years = filters.getAll("year")
    const applied = new Set([...filters].filter(([key, value]) =>
      value && key !== "query" && key !== "status"
    ).map(([key]) => key))
    details.querySelector("summary").textContent = applied.size ? "Filters (" + applied.size + ")" : "Filters"
    const words = fields.query.value.toLowerCase().trim().split(/\s+/)
    const matches = listings.filter(item => {
      const v = item.values
      return (fields.status.value === "both" || fields.status.value === item.status) &&
        ["model", "verdict", "checks"].every(key => !fields[key].value || fields[key].value === item[key]) &&
        (!years.length || years.includes(item.year)) &&
        words.every(word => item.search.includes(word)) &&
        (!fields.min.value || (v.price !== null && v.price >= fields.min.valueAsNumber)) &&
        (!fields.max.value || (v.price !== null && v.price <= fields.max.valueAsNumber)) &&
        (!fields.monthly.value || (v.payment !== null && v.payment <= fields.monthly.valueAsNumber)) &&
        (!fields.miles.value || (v.mileage !== null && v.mileage <= fields.miles.valueAsNumber)) &&
        (!fields.score.value || v.score >= fields.score.valueAsNumber)
    })
    matches.sort((a, b) => {
      const x = a.values[sort]
      const y = b.values[sort]
      if (x === null || y === null) return Number(x === null) - Number(y === null)
      const order = typeof x === "number" ? x - y : x.localeCompare(y, "en", { numeric: true })
      return descending ? -order : order
    })
    table.tBodies[0].replaceChildren(...matches.map(item => item.row))
    headers.forEach((cell, i) => {
      if (columns[i] === sort) cell.setAttribute("aria-sort", descending ? "descending" : "ascending")
      else cell.removeAttribute("aria-sort")
    })
    form.querySelector("output").value = matches.length
      ? matches.length + (matches.length === 1 ? " listing" : " listings")
      : fields.status.value === "active" && !listings.some(item => item.status === "active")
        ? "No active listings. Select Archived to see past vehicles."
        : "No matching listings. Try changing or resetting the filters."

    for (const control of controls) params.delete(control.name)
    for (const [key, value] of filters) {
      if (value && !(key === "status" && value === "active")) params.append(key, value)
    }
    if (sort === "score" && descending) {
      params.delete("sort")
      params.delete("dir")
    } else {
      params.set("sort", sort)
      params.set("dir", descending ? "desc" : "asc")
    }
    url.hash = location.hash
    history.replaceState(history.state, "", url)
  }

  form.oninput = render
  form.onsubmit = event => event.preventDefault()
  form.onreset = () => {
    sort = "score"
    descending = true
    setTimeout(render, 0)
  }
  for (const preset of form.querySelectorAll(".payment-limit button")) {
    preset.onclick = () => {
      fields.monthly.value = preset.value
      render()
    }
  }
  render()
}

const rankingHeading = document.querySelector("article #active-listings, article #rankings")
if (rankingHeading) rankings(rankingHeading)
