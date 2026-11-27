"""Benchmark analysis and JSON size for a local audio file."""

import argparse
import tempfile
import time
import tracemalloc
from pathlib import Path

from audio_analysis import AnalysisConfig, AudioAnalyzer


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("input", type=Path)
    parser.add_argument("--full-spectrum", action="store_true")
    args = parser.parse_args()
    tracemalloc.start()
    start = time.perf_counter()
    result = AudioAnalyzer(AnalysisConfig(full_spectrum=args.full_spectrum)).analyze(args.input)
    elapsed = time.perf_counter() - start
    _, peak = tracemalloc.get_traced_memory()
    with tempfile.TemporaryDirectory() as directory:
        output = Path(directory) / "features.json"
        result.save_json(output)
        sidecar = output.with_suffix(".spectrum.npz")
        print(f"duration_s={result.document['metadata']['duration_seconds']:.3f}")
        print(f"analysis_s={elapsed:.3f}")
        print(f"python_peak_mib={peak / 1048576:.1f}")
        print(f"json_bytes={output.stat().st_size}")
        if sidecar.exists():
            print(f"npz_bytes={sidecar.stat().st_size}")


if __name__ == "__main__":
    main()
