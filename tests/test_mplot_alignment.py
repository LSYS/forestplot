import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import pytest
from matplotlib.collections import LineCollection, PathCollection

from forestplot import mforestplot


@pytest.mark.parametrize("groupvar", [None, "group"])
@pytest.mark.parametrize("omit", [False, True])
def test_model_rows_follow_variable_labels(groupvar, omit):
    # The second model lists the variables backwards and may omit an estimate.
    rows = [
        (model, f"v{i}", f"group{i % 2}", base + i)
        for model, base, terms in [("A", 0, range(10)), ("B", 10, reversed(range(10)))]
        for i in terms
        if not (omit and model == "B" and i == 4)
    ]
    rows.append(("other", "excluded", "group0", 30))
    df = pd.DataFrame(rows, columns=["model", "term", "group", "coef"])
    df["lo"], df["hi"] = df.coef - 0.2, df.coef + 0.2
    ax = mforestplot(
        df,
        estimate="coef",
        ll="lo",
        hl="hi",
        varlabel="term",
        model_col="model",
        models=["A", "B"],
        groupvar=groupvar,
    )
    try:
        labels = [t.get_text().strip() for t in ax.get_yticklabels()]
        assert "excluded" not in labels
        expected = {coef: term for model, term, _, coef in rows if model != "other"}
        assert set(expected.values()) <= set(labels)
        markers, intervals = {}, {}
        for artist in ax.collections:
            if isinstance(artist, PathCollection):
                for x, y in artist.get_offsets():
                    if not np.ma.is_masked(x):
                        markers[round(x)] = labels[round(y)]
            elif isinstance(artist, LineCollection):
                for line in artist.get_segments():
                    if len(line) == 2 and line[0, 1] == line[1, 1]:
                        intervals[round(line[:, 0].mean())] = labels[round(line[0, 1])]
        assert markers == expected
        assert intervals == expected
    finally:
        plt.close(ax.figure)
