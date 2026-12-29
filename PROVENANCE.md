# Provenance and scope

Lana Pad contributors prepared this standalone Python implementation from the project's own input processing experiments. The earlier integrated build was 0.1.0-alpha.4. This repository starts with a separate history and newly written examples and tests.

## Pen strokes

The integrated implementation paired independent position and pressure measurements. It used the lower of two positive pressure levels and allowed extra time for delayed reports only inside an established stroke with consistent motion.

The offline version takes two ordered sequences from a common clock. The caller supplies the timing and distance bounds. It uses exact timestamps and a single step limit. It omits live queues, sampling uncertainty, expiry timers, pen identification and device-specific event handling. It generates no replacement positions.

## Contact regions

The project used eight-neighbour connected components, strength-weighted centres and conservative associations by proximity and overlap. The standalone version takes any rectangular grid of baseline-corrected strengths. It expresses coordinates in cells and uses a caller-selected threshold and matching radius.

This version fixes identical multi-cell regions before matching the remaining ones. A second intersection with another multi-cell region blocks an ambiguous assignment. The matcher returns indices for one pair of frames. It omits calibration, noise modelling, contact confirmation, division of overlapping peaks and long-lived tracking.

## Evidence and limits

All test grids, times, positions and pressure levels are constructed for this repository. No captured samples, screen images, vendor binaries, hardware profiles, transport decoders or system integration code are included. Results from the integrated tablet build cannot establish the accuracy of this standalone implementation. It has only been checked on synthetic inputs.

The code uses the Python standard library. No software licence is granted by this document.
