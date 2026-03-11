import pandas as pd
from sklearn.metrics import cohen_kappa_score
from statsmodels.stats.inter_rater import cohens_kappa


def interpret_kappa(k):
    if k < 0:
        return "No agreement"
    elif k < 0.20:
        return "Slight agreement"
    elif k < 0.40:
        return "Fair agreement"
    elif k < 0.60:
        return "Moderate agreement"
    elif k < 0.80:
        return "Substantial agreement"
    else:
        return "Almost perfect agreement"


def reliability_analysis(df, chairo1, chairo2, test_type, ids_remove=None):

    df = df.copy()

    # remove IDs if provided
    if ids_remove:
        df = df[~df["ID"].isin(ids_remove)]

    df = df.dropna(subset=[chairo1, chairo2])

    # allowed values logic
    if test_type == "LL_DTT":
        allowed = [1,2,3,4]
    else:
        allowed = [1,2]

    df = df[df[chairo1].isin(allowed) & df[chairo2].isin(allowed)]

    r1 = df[chairo1].astype(int)
    r2 = df[chairo2].astype(int)

    percent_agreement = (r1 == r2).mean() * 100

    contingency = pd.crosstab(r1, r2)

    kappa = cohen_kappa_score(r1, r2)

    interpretation = interpret_kappa(kappa)

    ci = cohens_kappa(contingency)

    return {
        "agreement": round(percent_agreement,2),
        "table": contingency,
        "kappa": round(kappa,3),
        "interpretation": interpretation,
        "ci": ci
    }