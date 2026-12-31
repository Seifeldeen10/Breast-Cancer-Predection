"""HTML for the progress steps, risk card, score bars and explanation chart.

Layout uses logical properties (inline-start/end), so it mirrors itself in Arabic.
"""

from html import escape

from src.data import LABELS as LEVELS

# "Not high" is shown in a neutral color without a check mark, because it is not an all-clear.
ICONS = {"Not high": "○", "High": "▲", "Benign": "✓", "Malignant": "▲"}

CSS = """<style>
.stMain .block-container {font-family: "Source Sans", "Segoe UI", Tahoma, Arial, sans-serif; max-width: 760px;}
.stMain [class*="st-key-section"] [role="radiogroup"] {flex-wrap: nowrap;}
.stMain [class*="st-key-section"] button {padding-inline: 8px; min-width: 0;}
.bc-steps {display: flex; gap: 6px; margin: 4px 0 6px;}
.bc-steps span {flex: 1; height: 6px; border-radius: 3px; background: #e8dfe4;}
.bc-steps span.on {background: #a8326e;}
.bc-stepname {font-size: .9rem; color: #65565f;}
.bc-card {border-radius: 14px; padding: 20px 24px; border: 1px solid; margin: 8px 0;}
.bc-card.Benign {background: #eef8f0; border-color: #9fd3aa;}
.bc-card.Not {background: #f3f5f9; border-color: #b9c4d6;}
.bc-card.High, .bc-card.Malignant {background: #fdefee; border-color: #e9a4a0;}
.bc-card .cap {font-size: .95rem; color: #51444c;}
.bc-card .lvl {font-size: 2.2rem; font-weight: 700; line-height: 1.3; color: #231a20;}
.bc-scale {display: flex; gap: 4px; margin-top: 12px;}
.bc-scale div {flex: 1; text-align: center; font-size: .9rem; color: #65565f;}
.bc-scale i {display: block; height: 8px; border-radius: 4px; background: #d9cfd4; margin-bottom: 4px;}
.bc-scale .on {font-weight: 700; color: #231a20;}
.bc-scale .on i {background: #231a20;}
.bc-row {display: grid; grid-template-columns: minmax(110px, 38%) 1fr; gap: 14px; align-items: center;
         padding: 7px 0; border-bottom: 1px solid #f0eaed;}
.bc-row .name {font-weight: 600; line-height: 1.3; color: #231a20;}
.bc-row .ans {font-size: .87rem; color: #65565f; font-weight: 400;}
.bc-bar {display: grid; grid-template-columns: 1fr 1fr; position: relative;}
.bc-bar::after {content: ""; position: absolute; inset-block: -4px; inset-inline-start: 50%; width: 1px; background: #a99aa3;}
.bc-half {display: flex; height: 16px;}
.bc-half.low {justify-content: flex-end;}
.bc-half b {display: block; height: 100%; min-width: 3px;}
.bc-half.low b {background: #2a78d6; border-start-start-radius: 4px; border-end-start-radius: 4px;}
.bc-half.up b {background: #d1453f; border-start-end-radius: 4px; border-end-end-radius: 4px;}
.bc-word {font-size: .82rem; color: #51444c; grid-column: 1 / -1; margin-top: 3px;}
.bc-word.up {padding-inline-start: 50%; margin-inline-start: 6px;}
.bc-word.low {padding-inline-end: 50%; margin-inline-end: 6px; text-align: end;}
.bc-head {display: grid; grid-template-columns: minmax(110px, 38%) 1fr; gap: 14px; font-size: .87rem; color: #51444c;}
.bc-head div {display: flex; justify-content: space-between; grid-column: 2;}
.bc-head i {display: inline-block; width: 10px; height: 10px; border-radius: 2px; margin-inline-end: 6px;}
.bc-score {display: grid; grid-template-columns: 90px 1fr 56px; gap: 12px; align-items: center; padding: 5px 0; color: #231a20;}
.bc-score .track {height: 12px; border-radius: 4px; background: #f0eaed;}
.bc-score .track b {display: block; height: 100%; border-radius: 4px; background: #b9a7b1;}
.bc-score.on {font-weight: 700;}
.bc-score.on .track b {background: #a8326e;}
</style>"""

