"""Bài 15 equations as native Word OMML (hand-built from the LaTeX in draft_v1.md; adapted from ~/paper12/manuscript/eqs_p12.py).
EQS[n-1] is display Eq. (n) of the draft; INLINE maps each in-line $...$ LaTeX string of the draft to its OMML."""
from omml import v as V, t as T, txt as W, cat, sub, sup, subsup, frac, par, nary, func, FONT


def S(b, s): return sub(V(b), V(s))
def ind(x):  # indicator 1[.] with a double-struck 1
    one = f'<m:r><m:rPr><m:scr m:val="double-struck"/><m:sty m:val="p"/></m:rPr>{FONT}<m:t>1</m:t></m:r>'
    return cat(one, par(x, "[", "]"))
def sens(arm, s): return cat(sub(W("Sens"), V(arm)), par(s))
SSUB = sub(V("S"), W("sub")); SP = T("    ")
def mpb(): return subsup(V("m"), cat(V("p"), par(V("i"))), par(V("b")))
DB = sup(T("Δ"), par(V("b")))

# (1) window-bank channel
eq1 = cat(sub(V("c"), V("k")), par(V("h")), T(" = "), func("min", par(cat(T("1, "), func("max", par(cat(T("0, "), frac(cat(V("h"), T(" − "), S("L", "k")), T("175")))))))),
          T(","), SP, V("k"), T(" = 1, …, 8,"))
# (2) adapter output for arms A0 and A1
eq2 = cat(sub(V("y"), V("s")), par(V("h")), T(" = "), nary("∑", cat(V("k"), T("=1")), T("8"), cat(S("w", "k"), sub(V("c"), V("k")), par(V("h")))), T(" + "), V("b"))
# (3) operating threshold and detection rule
eq3 = cat(S("τ", "r"), T(" = "), sub(V("f"), par(cat(sub(V("N"), W("val")), T("+1")))), T(","), SP,
          W("nodule "), V("i"), W(" detected by run "), V("r"), T(" ⟺ "), sub(V("s"), cat(V("i"), T(","), V("r"))), T(" > "), S("τ", "r"))
# (4) per-nodule detection fraction over three seeds, and arm sensitivity in a set S
eq4 = cat(subsup(V("d"), V("i"), V("A")), T(" = "), frac(T("1"), T("3")),
          nary("∑", cat(V("r"), T(" ∈ {0,1,2}")), "", ind(cat(subsup(V("s"), cat(V("i"), T(","), V("r")), V("A")), T(" > "), subsup(V("τ"), V("r"), V("A"))))),
          T(","), SP, sens("A", V("S")), T(" = "), frac(T("1"), par(V("S"), "|", "|")), nary("∑", cat(V("i"), T(" ∈ "), V("S")), "", subsup(V("d"), V("i"), V("A"))))
# (5) primary endpoint
eq5 = cat(T("Δ"), T(" = "), sens("A1", SSUB), T(" − "), sens("A0", SSUB))
# (6) paired participant-level bootstrap replicate and percentile CI
num = nary("∑", cat(V("i"), T(" ∈ "), SSUB), "", cat(mpb(), par(cat(subsup(V("d"), V("i"), V("A1")), T(" − "), subsup(V("d"), V("i"), V("A0"))))))
den = nary("∑", cat(V("i"), T(" ∈ "), SSUB), "", mpb())
eq6 = cat(DB, T(" = "), frac(num, den), T(","), SP, sub(W("CI"), T("95%")), T(" = "),
          par(cat(sub(V("Q"), T("0.025")), par(DB), T(", "), sub(V("Q"), T("0.975")), par(DB)), "[", "]"))
EQS = [eq1, eq2, eq3, eq4, eq5, eq6]

INLINE = {
    r"$b = 0$": cat(V("b"), T(" = 0")),
    r"$c_k$": S("c", "k"),
    r"$f_{(1)} \ge f_{(2)} \ge \dots$": cat(sub(V("f"), par(T("1"))), T(" ≥ "), sub(V("f"), par(T("2"))), T(" ≥ …")),
    r"$L_k = -1000 + 175(k-1)$": cat(S("L", "k"), T(" = −1000 + 175"), par(cat(V("k"), T(" − 1")))),
    r"$\min(1, \max(0, (h+1000)/1400))$": func("min", par(cat(T("1, "), func("max", par(cat(T("0, "), par(cat(V("h"), T(" + 1000"))), T("/1400"))))))),
    r"$m_p^{(b)}$": subsup(V("m"), V("p"), par(V("b"))),
    r"$N_{\mathrm{val}} = 89$": cat(sub(V("N"), W("val")), T(" = 89")),
    r"$\tau_r$": S("τ", "r"),
    r"$w_k = 1/8$": cat(S("w", "k"), T(" = 1/8")),
    r"$y_s(h)$": cat(S("y", "s"), par(V("h"))),
}
