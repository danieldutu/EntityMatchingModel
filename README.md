# EntityMatchingModel performance figures

[Polars neighbourhood search, #53](https://github.com/ing-bank/EntityMatchingModel/pull/53) · [Pandas rank features, #54](https://github.com/ing-bank/EntityMatchingModel/pull/54) · [Measurements](metrics.json) · [Plot source](figures.py)

Both changes were measured independently against [80d8b3ce](https://github.com/ing-bank/EntityMatchingModel/commit/80d8b3ce477564fb7e40a5d0e6332e08d6ee5a23). They affect different pipelines. The speedups cannot be multiplied.

## Polars candidate generation

![Elapsed time in the complete candidate generation pipeline](pipeline53.png)

![How union ranks and repeated offsets retain duplicate references](window53.png)

![Ten paired observations and the repeat median by input size](scaling53.png)

![Output size with unique keys and duplicates](density53.png)

The complete transform includes two cosine channels. The controlled benchmark times only the sorted neighbourhood indexer. Timings are wall milliseconds. In the output diagrams each horizontal row is a sorted query and each vertical column is a sorted reference. Even with direct interval lookup the indexer must emit every qualifying pair.

## Pandas supervised matching

![CPU time in the complete supervised transform](pipeline54.png)

![The rounding tie and the raw gap](precision54.png)

![CPU speedups on seven feature columns](scaling54.png)

![Fitted feature extraction on small and large batches](batch54.png)

The full supervised transform includes retrieval and prediction. The fitted feature experiment uses precomputed candidates. The isolated benchmark computes seven columns from one score. Timings are process CPU milliseconds. At one query the repeat median falls below parity.

## Reproduction

The measurements contain only timings, dimensions, revisions and dataset labels. Each pair in `ms` and `repeat_ms` is ordered [base, patch]. For each condition the speedup is the median of ten within-pair ratios. The absolute times are separate medians. Small dots in the scaling charts are the original observations, offset vertically to reduce overlap. The repeat column reports a fresh run of the isolated benchmark. The full transforms and fitted feature experiments use their original measurements.

To regenerate all eight charts, run `python figures.py metrics.json plots` with librsvg's `rsvg-convert` on PATH. The public dataset preparation, pipeline settings and test commands are in the linked PRs.

For the synthetic benchmarks use a clone with the base commit available and EMM installed with the appropriate dependencies. Run from the root of the matching code revision with the scripts saved outside the checkout. The scripts obtain the baseline from Git and check exact frame equality for each repetition. Both were exercised on Apple M5 Pro, Python 3.12.16 and NumPy 2.2.6. Polars used version 2.2.0 with one thread. Pandas used version 2.3.3.

[Polars revision 9c8466bb](https://github.com/danieldutu/EntityMatchingModel/commit/9c8466bb5ec19d549a051f8656343fcd6b701de0)

```sh
PYTHONPATH=. PYTHONHASHSEED=0 POLARS_MAX_THREADS=1 python /path/to/benchmark53.py
```

[Pandas revision 1c6913b1](https://github.com/danieldutu/EntityMatchingModel/commit/1c6913b1a59346b442ffe0de49e396858d02bd86)

```sh
PYTHONPATH=. PYTHONHASHSEED=0 python /path/to/benchmark54.py
```
