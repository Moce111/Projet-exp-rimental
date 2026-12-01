"""Analyse des données anonymisées de l'expérience de perception musicale.

Usage (depuis la racine du dépôt) :
    pip install -r analysis/requirements.txt
    python analysis/analyse.py

Lit data/donnees_anonymisees.csv, écrit les figures dans figures/ et les
résultats chiffrés dans analysis/resultats.txt (les chiffres du README en
proviennent).

Les participants n'ayant que 30 essais par tâche, tirés au hasard, on n'analyse
pas des moyennes par personne : on modélise tous les essais avec des équations
d'estimation généralisées (GEE, regroupées par participant), qui tiennent compte
du fait que les essais d'une même personne ne sont pas indépendants.
"""
import warnings
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf
from scipy import stats
from scipy.special import expit

warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parent.parent
FIG = ROOT / "figures"
FIG.mkdir(exist_ok=True)
OUT = []

BLUE, ORANGE, GREY = "#257de0", "#f47230", "#d9d9d9"
CONT_COLOR = {"C4-D4": BLUE, "A4-B4": ORANGE}
plt.rcParams.update({
    "font.size": 10, "axes.edgecolor": "#999", "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": "#eee", "axes.axisbelow": True, "axes.labelcolor": "#555",
    "figure.dpi": 150, "savefig.bbox": "tight",
})


def say(*args):
    line = " ".join(str(a) for a in args)
    print(line)
    OUT.append(line)


def wilson(k, n, z=1.96):
    """Intervalle de confiance à 95 % d'une proportion (méthode de Wilson)."""
    p = k / n
    den = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / den
    half = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return centre - half, centre + half


def gee(formula, data):
    return smf.gee(formula, groups="participant", data=data, family=sm.families.Binomial()).fit()


def title(ax, text):
    ax.set_title(text, loc="left", fontsize=11, fontweight="bold")


# ---------------------------------------------------------------------------
d = pd.read_csv(ROOT / "data" / "donnees_anonymisees.csv")
d["correct"] = d["correct"].where(d["correct"] >= 0)  # -1 = pas de réponse
d["rating"] = d["rating"].where(d["rating"] > 0)
parts = d.groupby("participant").first()
d["musicien"] = d["music_3years"].map({"oui": "oui", "non": "non"}).fillna("inconnu")

say("=" * 70, "\nÉCHANTILLON\n" + "=" * 70)
say("Participants :", len(parts))
say("Continuum :", parts["continuum"].value_counts().to_dict())
say("Touches :", parts["key_mapping"].value_counts().to_dict())
say("Appareil :", parts["device"].fillna("inconnu").value_counts().to_dict())
say("Musique >= 3 ans :", parts["music_3years"].fillna("inconnu").value_counts().to_dict())
say("Instrument/chant :", parts["instrument"].fillna("inconnu").value_counts().to_dict())
say("Solfège :", parts["solfege"].fillna("inconnu").value_counts().to_dict())
say("Français langue maternelle :", parts["french_native"].fillna("inconnu").value_counts().to_dict())
say("Audition normale déclarée :", parts["hearing_ok"].fillna("inconnu").value_counts().to_dict())

# ---------------------------------------------------------------------------
say("\n" + "=" * 70, "\nEXPÉRIENCE 1 : notes identiques ou différentes\n" + "=" * 70)
e1_all = d[d["phase"] == "exp1_discrimination"]
say("Essais sans réponse (exclus) :", int(e1_all["correct"].isna().sum()), "sur", len(e1_all))
e1 = e1_all.dropna(subset=["correct"])
say("Proportion d'essais « identiques » présentés :", round((e1_all["pair_type"] == "same").mean(), 3),
    "(attendu 0.50 ; voir le biais de la fonction shuffle dans le README)")
n_diff = e1_all[e1_all["pair_type"] == "diff"].groupby("participant").size().reindex(parts.index, fill_value=0)
say("Essais « différents » par participant : min", n_diff.min(), "médiane", int(n_diff.median()), "max", n_diff.max())
for pt, g in e1.groupby("pair_type"):
    say(f"  Taux de réussite, paires {pt} : {g['correct'].mean():.3f} (n = {len(g)})")

diff = e1[e1["pair_type"] == "diff"].copy()
tab = diff.groupby("degree")["correct"].agg(["sum", "count"])
tab["taux"] = tab["sum"] / tab["count"]
tab[["ic_bas", "ic_haut"]] = [wilson(k, n) for k, n in zip(tab["sum"], tab["count"])]
say("Paires différentes, par intervalle (degré 2 = seconde ... 8 = octave) :")
say(tab.round(3).to_string())
m = gee("correct ~ degree", diff)
say(f"GEE réussite ~ intervalle : rapport de cotes par degré = {np.exp(m.params['degree']):.2f}, "
    f"p = {m.pvalues['degree']:.3f}")
diff["seconde"] = (diff["degree"] == 2).astype(int)
m = gee("correct ~ seconde", diff)
say(f"GEE secondes vs autres intervalles : rapport de cotes = {np.exp(m.params['seconde']):.2f}, "
    f"p = {m.pvalues['seconde']:.3f}")
