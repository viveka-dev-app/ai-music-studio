"""Measure four storage formats against one audio analysis result."""

import argparse
import json
import tempfile
import time
import tracemalloc
from pathlib import Path

import numpy as np

from audio_analysis import AudioAnalyzer, load_features
from audio_analysis.schema import FEATURE_NAMES


def timed(operation):
    tracemalloc.start()
    start = time.perf_counter()
    value = operation()
    elapsed = time.perf_counter() - start
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return value, elapsed, peak


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("input", type=Path)
    parser.add_argument("--original-json", type=Path)
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()
    result, analysis_s, analysis_peak = timed(lambda: AudioAnalyzer().analyze(args.input))
    reference = result.document
    modes = [("json", "float32"), ("compact", "float32"), ("gzip", "float32"),
             ("hybrid", "float32"), ("hybrid", "float16")]
    rows = []
    with tempfile.TemporaryDirectory() as directory:
        for storage_format, dtype in modes:
            path = Path(directory) / (f"{storage_format}-{dtype}.json.gz" if storage_format == "gzip"
                                      else f"{storage_format}-{dtype}.json")
            _, save_s, save_peak = timed(lambda current=path, mode=storage_format, kind=dtype:
                                        result.save(current, storage_format=mode, dtype=kind))
            loaded, load_s, load_peak = timed(lambda current=path: load_features(current))
            sizes = {"main_bytes": path.stat().st_size}
            sidecar = path.with_suffix(".features.npz")
            if sidecar.exists():
                sizes["npz_bytes"] = sidecar.stat().st_size
            maximum_error = max(float(np.max(np.abs(
                np.asarray(reference["features"][name], dtype=np.float64) -
                np.asarray(loaded.document["features"][name], dtype=np.float64))))
                for name in FEATURE_NAMES)
            rows.append({"format": storage_format, "dtype": dtype, **sizes,
                         "total_bytes": sum(sizes.values()), "save_s": save_s,
                         "load_s": load_s, "save_peak_mib": save_peak / 1048576,
                         "load_peak_mib": load_peak / 1048576, "max_feature_error": maximum_error})
    original_bytes = args.original_json.stat().st_size if args.original_json else None
    report = {"input": str(args.input), "duration_seconds": reference["metadata"]["duration_seconds"],
              "analysis_s": analysis_s, "analysis_peak_mib": analysis_peak / 1048576,
              "original_json_bytes": original_bytes, "rows": rows}
    output = json.dumps(report, indent=2)
    print(output)
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(output + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
