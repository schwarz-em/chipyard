# Iris SBUS NoC vs crossbar: on-chip copy bandwidth

Bare-metal benchmarks that measure on-chip copy bandwidth on two otherwise-identical Iris study configs
(`generators/chipyard/src/main/scala/config/IrisStudyConfigs.scala`):

| Config | SBUS | Tile ports |
|---|---|---|
| `IrisStudyNoCRTLConfig` | Iris's Constellation NoC (`IrisNoCParams`: 7-node bidirectional torus, A/C/D on 6 VCs × 5 flits, `BlockingVirtualSubnetworksRouting(…, 3, 2)`) | 16 B |
| `IrisStudyXbar16RTLConfig` | TileLink crossbar | 16 B |

The two differ only in the SBUS. Both have two Shuttle tiles, each with a 128 KiB TCM: hart 0's TCM0 at `0x7000_0000`, hart 1's TCM1 at
`0x7002_0000`. Both also have a Rocket tile, hart 2, carrying Saturn's DMA vector unit and the mempress copy engine, plus a 2-bank SBUS
scratchpad at `0x5_8000_0000`.

## Running

From a chipyard checkout with `env.sh` sourced:
```
tests/noc-bench/run.sh            # builds both VCS sims and all ELFs, runs everything; logs in tests/noc-bench/build/results/
make -C tests/noc-bench           # ELFs only
```

| ELF | What it measures | Output |
|---|---|---|
| `dma_compare` | Saturn vs mempress copies into TCM0 from DRAM (uncached alias) and from the scratchpad, at 4, 32 and 128 KiB | `DMA <engine> <src> <bytes> <cycles> <engine cycles> <B/cycle×100>` |
| `dma_paths` | 16 KiB mempress copies along each path: spad→tcm0, spad→tcm1, tcm0→spad, spad↔dram, dram→tcm0, spad→spad, dram→dram | `PATH <path> <bytes> <cycles> <B/cycle×100>` |
| `noc_probe-size_tcm0/1` | mempress spad→TCM copies from 32 B to 16 KiB. Fit `cycles = a + N / BW` to get fixed latency `a` and streaming rate `BW` | `SIZE <path> <bytes> <cycles>` |
| `noc_probe-sat_spad/tcm0/tcm1` | Saturn read-only (`vle`), write-only (`vse`) and copy streams, 16 KiB | `SAT <op> <path> <bytes> <cycles> <B/cycle×100>` |
| `noc_probe-wave` | one 16 KiB mempress spad→TCM0 copy (for a waveform run) | |

Hart 0 fills sources and checks every destination word, so each line also says PASS or FAIL.

## Results (VCS, fixed-latency SimDRAM)

16 KiB copies (`dma_paths`), B/cycle:

| Path | NoC | crossbar |
|---|---|---|
| spad → TCM0 | 5.2 | 15.0 |
| spad → TCM1 | 3.4 | 15.4 |
| TCM0 → spad | 5.5 | 15.4 |
| spad → spad | 3.5 | 20.5 |

Saturn DMA streams (`noc_probe-sat_*`), 16 KiB, B/cycle:

| Target | read only | write only | copy from spad |
|---|---|---|---|
| spad | 7.6 (25.1) | 5.2 (26.6) | 3.5 (15.5) |
| TCM0 | 7.6 (15.0) | 5.2 (15.4) | 5.2 (15.3) |
| TCM1 | 7.7 (15.0) | 5.7 (15.4) | 3.5 (15.3) |

NoC values, with the crossbar in parentheses. Saturn and mempress agree everywhere, so the copy engine isn't the limit. The rate depends on
the path, not on the copy size, and TCM1 is slower than TCM0 even though it's fewer hops away.

## Why

Constellation splits each TileLink message into packets: a message with data is a 2-flit packet, and one without is a single flit. On the
split A/C/D network, A is virtual subnetwork 2, and `BlockingVirtualSubnetworksRouting(…, 3, 2)` lets subnetwork k use only VCs ≥ 2k. That
leaves A two VCs, and dateline routing on the torus means each hop uses one of them. VC allocation is atomic: an output VC frees only when the
downstream router forwards the tail. So every request on a link shares one VC that carries one packet at a time.

In a waveform of one 16 KiB spad→TCM0 copy, the Put path holds its VC for 5 cycles per packet plus 1 to reallocate. That gives one 32-B Put
every 6 cycles, which is 5.3 B/cycle; the VC is busy 83% of cycles while link flit utilization is 33%. Gets (1 flit) cycle every ~4. When a
copy's Gets and Puts use the same links (spad→spad, spad→TCM1), they share that one VC: 32 / (6 + 3.5) ≈ 3.4 B/cycle. Read data (D) can spread
over more VCs and isn't the limit. Little's law rules out outstanding requests: 32 in flight over the ~70-cycle round trip would allow ~15
B/cycle.

Giving A more VCs (for example 12 VCs × 3 flits) raises writes only 1.6–1.8×. It also exposes a separate problem: Saturn's load reorder buffer
(`vlrobEntries = 4` vs `vlifqEntries = 32`) drops out-of-order responses and replays the loads, so more path diversity can make Saturn's
reads collapse unless that buffer grows.