rt = diff[(diff["correct"] == 1) & (diff["rt_ms"] > 0)]
r, p = stats.spearmanr(rt["degree"], rt["rt_ms"])
say(f"Temps de réponse (bonnes réponses) ~ intervalle : rho de Spearman = {r:.2f}, p = {p:.3f}")
say("Article (Mandarins, non-musiciens) : 0.87 pour les secondes, 0.94-0.97 pour les autres intervalles.")

fig, ax = plt.subplots(figsize=(6.5, 4))
t = tab[tab["count"] >= 10]
ax.errorbar(t.index, t["taux"], yerr=[t["taux"] - t["ic_bas"], t["ic_haut"] - t["taux"]],
            fmt="o-", color=BLUE, capsize=3, lw=2, ms=7)
for x, n in zip(t.index, t["count"]):
    ax.text(x, 0.795, f"n={int(n)}", ha="center", fontsize=8, color="#666")
ax.set_ylim(0.77, 1.01)
ax.set_xlabel("Intervalle (2 = seconde … 7 = septième ; octave exclue : trop peu d'essais)")
ax.set_ylabel("Taux de bonnes réponses (IC 95 %)")
title(ax, "Exp. 1 : paires différentes, performance au plafond")
fig.savefig(FIG / "exp1_discrimination.png")
plt.close(fig)

# ---------------------------------------------------------------------------
say("\n" + "=" * 70, "\nEXPÉRIENCE 2a : discrimination sur le continuum\n" + "=" * 70)
e2 = d[d["phase"] == "exp2_discrimination"].dropna(subset=["correct"])
order = ["same", "D13", "D35", "D57", "D79"]
tab2 = e2.groupby(["continuum", "pair_type"])["correct"].agg(["mean", "count"]).round(3)
say(tab2.unstack(0).loc[order].to_string())
for cont, g in e2.groupby("continuum"):
    s = g[g["pair_type"] == "same"]["correct"].mean()
    pscore = {pt: round(float(0.5 * s + 0.5 * g[g["pair_type"] == pt]["correct"].mean()), 3) for pt in order[1:]}
    say(f"Score P (formule de l'article, P(S) = P(D) = 0.5), {cont} : {pscore}")
dd = e2[e2["pair_type"] != "same"]
m = gee("correct ~ C(pair_type) * C(continuum)", dd)
say("GEE réussite ~ paire x continuum (paires différentes) :")
say(m.summary().tables[1].as_text())
dd = dd.assign(frontiere=(dd["pair_type"] == "D35").astype(int))
m = gee("correct ~ frontiere", dd)
say(f"D35 (à cheval sur la frontière) vs autres paires : rapport de cotes = {np.exp(m.params['frontiere']):.2f}, "
    f"p = {m.pvalues['frontiere']:.3f}")
m = gee("correct ~ C(device) + C(pair_type == 'same')", e2.dropna(subset=["device"]))
say(f"Effet de l'appareil (téléphone vs ordinateur) : rapport de cotes = {np.exp(m.params.iloc[1]):.2f}, "
    f"p = {m.pvalues.iloc[1]:.4f}")
say("Taux de réussite par appareil :", e2.groupby(e2["device"].fillna("inconnu"))["correct"].mean().round(3).to_dict())

fig, ax = plt.subplots(figsize=(6.5, 4))
for cont, off in [("C4-D4", -0.1), ("A4-B4", 0.1)]:
    g = e2[e2["continuum"] == cont].groupby("pair_type")["correct"].agg(["sum", "count"]).loc[order]
    rate = g["sum"] / g["count"]
    ci = np.array([wilson(k, n) for k, n in zip(g["sum"], g["count"])])
    ax.errorbar(np.arange(5) + off, rate, yerr=[rate - ci[:, 0], ci[:, 1] - rate], fmt="o-",
                color=CONT_COLOR[cont], capsize=3, lw=1.6, ms=6, label=cont)
ax.set_xticks(range(5), ["Identiques", "D13", "D35", "D57", "D79"])
ax.set_ylim(0.76, 1.01)
ax.set_ylabel("Taux de bonnes réponses (IC 95 %)")
ax.legend(frameon=False, loc="lower left", ncol=2)
title(ax, "Exp. 2a : discrimination, pas de pic à la frontière (D35)")
fig.savefig(FIG / "exp2_discrimination.png")
plt.close(fig)

# ---------------------------------------------------------------------------
say("\n" + "=" * 70, "\nEXPÉRIENCE 2b : identification (do/ré ou la/si)\n" + "=" * 70)
ident = d[(d["phase"] == "exp2_identification") & (d["response"] != "aucune_reponse")].copy()
say("Essais sans réponse (exclus) :", int((d[d["phase"] == "exp2_identification"]["response"] == "aucune_reponse").sum()))
ident["aigu"] = ident["response"].isin(["ré", "si"]).astype(int)
ident["pas"] = ident["stim1"].astype(int)
say(ident.groupby(["continuum", "pas"])["aigu"].agg(["mean", "count"]).round(2).unstack(0).to_string())
fits = {}
for cont, g in ident.groupby("continuum"):
    m = gee("aigu ~ pas", g)
    b0, b1 = m.params
    fits[cont] = (b0, b1)
    say(f"{cont} : frontière (50 %) au pas {-b0 / b1:.2f}, pente logistique = {b1:.2f} "
        f"(p = {m.pvalues['pas']:.2g}), {g['participant'].nunique()} participants")