RTL_CSS = """<style>
.stMain .block-container {direction: rtl; text-align: right;}
.stMain [data-testid="stHeading"] *, .stMain [data-testid="stMarkdown"] *,
.stMain [data-testid="stCaptionContainer"] *, .stMain [data-testid="stAlert"] * {text-align: right;}
.stMain [data-testid="stButtonGroup"], .stMain [data-testid="stButtonGroup"] [role="radiogroup"] {direction: ltr;}
</style>"""


def stepper(names: list[str], current: int, caption: str) -> str:
    dots = "".join(f'<span class="{"on" if i <= current else ""}"></span>' for i in range(len(names)))
    return f'<div class="bc-steps" aria-hidden="true">{dots}</div><div class="bc-stepname">{escape(caption)}</div>'


def result_card(caption: str, level: str, names: dict, levels: list[str] = LEVELS) -> str:
    scale = "".join(
        f'<div class="{"on" if key == level else ""}"><i></i>{escape(names[key])}</div>' for key in levels)
    return (f'<div class="bc-card {level}"><div class="cap">{escape(caption)}</div>'
            f'<div class="lvl"><span aria-hidden="true">{ICONS[level]}</span> {escape(names[level])}</div>'
            f'<div class="bc-scale">{scale}</div></div>')


def notice_card(title: str, text: str) -> str:
    return (f'<div class="bc-card Not"><div class="lvl" style="font-size:1.6rem">{escape(title)}</div>'
            f'<div class="cap">{escape(text)}</div></div>')


def percent(score: float) -> str:
    """Never show a flat 0% or 100%, because the model is never certain."""
    return "&gt;99%" if score > 0.99 else "&lt;1%" if score < 0.01 else f"{score:.0%}"


def score_bars(scores: dict, level: str, names: dict, levels: list[str] = LEVELS) -> str:
    return "".join(
        f'<div class="bc-score {"on" if key == level else ""}"><span>{escape(names[key])}</span>'
        f'<div class="track"><b style="width:{scores[key]:.1%}"></b></div><span dir="ltr">{percent(scores[key])}</span></div>'
        for key in levels)


def strength_word(effect: float, words: list[str]) -> str:
    size = abs(effect)
    return words[2] if size >= 2 else words[1] if size >= 0.75 else words[0]


def factor_chart(factors: list[tuple], lowered: str, raised: str, words: list[str]) -> str:
    """Bars grow from a center line: effects that lowered the score on one side, raised on the other."""
    longest = max(abs(effect) for *_, effect in factors)
    # Keep a set of small effects looking small instead of stretching them to full width.
    scale = max(longest, 2.0)
    rows = ""
    for name, answer, effect in factors:
        side = "up" if effect > 0 else "low"
        text = f"{raised if effect > 0 else lowered} {strength_word(effect, words)}"
        bar = f'<b style="width:{abs(effect) / scale:.0%}"></b>'
        halves = (f'<div class="bc-half low">{bar if side == "low" else ""}</div>'
                  f'<div class="bc-half up">{bar if side == "up" else ""}</div>')
        rows += (f'<div class="bc-row" title="{escape(name)}: {escape(text)}">'
                 f'<div class="name">{escape(name)}<div class="ans">{escape(answer)}</div></div>'
                 f'<div><div class="bc-bar">{halves}</div><div class="bc-word {side}">{escape(text)}</div></div></div>')
    head = (f'<div class="bc-head"><div><span><i style="background:#2a78d6"></i>{escape(lowered)}</span>'
            f'<span><i style="background:#d1453f"></i>{escape(raised)}</span></div></div>')
    return head + rows
