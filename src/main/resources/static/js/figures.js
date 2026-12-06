// Figures for non-verbal questions (SSB OIR, scripts/gen_oir.py). A figure is the text "fig:<rows>x<cols>:<cells>",
// one character per cell, row by row:  . empty  # filled square  o circle  x cross  ^ > v < triangle  / \ diagonal
// ? unknown part. An option is a whole figure string; a question's own figures sit in its text as [[fig:...]], and
// [[?]] is the figure to find. Everything is drawn from that validated grammar, never from raw markup, and anything
// that doesn't match is shown as escaped text.

const FIG = /^fig:([1-8])x([1-8]):([.#ox^>v<\/\\?]+)$/;
const TOKEN = /\[\[(fig:[1-8]x[1-8]:[.#ox^>v<\/\\?]+|\?)\]\]/g;
const CELL = 20; // px per grid cell

const NAMES = {
  "#": "filled square", o: "circle", x: "cross", "^": "triangle pointing up", ">": "triangle pointing right",
  v: "triangle pointing down", "<": "triangle pointing left", "/": "line rising to the right",
  "\\": "line falling to the right", "?": "missing part",
};

/** Escapes text for HTML element content and attribute values (& < > " '). */
function escapeText(text) {
  return String(text ?? "").replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;").replace(/'/g, "&#39;");
}

/** { rows, cols, cells } for a figure string, or null. */
export function parseFigure(text) {
  const m = FIG.exec(String(text));
  if (!m) return null;
  const rows = Number(m[1]);
  const cols = Number(m[2]);
  return m[3].length === rows * cols ? { rows, cols, cells: m[3] } : null;
}

export const isFigure = (text) => parseFigure(text) !== null;

/** What a screen reader says: the grid size and each marked cell. */
function describe(f) {
  const parts = [];
  [...f.cells].forEach((ch, i) => {
    if (ch !== ".") parts.push(`${NAMES[ch]} at row ${Math.floor(i / f.cols) + 1}, column ${(i % f.cols) + 1}`);
  });
  return `${f.rows} by ${f.cols} grid${parts.length ? `: ${parts.join("; ")}` : ", empty"}`;
}

function shape(ch, x, y) {
  const p = CELL * 0.2;
  const [l, t, r, b] = [x + p, y + p, x + CELL - p, y + CELL - p];
  const [cx, cy] = [x + CELL / 2, y + CELL / 2];
  switch (ch) {
    case "#": return `<rect class="fig-fill" x="${x + 2}" y="${y + 2}" width="${CELL - 4}" height="${CELL - 4}"/>`;
    case "o": return `<circle class="fig-line" cx="${cx}" cy="${cy}" r="${CELL * 0.3}"/>`;
    case "x": return `<path class="fig-line" d="M${l} ${t}L${r} ${b}M${r} ${t}L${l} ${b}"/>`;
    case "^": return `<polygon class="fig-fill" points="${cx},${t} ${r},${b} ${l},${b}"/>`;
    case ">": return `<polygon class="fig-fill" points="${r},${cy} ${l},${b} ${l},${t}"/>`;
    case "v": return `<polygon class="fig-fill" points="${cx},${b} ${l},${t} ${r},${t}"/>`;
    case "<": return `<polygon class="fig-fill" points="${l},${cy} ${r},${t} ${r},${b}"/>`;
    case "/": return `<path class="fig-line" d="M${x + 2} ${y + CELL - 2}L${x + CELL - 2} ${y + 2}"/>`;
    case "\\": return `<path class="fig-line" d="M${x + 2} ${y + 2}L${x + CELL - 2} ${y + CELL - 2}"/>`;
    case "?": return `<rect class="fig-unknown" x="${x}" y="${y}" width="${CELL}" height="${CELL}"/>`;
    default: return "";
  }
}

/** An inline SVG of a parsed figure. */
export function figureSvg(f) {
  const w = f.cols * CELL;
  const h = f.rows * CELL;
  let grid = "";
  for (let c = 1; c < f.cols; c++) grid += `M${c * CELL} 0V${h}`;
  for (let r = 1; r < f.rows; r++) grid += `M0 ${r * CELL}H${w}`;
  const cells = [...f.cells].map((ch, i) => shape(ch, (i % f.cols) * CELL, Math.floor(i / f.cols) * CELL)).join("");
  return `<svg class="fig" viewBox="-1 -1 ${w + 2} ${h + 2}" width="${w + 2}" height="${h + 2}" role="img"
    aria-label="${escapeText(describe(f))}"><path class="fig-grid" d="${grid}"/><rect class="fig-frame" x="0" y="0"
    width="${w}" height="${h}"/>${cells}</svg>`;
}

/** Question text with its [[fig:...]] tokens drawn; the rest escaped. */
export function richTextHtml(text) {
  const s = String(text);
  let out = "";
  let last = 0;
  for (const m of s.matchAll(TOKEN)) {
    out += escapeText(s.slice(last, m.index));
    const f = m[1] === "?" ? null : parseFigure(m[1]);
    out += m[1] === "?" ? '<span class="fig-blank" role="img" aria-label="the figure to find">?</span>'
      : f ? figureSvg(f) : escapeText(m[0]);
    last = m.index + m[0].length;
  }
  return out + escapeText(s.slice(last));
}

/** An option: a figure if it is one, else escaped text. */
export function optionHtml(text) {
  const f = parseFigure(text);
  return f ? figureSvg(f) : escapeText(text);
}
