import json, random, subprocess, time
from statistics import median
import polars as pl
from polars.testing import assert_frame_equal
from emm.indexing.polars_sni import PolarsSortedNeighbourhoodIndexer as New

base = "80d8b3ce477564fb7e40a5d0e6332e08d6ee5a23"
source = subprocess.check_output(["git", "show", base + ":emm/indexing/polars_sni.py"])
old = {"__name__": "baseline"}
exec(compile(source, "baseline.py", "exec"), old)
Old = old["PolarsSortedNeighbourhoodIndexer"]

for n, copies in [(200, 1), (500, 1), (1000, 1), (2500, 1), (5000, 1), (1000, 10), (200, 200)]:
    rng = random.Random(127)
    def frame(offset):
        keys = [f"k{2 * (i // copies) + offset:08d}" for i in range(n)]
        rng.shuffle(keys)
        return pl.DataFrame({"name": keys})

    ref, batch = frame(0), frame(1)
    models = [cls("name", window_length=3).fit(ref) for cls in (Old, New)]
    expected = models[0].transform(batch)
    assert expected.height == (2 * (n // copies) - 1) * copies**2
    assert_frame_equal(expected, models[1].transform(batch), check_exact=True)
    wall, cpu = [[], []], [[], []]
    for rep in range(10):
        for i in ((0, 1) if rep % 2 == 0 else (1, 0)):
            c, t = time.process_time_ns(), time.perf_counter_ns()
            result = models[i].transform(batch)
            wall[i].append((time.perf_counter_ns() - t) / 1e6)
            cpu[i].append((time.process_time_ns() - c) / 1e6)
            assert_frame_equal(result, expected, check_exact=True)
            del result
    assert models[0].mapping == models[1].mapping
    print(json.dumps(dict(n=n, copies=copies, pairs=expected.height, wall_ms=wall, cpu_ms=cpu,
                          cpu_ratio=median(x / y for x, y in zip(*cpu)),
                          wall_ratio=median(x / y for x, y in zip(*wall)))))
