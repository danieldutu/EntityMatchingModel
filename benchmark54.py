import json, subprocess, time, types
from statistics import median
import numpy as np
import pandas as pd
from emm.features import features_rank as new

old = types.ModuleType("baseline")
base = "80d8b3ce477564fb7e40a5d0e6332e08d6ee5a23"
exec(subprocess.check_output(["git", "show", base + ":emm/features/features_rank.py"]), vars(old))

def features(m, df):
    ranks = dict(rank=m.rank, top2_dist=m.top2_dist, ptp=m.feat_ptp,
                 dist_to_max=m.dist_to_max, dist_to_min=m.dist_to_min)
    diffs = dict(diff_to_next=m.diff_to_next, diff_to_prev=m.diff_to_prev)
    return pd.concat([m.calc_rank_features(df, ranks, ["s"]),
                      m.calc_diff_features(df, diffs, ["s"])], axis=1)

for groups in (1, 2, 10, 50, 100, 500, 1000):
    rng = np.random.default_rng(42)
    df = pd.DataFrame({"uid": np.repeat(np.arange(groups), 10),
                       "s": rng.random(groups * 10, dtype=np.float32)})
    ref = features(old, df)
    samples = []
    for i in range(11):
        pair = [0, 0]
        for j in ([1, 0] if i % 2 else [0, 1]):
            start = time.process_time_ns()
            got = features((old, new)[j], df)
            pair[j] = (time.process_time_ns() - start) / 1e6
            pd.testing.assert_frame_equal(ref, got, check_exact=True)
        if i:
            samples.append(pair)
    print(json.dumps([groups, median(a / b for a, b in samples), samples]), flush=True)
