import { bullet, el, vars } from "./dom.js"

// The settings menu, drawn over whichever style is showing. What it lists and
// what a key or a tap does is decided by the core (ui/menu.py, or core/menu.js in
// the page); this draws its view, and passes on what is done to it through act.
//
// There are two layouts. "touch", the one the clock's own screen needs, fills the
// screen: the settings each with all their values to tap, and stations chosen by
// tapping a route's bullet and then a station along its line, in lists that are
// dragged to scroll, with the station open beside them (below them on an upright
// screen). "old" is the panel first made for arrow keys, as ui/qml/SettingsMenu.qml
// draws it, kept for now to compare; each has a button to change to the other, and
// the choice is kept in the browser (or given in the address, as ?menu=old).
//
// Keys go on working in both. Whichever it is, the menu closes by itself once
// nothing has been done to it for IDLE_MS, as nobody stands at a clock on a wall
// to close it. A tap on the search's line calls type(), to bring up a screen
// keyboard (see page.js).

const IDLE_MS = 60000
const LAYOUT_KEY = "subway-clock.menu-layout"
const HINT_IDLE = "Closes by itself after a minute"
const HINT_BROWSE = "Tap a line, then a station, then the directions to show"
const HINT_STATION = "Tap a station to choose the directions to show"

// The routes' colours, for the line drawn through a route's stations
const COLORS = {
    1: "#ee352e", 2: "#ee352e", 3: "#ee352e", 4: "#00933c", 5: "#00933c", 6: "#00933c", 7: "#b933ad",
    A: "#0039a6", C: "#0039a6", E: "#0039a6", B: "#ff6319", D: "#ff6319", F: "#ff6319", M: "#ff6319",
    G: "#6cbe45", J: "#996633", Z: "#996633", L: "#a7a9ac", N: "#fccc0a", Q: "#fccc0a", R: "#fccc0a",
    W: "#fccc0a", GS: "#808183", FS: "#808183", H: "#808183", SI: "#0039a6",
}
// Where one trunk line's routes end and the next's start, in the strip of bullets
const TRUNKS = new Set(["4", "7", "A", "B", "G", "J", "L", "N", "GS", "SI"])

function chosenLayout() {
    const asked = new URLSearchParams(location.search).get("menu")
    if (asked === "old" || asked === "touch")
        return asked
    try {
        return localStorage.getItem(LAYOUT_KEY) === "old" ? "old" : "touch"
    } catch {
        return "touch"
    }
}

// A tappable element. Not a <button>: a focused button would take Enter and Space
// from the keys the menu is moved with.
function tap(className, onTap, ...children) {
    const element = el("div", className, ...children)
    element.setAttribute("role", "button")
    element.addEventListener("click", function (event) {
        event.stopPropagation()
        onTap()
    })
    return element
}

