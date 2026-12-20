"""Shared size presets and full-GPU VRAM estimates for the GUI and CLI."""

BIT_CONFIGS = (4, 8, 16)
OVERHEAD_FACTOR = 1.15

# Common size classes and published model counts. Model sources are in README.MD.
MODEL_SIZES = (
    6, 8, 9, 10, 11, 12, 13, 14, 16, 20, 20.91, 22, 24, 25, 26, 26.4, 27, 28,
    30, 31, 32, 33, 34, 35, 36, 40, 47, 48, 49, 50, 56, 57, 60, 65, 70, 72,
    80, 90, 109, 110, 116.83, 118, 120, 122, 123, 124, 125, 127, 141, 176,
    177, 180, 225, 230, 235, 236, 284, 295, 309, 320, 397,
)


def estimate_vram_gib(params_in_billions, bits):
    weights_gib = params_in_billions * 1e9 * bits / (8 * 1024**3)
    # Preserve the rounding used by the original calculator.
    return round(round(weights_gib, 2) * OVERHEAD_FACTOR, 2)


def iter_vram_estimates():
    for size in MODEL_SIZES:
        yield f"{size:g}B", tuple(estimate_vram_gib(size, bits) for bits in BIT_CONFIGS)
