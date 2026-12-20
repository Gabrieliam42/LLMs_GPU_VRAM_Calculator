# Script Developer: Gabriel Mihai Sandu
# GitHub Profile: https://github.com/Gabrieliam42

import argparse

import pandas as pd

from vram_estimates import BIT_CONFIGS, iter_vram_estimates


def main():
    parser = argparse.ArgumentParser(description="Show estimated VRAM for LLM sizes.")
    parser.parse_args()
    columns = ["Model Size", *(f"{bits}-bit VRAM (GiB)" for bits in BIT_CONFIGS)]
    rows = [(size, *estimates) for size, estimates in iter_vram_estimates()]
    print(pd.DataFrame(rows, columns=columns).to_string(index=False))

    try:
        input("\nPress Enter to exit...")
    except EOFError:
        pass


if __name__ == "__main__":
    main()