export function settingsMenu(root, act, type) {
    let layout = chosenLayout()
    let drawn = ""
    let last = null  // the last [menu, width, height] drawn, to draw again on changing layout
    let shown = ""  // the page shown, to slide the next one in when it changes
    let idle = null
    const scrolled = new Map()  // where each list of stations was scrolled to, by what it lists

    // Closing by itself: every touch, click, wheel or key while it is open starts the wait again.
    function wake() {
        clearTimeout(idle)
        idle = last && last[0].open ? setTimeout(() => act({ close: true }), IDLE_MS) : null
    }
    for (const kind of ["pointerdown", "wheel"])
        root.addEventListener(kind, wake, { passive: true })
    root.addEventListener("scroll", wake, { capture: true, passive: true })
    document.addEventListener("keydown", () => {
        root.classList.add("keyed")
        wake()
    }, { capture: true })
    root.addEventListener("pointerdown", () => root.classList.remove("keyed"))

    function switchLayout() {
        layout = layout === "old" ? "touch" : "old"
        try {
            localStorage.setItem(LAYOUT_KEY, layout)
        } catch (error) {
            console.warn("Can't keep the menu's layout in the browser:", error)
        }
        drawn = ""
        if (last)
            draw(...last)
    }

    function draw(menu, width, height) {
        const opening = menu.open && !(last && last[0].open)
        last = [menu, width, height]
        if (opening || !menu.open)
            wake()
        root.hidden = !menu.open
        const key = JSON.stringify([layout, menu, width, height])
        if (!menu.open) {
            shown = ""
            return
        }
        if (key === drawn)
            return
        drawn = key
        root.classList.toggle("old", layout === "old")
        root.classList.toggle("touch", layout === "touch")
        if (layout === "old")
            drawOld(menu, width, height)
        else
            drawTouch(menu, width, height)
    }

    // The touch layout.

    function drawTouch(menu, width, height) {
        // An upright screen stacks what a wide one puts side by side. --u is a pixel at 1920x480 (or 720x1280).
        const tall = width < height * 1.2
        const unit = tall ? Math.min(Math.max(width / 720, 0.75), height / 1280) : Math.min(width / 1600, height / 480)
        root.classList.toggle("tall", tall)
        vars(root, { u: unit })
        saveScroll()
        const page = menu.page === "main" ? mainPage(menu) : stopsPage(menu, tall, unit, width)
        // A new page slides in; the same one is drawn again in place.
        const group = menu.page === "main" ? "main" : "stops"
        if (shown && shown !== group)
            page.classList.add(group === "main" ? "from-left" : "from-right")
        else if (!shown)
            page.classList.add("opening")
        shown = group
        root.replaceChildren(page)
        restoreScroll()
    }

    function bar(title, ...middle) {
        return el("div", "bar", ...title, ...middle, el("span", "spacer"),
                  tap("switch", switchLayout, "Old menu"), el("span", "hint", HINT_IDLE),
                  tap("done", () => act({ close: true }), "Done"))
    }

    function mainPage(menu) {
        const [where, ...settings] = menu.rows
        // "14 St-Union Sq, Downtown & Brooklyn": the station, then the direction
        const [station, ...direction] = where.value.split(", ")
        const card = tap("card" + (menu.index === 0 ? " selected" : ""), () => act({ click: 0 }),
                         el("div", "label", where.label), el("div", "name", station),
                         el("div", "bullets", ...where.bullets.map(asset => bullet(asset))),
                         el("div", "toward", direction.join(", ")), el("div", "change", "Change ›"))
        const grid = el("div", "grid", ...settings.map(function (row, i) {
            const index = i + 1
            const values = row.choices.map((name, value) =>
                tap("value" + (value === row.choice ? " on" : ""), () => act({ choose: [index, value] }), name))
            return el("div", "setting" + (menu.index === index ? " selected" : ""),
                      el("div", "label", row.label), el("div", "values", ...values))
        }))
        return el("div", "page main", bar([el("div", "title", menu.title)]), el("div", "body", card, grid))
    }

    function stopsPage(menu, tall, unit, width) {
        const back = tap("back", function () {
            // From a station, back to the list, then the main page: one tap does both.
            if (menu.page === "station")
                act({ back: true })
            act({ back: true })
        }, "Settings")
        const title = []
        if (menu.query !== "") {
            const query = tap("query", type, el("span", "typed", menu.query), el("i", "caret"))
            title.push(query)
        } else {
            title.push(el("div", "title", tall ? "Stations" : "Choose stations"),
                       el("span", "hint browse", HINT_BROWSE))
        }

        // The routes, each a bullet to tap; "Yours" lists the stations with stops ticked.
        const browsing = menu.query === "" ? menu.route : null
        const strip = el("div", "routes")
        strip.append(tap("yours" + (browsing === "" ? " on" : ""), () => act({ browse: "" }),
                         "✓ Yours", el("span", "count", String(menu.ticked))))
        // On a wide screen, the bullets shrink to fit one row; an upright one has rows to spare. Beside
        // them are the margins, "Yours", and the gaps between them and between trunk lines.
        const gaps = menu.routes.filter(({ route }) => TRUNKS.has(route)).length
        const room = (width - unit * (48 + 190 + gaps * 8)) / menu.routes.length - unit * 2
        vars(strip, { bullet: tall ? unit * 66 : Math.min(unit * 64, room) })
        for (const { route, bullet: asset } of menu.routes) {
            if (TRUNKS.has(route))
                strip.append(el("span", "gap"))
            strip.append(tap("route" + (browsing === route ? " on" : ""), () => act({ browse: route }), bullet(asset)))
        }

        const onStation = menu.page === "station"
        const rows = onStation ? menu.stations : menu.rows
        const open = onStation ? menu.found : -1
        const list = el("div", "list" + (browsing ? " line" : ""))
        list.dataset.key = JSON.stringify([menu.route, menu.query])
        if (browsing)
            list.style.setProperty("--line", COLORS[browsing] || "#808183")
        if (menu.empty !== "")
            list.append(el("div", "empty", menu.empty))
        list.append(...rows.map((row, index) => stationCell(row, index, open, !onStation && index === menu.index,
                                                            Boolean(browsing))))
        dragToScroll(list, tall)

        const pane = onStation ? stationPane(menu, rows[open]) : el("div", "pane", el("div", "hint", HINT_STATION))
        return el("div", "page stops", bar([back, ...title]), strip, el("div", "panes", list, pane))
    }

    // A station in a list: its name, and the directions ticked there, or where it is and its routes.
    function stationCell(row, index, open, selected, inLine) {
        const about = row.detail !== "" ? el("span", "ticked", row.detail)
            : inLine ? "" : el("span", "where", row.value, ...row.bullets.map(asset => bullet(asset)))
        const cell = tap("station" + (index === open ? " open" : "") + (row.detail !== "" ? " has" : "")
                         + (selected ? " selected" : ""), () => act({ open: index }),
                         el("span", "name", row.label), about)
        return cell
    }

    // The station open: each of its stops' bullets, with a box to tick for each direction.
    function stationPane(menu, row) {
        const head = el("div", "head", el("div", "name", menu.title), el("div", "where", row ? row.value : ""))
        const groups = []
        menu.rows.forEach(function (direction, index) {
            const key = direction.bullets.join(" ") + "|" + direction.detail
            if (!groups.length || groups[groups.length - 1].key !== key)
                groups.push({ key, bullets: direction.bullets, detail: direction.detail, boxes: [] })
            groups[groups.length - 1].boxes.push(tap(
                "direction" + (direction.checked ? " on" : "") + (index === menu.index ? " selected" : ""),
                () => act({ tick: index }), el("span", "box"), el("span", "label", direction.label)))
        })
        const stops = groups.map(group => el("div", "stop",
            el("div", "bullets", ...group.bullets.map(asset => bullet(asset)),
               group.detail ? el("span", "detail", group.detail) : ""),
            el("div", "boxes", ...group.boxes)))
        return el("div", "pane open", head, el("div", "stops", ...stops))
    }

    // A list scrolls by touch as any page does. A mouse drags it too, and its wheel turns
    // a wide screen's list sideways.
    function dragToScroll(list, tall) {
        let from = null, moved = false
        list.addEventListener("pointerdown", function (event) {
            if (event.pointerType !== "mouse" || event.button !== 0)
                return
            from = { x: event.clientX, y: event.clientY, left: list.scrollLeft, top: list.scrollTop }
            moved = false
        })
        list.addEventListener("pointermove", function (event) {
            if (!from)
                return
            const dx = event.clientX - from.x, dy = event.clientY - from.y
            if (Math.abs(dx) + Math.abs(dy) > 6)
                moved = true
            if (moved) {
                list.scrollLeft = from.left - dx
                list.scrollTop = from.top - dy
            }
        })
        const stop = () => { from = null }
        list.addEventListener("pointerup", stop)
        list.addEventListener("pointerleave", stop)
        // A drag isn't a tap on the station it ended on.
        list.addEventListener("click", function (event) {
            if (moved) {
                event.stopPropagation()
                moved = false
            }
        }, { capture: true })
        if (!tall) {
            list.addEventListener("wheel", function (event) {
                if (Math.abs(event.deltaY) > Math.abs(event.deltaX)) {
                    event.preventDefault()
                    list.scrollLeft += event.deltaY
                }
            }, { passive: false })
        }
    }

    // Redrawing makes a new list; it goes back to where the old one was scrolled to.
    function saveScroll() {
        const list = root.querySelector(".list")
        if (list)
            scrolled.set(list.dataset.key, [list.scrollLeft, list.scrollTop])
    }

    function restoreScroll() {
        const list = root.querySelector(".list")
        if (!list)
            return
        const place = scrolled.get(list.dataset.key)
        if (place) {
            [list.scrollLeft, list.scrollTop] = place
        } else {
            // A list not seen before starts with the station open, or the first with a stop ticked, in the middle.
            const first = list.querySelector(".open, .has")
            if (first) {
                list.scrollLeft = first.offsetLeft - (list.clientWidth - first.offsetWidth) / 2
                list.scrollTop = first.offsetTop - (list.clientHeight - first.offsetHeight) / 2
            }
        }
        // Moving with the keys keeps the selected one in view.
        const selected = list.querySelector(".selected")
        if (selected && root.classList.contains("keyed")) {
            list.scrollLeft = Math.min(Math.max(list.scrollLeft, selected.offsetLeft + selected.offsetWidth
                                                - list.clientWidth), selected.offsetLeft)
            list.scrollTop = Math.min(Math.max(list.scrollTop, selected.offsetTop + selected.offsetHeight
                                               - list.clientHeight), selected.offsetTop)
        }
    }

    // The old layout: a panel over the clock. Its sizes are those of ui/qml/SettingsMenu.qml.

    function drawOld(menu, width, height) {
        shown = ""
        // A row's height. The panel is a title, the rows and the keys, and fits six rows on the
        // widest bar; a taller screen gets more rows, not bigger ones, for the pages that are lists.
        const unit = Math.min(width * 0.96 / 9, height * 0.94 / 8.6, 72)
        const most = Math.max(6, Math.min(12, Math.floor(height * 0.94 / unit - 2.6)))
        const lines = menu.page === "main" ? Math.max(6, Math.min(most, menu.rows.length)) : most
        const searching = menu.page === "search"
        // The rows that fit, keeping the selected one in view
        const shownRows = lines - (searching ? 1 : 0)
        const first = Math.max(0, Math.min(menu.index - Math.floor(shownRows / 2), menu.rows.length - shownRows))
        vars(root, { m: unit, edge: Math.max(1, Math.round(unit * 0.03)) })

        const list = el("div", "list")
        list.style.height = unit * shownRows + "px"
        if (menu.empty !== "")
            list.append(el("div", "empty", menu.empty))
        list.append(...menu.rows.slice(first, first + shownRows).map((row, i) => item(row, first + i, menu.index)))
        // Where the rows shown are among all of them, when they don't all fit
        if (menu.rows.length > shownRows) {
            const place = el("div", "place")
            place.style.top = first / menu.rows.length * 100 + "%"
            place.style.height = shownRows / menu.rows.length * 100 + "%"
            list.append(place)
        }

        const back = el("button", "back", menu.back)
        back.addEventListener("click", () => act({ back: true }))
        const other = el("button", "back", "Touch menu")
        other.addEventListener("click", switchLayout)
        const panel = el("div", "panel " + menu.page, el("div", "top", el("div", "title", menu.title), other, back))
        panel.style.height = unit * (lines + 2.6) + "px"
        // Clicks on the panel that hit nothing are not clicks beside it. The wheel moves a row a notch.
        panel.addEventListener("click", event => event.stopPropagation())
        panel.addEventListener("wheel", event => act({ scroll: event.deltaY < 0 ? -1 : 1 }), { passive: true })
        if (searching) {
            // What has been typed, or until something is, what to type
            const query = el("div", "query" + (menu.query === "" ? " prompt" : ""),
                             el("span", "typed", menu.query === "" ? menu.prompt : menu.query), el("i", "caret"))
            query.addEventListener("click", type)
            panel.append(query)
        }
        panel.append(list, el("div", "keys", el("span", "", menu.keys)))
        // A click beside the panel does what Esc does.
        const shade = el("div", "shade")
        shade.addEventListener("click", () => act({ back: true }))
        root.replaceChildren(shade, panel)
    }

    // A row: a box to tick, the label, its bullets, a lesser detail, and the value at the right.
    function item(row, index, selected) {
        const bullets = el("span", "bullets", ...row.bullets.map(asset => bullet(asset)))
        const left = el("div", "left")
        if (row.box)
            left.append(el("span", "box" + (row.checked ? " checked" : "")))
        // A direction's bullets say which platform it is, so they come first; a station's follow its name.
        if (row.box && row.bullets.length)
            left.append(bullets)
        left.append(el("span", "label", row.label))
        if (!row.box && row.bullets.length)
            left.append(bullets)
        if (row.detail !== "")
            left.append(el("span", "detail", row.detail))
        const element = el("div", "item" + (index === selected ? " selected" : ""), left, el("span", "value", row.value))
        element.addEventListener("click", () => act({ click: index }))
        return element
    }

    return { draw }
}

// The name the menu knows a key by: its own for the ones that move about, or the character typed.
export function keyName(event) {
    const names = { ArrowUp: "up", ArrowDown: "down", ArrowLeft: "left", ArrowRight: "right", Enter: "enter",
                    Escape: "escape", Backspace: "backspace" }
    if (event.ctrlKey || event.altKey || event.metaKey)
        return ""
    return names[event.key] || (event.key.length === 1 ? event.key : "")
}
