"""Transforme l'export brut du Google Sheet en un fichier anonymisé et publiable.

Usage :
    python analysis/anonymiser.py "chemin/vers/Expérience - Sheet1.csv"

Le fichier brut contient les identifiants choisis par les participants,
l'heure d'envoi et le navigateur utilisé (user_agent) : il ne doit PAS être
mis sur GitHub. Ce script :
  * ne garde que les sessions terminées (phase « fin » présente) ;
  * retire la session de test (identifiant « test ») ;
  * remplace chaque identifiant par un code P01, P02... (ordre d'arrivée) ;
  * supprime l'heure, l'identifiant de session et le user_agent ;
  * écrit une ligne par essai dans data/donnees_anonymisees.csv.
"""
import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "donnees_anonymisees.csv"
PROFILE_KEYS = ["alreadyDone", "instrument", "solfege", "years", "frenchNative", "hearingOK"]
TRIAL_KEYS = ["stim1", "stim2", "f1", "f2", "semitones", "degree", "pair_type"]
EXCLUDED_IDS = {"test"}


def main(raw_path: str) -> None:
    raw = pd.read_csv(raw_path)
    raw["payload"] = raw["payload_json"].map(json.loads)

    done = set(raw.loc[raw["phase"] == "fin", "session"])
    raw = raw[raw["session"].isin(done) & ~raw["participant"].isin(EXCLUDED_IDS)].copy()

    # Profil (questionnaire) et appareil : une ligne par session.
    q = raw[raw["phase"] == "questionnaire"]
    profiles = pd.DataFrame(
        {
            "session": q["session"].values,
            "device": q["payload"].map(lambda p: p.get("device")).values,
            **{k: q["payload"].map(lambda p, k=k: p.get("profile", {}).get(k)).values for k in PROFILE_KEYS},
        }
    )

    # Code anonyme dans l'ordre d'arrivée.
    order = raw.groupby("session")["received_at"].min().sort_values().index
    codes = {s: f"P{i + 1:02d}" for i, s in enumerate(order)}

    trials = raw[raw["phase"].str.startswith(("practice", "exp"))].copy()
    for k in TRIAL_KEYS:
        trials[k] = trials["payload"].map(lambda p, k=k: p.get(k))
    trials["key_mapping"] = trials["payload"].map(lambda p: p.get("key_mapping"))
    # Version de l'expérience : absente des premières données (= v1, ordre fixe dans l'exp. 3).
    trials["version"] = trials["payload"].map(lambda p: p.get("version", "v1"))
    trials = trials.merge(profiles, on="session", how="left")
    trials["participant"] = trials["session"].map(codes)

    cols = ["participant", "version", "continuum", "key_mapping", "device", *PROFILE_KEYS,
            "phase", "trial", *TRIAL_KEYS, "response_key", "response", "correct", "rt_ms", "rating_1to5"]
    trials = trials[cols].sort_values(["participant", "phase", "trial"])
    trials = trials.rename(columns={"alreadyDone": "already_done", "years": "music_3years", "frenchNative": "french_native",
                                    "hearingOK": "hearing_ok", "rating_1to5": "rating"})
    OUT.parent.mkdir(exist_ok=True)
    trials.to_csv(OUT, index=False)
    print(f"{trials['participant'].nunique()} participants, {len(trials)} essais -> {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
