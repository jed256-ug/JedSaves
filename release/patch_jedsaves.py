#!/usr/bin/env python3
"""Apply the JedSaves 1.2 network comparison patch to the extracted Android bundle."""
from pathlib import Path
import re, sys

root = Path(sys.argv[1])
targets = [
    root / "android/app/src/main/assets/index.html",
    root / "www/index.html",
]
css = """
/* JedSaves 1.2 network comparison */
.networkcompare{margin:16px 0;padding:14px;border:1px solid var(--line);border-radius:14px;background:#fbfdfb}
.networkcompare h3{font-size:15px;margin:0 0 10px}
.networkgrid{display:grid;grid-template-columns:1fr 1fr;gap:9px}
.networkbox{border:1px solid var(--line);border-radius:12px;padding:11px;background:#fff}
.networkbox.winner{border-color:#8bc9a1;background:var(--pale)}
.networkbox small{display:block;color:var(--muted);font-size:10px;margin-bottom:5px}
.networkbox strong{display:block;font-size:17px}
.networkmeta{font-size:11px;color:var(--muted);margin-top:5px}
.networkwinner{font-size:11px;color:var(--dark);font-weight:850;margin-top:6px}
@media(max-width:480px){.networkgrid{grid-template-columns:1fr 1fr}.networkbox strong{font-size:15px}}
"""
markup = """<div class="networkcompare" id="networkCompare" aria-live="polite"><h3>Airtel vs MTN — optimized total cost</h3><div class="networkgrid"><div class="networkbox" id="airtelCompareBox"><small>AIRTEL MONEY</small><strong id="airtelCompareTotal">UGX 0</strong><div class="networkmeta" id="airtelCompareMeta">Fees + tax</div><div class="networkwinner" id="airtelCompareWinner"></div></div><div class="networkbox" id="mtnCompareBox"><small>MTN MOMO</small><strong id="mtnCompareTotal">UGX 0</strong><div class="networkmeta" id="mtnCompareMeta">Fees + tax</div><div class="networkwinner" id="mtnCompareWinner"></div></div></div><p class="subtle" style="margin-bottom:0">Comparison uses the saved tariff tables. MTN default values may be estimates; verify the live charge before transacting.</p></div>"""
js = """
let comparison={};
['airtel','mtn'].forEach(network=>{
 const plan=optimize(amount,network,mode);
 const fees=plan.fees.reduce((a,b)=>a+b,0);
 const taxAmount=mode==='withdraw'&&document.getElementById('tax').checked?Math.round(amount*.005):0;
 comparison[network]={total:fees+taxAmount,fees,tax:taxAmount,count:plan.parts.length};
});
const winner=comparison.airtel.total===comparison.mtn.total?'tie':(comparison.airtel.total<comparison.mtn.total?'airtel':'mtn');
['airtel','mtn'].forEach(network=>{
 const c=comparison[network];
 document.getElementById(network+'CompareTotal').textContent=fmt(c.total);
 document.getElementById(network+'CompareMeta').textContent=fmt(c.fees)+' fees + '+fmt(c.tax)+' tax • '+c.count+' transaction(s)';
 document.getElementById(network+'CompareBox').classList.toggle('winner',winner===network);
 document.getElementById(network+'CompareWinner').textContent=winner===network?'LOWER ESTIMATED COST':(winner==='tie'?'SAME ESTIMATED COST':'');
});
"""
for file in targets:
    if not file.exists():
        raise SystemExit(f"Missing expected app file: {file}")
    html = file.read_text(encoding="utf-8")
    if "id=\"networkCompare\"" not in html:
        if "</style>" not in html or "</script>" not in html:
            raise SystemExit(f"Unexpected HTML structure in {file}")
        html = html.replace("</style>", css + "\n</style>", 1)
        marker = '<h3 class="sectiontitle">Transaction breakdown</h3>'
        if marker not in html:
            raise SystemExit(f"Could not find transaction breakdown section in {file}")
        html = html.replace(marker, markup + marker, 1)
        calc_marker = "document.getElementById('result').classList.add('show');"
        if calc_marker not in html:
            raise SystemExit(f"Could not find calculation result hook in {file}")
        html = html.replace(calc_marker, js + "\n" + calc_marker, 1)
        file.write_text(html, encoding="utf-8")
# Update Android version metadata.
gradle_file = root / "android/app/build.gradle"
if gradle_file.exists():
    gradle = gradle_file.read_text(encoding="utf-8")
    gradle = re.sub(r"versionCode\\s+\\d+", "versionCode 4", gradle)
    gradle = re.sub(r'versionName\\s+"[^"]+"', 'versionName "1.2"', gradle)
    gradle_file.write_text(gradle, encoding="utf-8")
print("JedSaves 1.2 patch applied.")
