import argparse
import logging
import sys
import time
from pathlib import Path

from . import AnalysisConfig, AudioAnalyzer
from .exceptions import AudioAnalysisError


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Analyze audio into reusable visualizer features")
    parser.add_argument("input", type=Path)
    parser.add_argument("-o", "--output", type=Path, required=True)
    for flag, kind, default in (
        ("fps", float, 60), ("bands", int, 32), ("sample-rate", int, 44100),
        ("fft-size", int, 4096), ("hop-length", int, 512),
        ("min-frequency", float, 20), ("max-frequency", float, 20000),
        ("bass-min", float, 20), ("bass-max", float, 250),
        ("db-floor", float, -80), ("pulse-decay-ms", float, 150),
    ):
        parser.add_argument("--" + flag, type=kind, default=default)
    parser.add_argument("--full-spectrum", action="store_true")
    parser.add_argument("--full-spectrum-format", choices=("npz", "json"), default="npz")
    parser.add_argument("--storage-format", choices=("json", "compact", "gzip", "hybrid"), default="json")
    parser.add_argument("--precision", type=int, default=None,
                        help="Normalized feature decimal places (default: 6 for JSON/GZIP, 4 for compact)")
    parser.add_argument("--dtype", choices=("float32", "float16"), default="float32",
                        help="Hybrid NPZ normalized feature dtype")
    parser.add_argument("--pretty", action="store_true")
    parser.add_argument("--overwrite", action="store_true")
    parser.add_argument("--verbose", action="store_true")
    args = parser.parse_args(argv)
    logging.basicConfig(level=logging.DEBUG if args.verbose else logging.INFO, format="%(levelname)s: %(message)s")
    try:
        config = AnalysisConfig(sample_rate=args.sample_rate, feature_fps=args.fps,
            fft_size=args.fft_size, hop_length=args.hop_length, spectrum_bands=args.bands,
            min_frequency=args.min_frequency, max_frequency=args.max_frequency,
            bass_min=args.bass_min, bass_max=args.bass_max, db_floor=args.db_floor,
            pulse_decay_ms=args.pulse_decay_ms, full_spectrum=args.full_spectrum,
            full_spectrum_format=args.full_spectrum_format)
        start = time.perf_counter()
        logging.getLogger(__name__).info("Analyzing %s", args.input)
        result = AudioAnalyzer(config).analyze(args.input)
        result.save(args.output, storage_format=args.storage_format, precision=args.precision,
                    dtype=args.dtype, overwrite=args.overwrite, pretty=args.pretty)
        logging.getLogger(__name__).info("Wrote %s (%d frames) in %.2f s", args.output,
                     result.document["metadata"]["frame_count"], time.perf_counter() - start)
        return 0
    except (AudioAnalysisError, OSError, ValueError) as exc:
        logging.getLogger(__name__).error("%s", exc)
        return 2
    except ImportError as exc:
        logging.getLogger(__name__).error(
            "Audio dependency could not load: %s. If Windows Application Control blocked a DLL, "
            "allow the installed Python package in your security policy or reinstall the "
            "audio-analysis dependencies from an approved source.", exc
        )
        return 3


if __name__ == "__main__":
    sys.exit(main())
