# UCIe link model vs RTL: where the concurrent-traffic error comes from (2026-11-19, as3)

Follow-up to `/nscratch/schwarzem/move-as3/ucie-link-model/UCIE_LINK_MODEL_RESULTS.md`.
Tree: this worktree (`chipyard-ucie-align`, chipyard c19612f0, ucie ac77ccf). VCS, 1 GHz, 16 GT/s.
RTL = `DualUcieSaturn1GHzConfig`; model = `DualUcieNoPhyModelQueueSaturn1GHzConfig`.
Run logs: `align-logs/runs/<tag>/{log,err}`. Mean cycles per 4 KiB copy.

## Result
The -4.4% / -5.9% concurrent-copy gap is not a link-model error. It comes from `tests/ucie-dma.c`
putting SRC (`0x8801_0000`), DST (`0x8802_0000`), the flags (`0x8800_0000`) and the program text
(`0x8000_0000`) in the same L2 sets (1024 sets x 64 B: set index = address bits 15:6; the 4 KiB
buffers and the first 4 KiB of text all use sets 0x00-0x3F). Two effects follow, traced per copy
in the GCC 16 RTL run (`r5-g16-rtl`, L2 handshake log; chiptop0 = chip 1, chiptop1 = chip 2):

1. Eviction chains in chip 1's L2. The SiFive inclusive cache takes its victim way from an LFSR
   (`Directory.scala:115`), also when the set has free ways, and the LFSR steps per directory
   read, so a one-cycle timing change gives a different chain.
   - Evicted: 5 SRC + 9 text blocks in the first load copy (line 132); 5 DST + 1 SRC blocks in
     `check` + the `report` printfs (lines 134-136).
   - Refetched in the first concurrent copy (lines 141 / 119): SRC `0x8801_0300 _0380 _04C0 _0700
     _0880 _0E80`, DST `0x8802_0300 _0440 _05C0 _0700 _0900 _0B80 _0EC0`; two SRC refills evicted
     the DST block of the same set again (`_0300`, `_0700`), plus 4 text blocks.
   - Model run: 4 SRC refills, no evictions. Cost: chip 2 copy 1 3602 (RTL) vs 3298 (model).
2. Same-set contention in chip 2's L2 in concurrent copies 2 and 3 (no misses). SRC offset X and
   DST offset X share a set and the L2 serialises requests per set. On the RTL, chip 2's local
   SRC reads and chip 1's incoming writes sat on the same set for both copies; on the model the
   writes trail the reads by about 8 sets. Chip 2 L2 latency in copy 3: puts 25.7 / gets 22.0
   cycles (RTL) vs 8.6 / 16.9 (model). The alignment is a consequence of (1): chip 2 starts its
   third copy 450 cycles after chip 1 on the RTL, 247 on the model.
   Chip 1 copies 2/3: 3280 / 3535 (RTL) vs 3181 / 3188 (model).

Tools: `align-l2.py` (events), `align-l2-lat.py` (L2 latency per window), `align-l2-phase.py`
(get/put set overlap over time). The L2 logging is `align-l2-monitor-debug.patch` (not applied).

## Numbers
| Binary / layout | Test | RTL | Model+queue | Error | tags |
|---|---|---|---|---|---|
| GCC 16, original | both chips, chip 1 / 2 | 3427.66 / 3409.66 | 3275.66 / 3210.00 | -4.43% / -5.86% | r4-g16-* (= paper table) |
| GCC 13, original | both chips, chip 1 / 2 | 3285.00 / 3222.66 | 3277.66 / 3270.33 | -0.22% / +1.48% | r3-base-* |
| GCC 16, unshared sets | store copy | 3289.33 | 3288.33 | -0.03% | r6-g16-na-* |
| GCC 16, unshared sets | load copy | 3093.00 | 3088.33 | -0.15% | |
| GCC 16, unshared sets | both chips, chip 1 / 2 | 3229.67 / 3217.67 | 3236.33 / 3224.67 | +0.21% / +0.22% | |
| GCC 16, unshared sets, 6 copies | both chips, chip 1 / 2 | 3347.0 / 3324.2 | 3339.5 / 3316.0 | -0.22% / -0.25% | r6-g16-na6-* |
| GCC 16, original, 6 copies | both chips, chip 1 / 2 | 3444.7 / 3423.8 | 3414.2 / 3437.3 | -0.89% / +0.39% | r6-g16-al6-* |

"Unshared sets" = `tests/ucie-dma-sweep.c` with `-DFLAG_OFF=0xF000 -DSRC_OFF=0x1D000 -DDST_OFF=0x2E000`.
Warm one-way copies (2nd/3rd): RTL 3023-3030, model+queue 3000-3009 (-0.5..-0.7%).

## Model tweak tried: RX crossing with linkLatency 82
`DualUcieNoPhyModelQueueRx82Saturn1GHzConfig` (`noPhyRxClockRatio = 0.8`, `linkLatency = 82`), tags r7-*.
Unshared sets: warm store 3021/3022 (RTL 3024/3023), warm load 3021/3022 (RTL 3030/3024);
3-copy means: store +0.40%, load +0.19%, both chips +0.69% / +0.49%; 6-copy both chips -0.24% / -0.30%.
It removes the warm one-way bias; concurrent copies stay within +-0.7% either way.

## Reproduce
`source env-align.sh`; `align-mkbin.sh` (test variants; `ALIGN_GCC16=1` for the paper's toolchain),
`align-run.sh` (one sim; needs the `+chip_id` plusargs it passes), `align-queue.sh` (<= 8 at once),
`align-req.py` / `align-soc.py` / `align-l2.py` (trace analysis). L2 logging used for the diagnosis:
`align-logs/l2-monitor-debug.patch` (reverted in the tree; the built simv binaries still contain it).