m = gee("aigu ~ pas * C(continuum)", ident)
say("Différence de pente entre continua :", f"p = {m.pvalues['pas:C(continuum)[T.C4-D4]']:.3f}")
say("Article : frontière 4.25 (C4-D4) et 4.77 (A4-B4) ; pente plus forte pour C4-D4.")

fig, ax = plt.subplots(figsize=(6.5, 4))
xs = np.linspace(1, 9, 100)
for cont, (b0, b1) in fits.items():
    pm = ident[ident["continuum"] == cont].groupby("pas")["aigu"].mean()
    ax.plot(pm.index, pm, "o", color=CONT_COLOR[cont], ms=6, mec="white", mew=1.2)
    ax.plot(xs, expit(b0 + b1 * xs), color=CONT_COLOR[cont], lw=2,
            label={"C4-D4": "C4–D4 (do → ré)", "A4-B4": "A4–B4 (la → si)"}[cont])
ax.axhline(0.5, color="#bbb", lw=0.8, ls="--")
ax.set_xlabel("Pas du continuum (1 = note grave, 9 = note aiguë)")
ax.set_ylabel("Proportion de réponses « note aiguë »")
ax.legend(frameon=False, loc="upper left")
title(ax, "Exp. 2b : identification, courbe progressive")
fig.savefig(FIG / "exp2_identification.png")
plt.close(fig)

# ---------------------------------------------------------------------------
say("\n" + "=" * 70, "\nEXPÉRIENCE 3 : distance subjective (1 à 5)\n" + "=" * 70)
e3 = d[d["phase"] == "exp3_distance"].dropna(subset=["rating"]).copy()
order_check = e3.groupby("trial")["semitones"].nunique().max() == 1
say("Ordre de présentation identique pour tous (intervalles croissants) :", order_check)
say(e3.groupby("semitones")["rating"].agg(["mean", "std", "count"]).round(2).to_string())
pm = e3.groupby(["participant", "semitones"])["rating"].mean().unstack()
say("Friedman (effet de l'intervalle) :", stats.friedmanchisquare(*[pm[k] for k in pm.columns]))
rho = e3.groupby("participant").apply(lambda g: stats.spearmanr(g["semitones"], g["rating"])[0])
say(f"Rho de Spearman par participant : médiane {rho.median():.2f} (min {rho.min():.2f}, max {rho.max():.2f})")
w = stats.wilcoxon(pm[12], pm[7])
say(f"Octave vs quinte : différence moyenne {(pm[12] - pm[7]).mean():.2f}, Wilcoxon p = {w.pvalue:.2g}")
say("Part de « 5 » pour l'octave :", round((e3[e3["semitones"] == 12]["rating"] == 5).mean(), 2))
m_lin = smf.mixedlm("rating ~ semitones", e3, groups="participant").fit()
e3["log_semitones"] = np.log(e3["semitones"])
m_log = smf.mixedlm("rating ~ log_semitones", e3, groups="participant").fit()
e3["rang"] = e3["semitones"].rank(method="dense")
m_rank = smf.mixedlm("rating ~ rang", e3, groups="participant").fit()
say(f"Log-vraisemblance : demi-tons {m_lin.llf:.1f} ; log(demi-tons) {m_log.llf:.1f} ; "
    f"rang dans la séquence {m_rank.llf:.1f} (plus élevé = meilleur ajustement)")
say("=> la note suit aussi bien le rang de présentation que la taille de l'intervalle : "
    "l'ordre fixe empêche de séparer les deux explications.")

fig, ax = plt.subplots(figsize=(6.5, 4))
for _, row in pm.iterrows():
    ax.plot(row.index, row.values, color=GREY, lw=0.8, zorder=1)
mean = e3.groupby("semitones")["rating"].mean()
ax.errorbar(mean.index, mean, yerr=1.96 * pm.sem(), fmt="o-", color=BLUE, lw=2.5, ms=7, capsize=3, zorder=3)
ax.text(8.3, 2.2, "moyenne (IC 95 %)\ngris : un participant\nordre de passage : 1 → 12", fontsize=8, color="#666")
ax.set_xticks([1, 2, 3, 4, 5, 7, 12])
ax.set_ylim(1, 5.2)
ax.set_xlabel("Taille de l'intervalle (demi-tons)")
ax.set_ylabel("Distance perçue (1 = très proches, 5 = très éloignées)")
title(ax, "Exp. 3 : distance subjective")
fig.savefig(FIG / "exp3_distance.png")
plt.close(fig)

(ROOT / "analysis" / "resultats.txt").write_text("\n".join(OUT) + "\n", encoding="utf-8")
print("\nFigures écrites dans figures/, résultats dans analysis/resultats.txt")
