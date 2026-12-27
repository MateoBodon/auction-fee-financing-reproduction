"""Regenerate the README chart and a local financing comparison. OpenAI Codex."""
from fractions import Fraction as F
from pathlib import Path

from checks import n2_global as cert

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "work/reproduction"
BLUE, GREEN, INK = "#1d4e89", "#106e66", "#233950"


def chart(policies, crossing):
    """Use the full-financing CSV grid and draw the two limits separately."""
    _, _, leakage, high, low, _ = crossing
    left, right, base = 72, 640, 316

    def x(value):
        return left + float(value) * (right - left) / 6

    def y(value):
        return base - float(value) * 128

    s, h, l = x(leakage), y(high), y(low)
    points = [(x(L), y(fee)) for q, L, _, fee, _ in policies if q == 1 and L < leakage]
    points.append((s, h))
    curve = " ".join(f"{a:.3f},{b:.3f}" for a, b in points)
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="688" height="400" '
           'viewBox="0 0 688 400" role="img" aria-labelledby="title desc">',
           '<title id="title">Optimal entry fee with full financing</title>',
           f'<desc id="desc">The fee rises to {float(high):.5f} as leakage approaches '
           f'{float(leakage):.5f}, then falls to {float(low):.1f}. At the exact switch '
           'both fees give 50% success.</desc>',
           '<rect width="688" height="400" fill="#f8fafc" rx="14"/>',
           f'<g font-family="Helvetica,Arial,sans-serif" font-size="21" fill="{INK}">',
           '<text x="26" y="39" font-size="23" font-weight="bold">Entry fee / initial resources</text>',
           f'<text x="660" y="39" fill="{BLUE}" text-anchor="end">Full financing</text>']
    for k in range(4):
        b = y(k / 2)
        svg += [f'<path d="M{left} {b} H{right}" stroke="#ccd6e1" stroke-width="1.5"/>',
                f'<text x="57" y="{b+7}" text-anchor="end">{k / 2:.1f}</text>']
    for k in range(7):
        svg.append(f'<text x="{x(k):.3f}" y="347" text-anchor="middle">{k}</text>')
    svg += [
        '<text x="356" y="383" text-anchor="middle">Leakage</text>',
        f'<path d="M{s:.3f} 80 V{base}" stroke="#728599" stroke-width="2" stroke-dasharray="4 6"/>',
        f'<text x="{s:.3f}" y="72" text-anchor="middle">L ≈ {float(leakage):.5f}</text>',
        f'<polyline points="{curve}" fill="none" stroke="{BLUE}" stroke-width="5" stroke-linejoin="round"/>',
        f'<circle cx="{s:.3f}" cy="{h:.3f}" r="8" fill="{BLUE}"/>',
        f'<path d="M{s:.3f} {l} H{right}" stroke="{GREEN}" stroke-width="5" stroke-dasharray="13 6"/>',
        f'<rect x="{s-8:.3f}" y="{l-8}" width="16" height="16" fill="{GREEN}"/>',
        f'<text x="{s+18:.3f}" y="{h+7:.3f}" fill="{BLUE}" font-weight="bold">{float(high):.5f}</text>',
        f'<text x="{s+18:.3f}" y="{l+31}" fill="{GREEN}" font-weight="bold">{float(low):.1f}</text>',
        f'<text x="{s+18:.3f}" y="167">50% success</text>',
        f'<text x="{s+18:.3f}" y="192">at either fee</text>',
        '</g></svg>']
    return "\n".join(svg) + "\n"


def comparison(rows):
    blocks = []
    for q, t, L, high, low, loss in reversed(rows):
        # At the exact tie total success is 1/2. The singleton component
        # is 2t(1-t). The remainder also equals the worst retention loss.
        singletons = 2*t*(1-t)
        pairs = F(1, 2) - singletons
        cert.require(abs(pairs - loss) < cert.DISPLAY, "inconsistent retention loss")
        blocks.append(f"""<details{' open' if q == 1 else ''}>
<summary>{float(q):.0%} financing · switch at {float(L):.5f}</summary>
<p>High fee <b>{float(high):.5f}</b> · cutoff {float(t):.5f}</p>
<div class="bar"><i style="width:{float(2*singletons):.6%}"></i></div>
<p>{float(singletons):.4%} singleton + {float(pairs):.4%} pair success</p>
<p>Low fee <b>{float(low):.5f}</b> · cutoff 0.5</p>
<div class="bar"><i style="width:100%"></i></div>
<p>50% singleton success. No successful pairs.</p>
<p>At leakage 6, keeping the high cutoff costs <b>{100*float(loss):.4f}
percentage points</b> of success. All its pair successes have disappeared.</p>
</details>""")
    return """<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>How financing changes the fee switch</title>
<style>
body{max-width:43rem;margin:2rem auto;padding:0 1rem;font:110%/1.5 system-ui;color:#233950}
h1{font-size:1.65em;line-height:1.2}img{width:100%}details{border-top:1px solid #cad6df}
summary{cursor:pointer;color:#1d4e89;font-weight:650;padding:.85rem 0}
p{margin:.25rem 0 1rem}.bar{height:1rem;background:repeating-linear-gradient(45deg,#a74c09 0 4px,#ffe1ba 4px 7px)}
i{display:block;height:100%;background:#1d4e89}
</style>
<h1>How financing changes the fee switch</h1>
<img src="fee-switch.svg" alt="At full financing the optimal fee drops at leakage 4.13720.">
<p>Open a share of fee revenue used to cover losses. Each bar shows the 50% of auctions that
succeed at that share’s exact switch. Solid blue marks one entrant and stripes mark two.
Percentages refer to all auctions. Displayed inputs and outcomes are rounded.</p>
""" + "\n".join(blocks) + """
<p>Two uniform bidders, deterministic size. Calculated from crossover_values.csv.
See N2_CERTIFICATE.md for bounds. Supplemental comparison by OpenAI Codex.</p></html>
"""


def main():
    cert.main()
    switches = cert.read_rows("crossover_values.csv",
                              "theta cutoff leakage high_fee singleton_fee maximal_retention_regret")
    policies = cert.read_rows("financing_policies.csv", "theta leakage cutoff fee success")
    OUT.mkdir(exist_ok=True, parents=True)
    svg = OUT / "fee-switch.svg"
    svg.write_bytes(chart(policies, switches[-1]).encode("utf-8"))
    cert.require(svg.read_bytes() == (ROOT / "docs" / svg.name).read_bytes(), "README chart changed")
    (OUT / "financing.html").write_bytes(comparison(switches).encode("utf-8"))
    print("PASS README chart. Open work/reproduction/financing.html")


if __name__ == "__main__":
    main()
