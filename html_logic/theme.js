// ── theme.js ── drop in html_logic/ and load with <script src="/static/theme.js">
// Persists theme choice in localStorage, applies it on every page load,
// and runs matrix rain when the hacker theme is active.

const THEMES = [
    { id: "default", label: "Midnight Blue", color: "#2a6496" },
    { id: "retro",   label: "Retro Arcade",  color: "#ff6bcb" },
    { id: "hacker",  label: "Hacker",        color: "#00ff41" },
    { id: "ocean",   label: "Deep Ocean",    color: "#00b4d8" },
    { id: "volcano", label: "Volcano",       color: "#ff4500" },
    { id: "aurora",  label: "Aurora",        color: "#00ffaa" },
]

// ── matrix rain ───────────────────────────────────────────
let matrixCanvas = null
let matrixCtx    = null
let matrixRAF    = null
let matrixCols   = []
let matrixFrame  = 0
const MATRIX_SPEED = 4  // draw every N frames — raise to slow down, lower to speed up

function initMatrix() {
    if (!matrixCanvas) {
        matrixCanvas = document.createElement("canvas")
        matrixCanvas.id = "matrixRain"
        document.body.insertBefore(matrixCanvas, document.body.firstChild)
        matrixCtx = matrixCanvas.getContext("2d")
    }
    resizeMatrix()
    window.addEventListener("resize", resizeMatrix)
}

function resizeMatrix() {
    if (!matrixCanvas) return
    matrixCanvas.width  = window.innerWidth
    matrixCanvas.height = window.innerHeight
    const cols = Math.floor(matrixCanvas.width / 16)
    matrixCols = Array(cols).fill(1)
}

function drawMatrix() {
    matrixRAF = requestAnimationFrame(drawMatrix)
    matrixFrame++
    if (matrixFrame % MATRIX_SPEED !== 0) return  // skip frames to slow it down

    const ctx = matrixCtx
    const w   = matrixCanvas.width
    const h   = matrixCanvas.height

    ctx.fillStyle = "rgba(0, 0, 0, 0.05)"
    ctx.fillRect(0, 0, w, h)

    ctx.fillStyle = "#00ff41"
    ctx.font = "15px 'JetBrains Mono', monospace"

    matrixCols.forEach((y, i) => {
        // random katakana / latin mix
        const char = Math.random() > 0.5
            ? String.fromCharCode(0x30A0 + Math.floor(Math.random() * 96))
            : String.fromCharCode(33 + Math.floor(Math.random() * 93))

        ctx.fillText(char, i * 16, y * 16)

        if (y * 16 > h && Math.random() > 0.975) {
            matrixCols[i] = 0
        }
        matrixCols[i]++
    })
}

function startMatrix() {
    initMatrix()
    if (!matrixRAF) drawMatrix()
}

function stopMatrix() {
    if (matrixRAF) { cancelAnimationFrame(matrixRAF); matrixRAF = null }
    // canvas stays in DOM but CSS hides it when theme != hacker
}

// ── theme apply ───────────────────────────────────────────
function applyTheme(id) {
    if (id === "default") {
        document.documentElement.removeAttribute("data-theme")
    } else {
        document.documentElement.setAttribute("data-theme", id)
    }
    localStorage.setItem("wordle-theme", id)

    // start/stop matrix rain
    if (id === "hacker") {
        startMatrix()
    } else {
        stopMatrix()
    }

    // update active swatch
    document.querySelectorAll(".theme-swatch").forEach(s => {
        s.classList.toggle("active", s.dataset.theme === id)
    })
}

// ── build picker ──────────────────────────────────────────
function buildThemePicker() {
    const container = document.getElementById("theme-picker")
    if (!container) return

    THEMES.forEach(t => {
        const swatch = document.createElement("div")
        swatch.className = "theme-swatch"
        swatch.dataset.theme = t.id
        swatch.title = t.label
        swatch.style.background = t.color
        swatch.addEventListener("click", () => applyTheme(t.id))
        container.appendChild(swatch)
    })

    const saved = localStorage.getItem("wordle-theme") || "default"
    document.querySelectorAll(".theme-swatch").forEach(s => {
        s.classList.toggle("active", s.dataset.theme === saved)
    })
}

// ── init: apply saved theme immediately to avoid flash ────
;(function() {
    const saved = localStorage.getItem("wordle-theme") || "default"
    applyTheme(saved)
})()

document.addEventListener("DOMContentLoaded", buildThemePicker)