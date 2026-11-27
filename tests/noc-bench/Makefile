# Bare-metal copy-bandwidth benchmarks for the two-Shuttle Iris study configs
# (IrisStudyNoCRTLConfig, IrisStudyXbar16RTLConfig). See README.md.
RISCV_CC ?= riscv64-unknown-elf-gcc
BUILD    ?= build

CFLAGS := -O2 -std=gnu11 -Wall -march=rv64gcv -mabi=lp64d -mcmodel=medany -specs=htif.specs
# Rocket = hart 2, with the Saturn DMA vector unit and the mempress copy engine; two TCMs.
DEFS   := -DDMA_HART=2 -DHAVE_SATURN_DMA -DHAVE_MEMPRESS -DHAVE_TCM1

# noc_probe parts, each its own ELF so they can run as parallel simulations.
PROBES := size_tcm0 size_tcm1 sat_spad sat_tcm0 sat_tcm1

ELFS := $(BUILD)/dma_compare.riscv $(BUILD)/dma_paths.riscv \
        $(foreach p,$(PROBES),$(BUILD)/noc_probe-$(p).riscv) $(BUILD)/noc_probe-wave.riscv

.PHONY: all clean
all: $(ELFS)

$(BUILD)/%.riscv: %.c
	@mkdir -p $(BUILD)
	$(RISCV_CC) $(CFLAGS) $(DEFS) $< -o $@

$(BUILD)/noc_probe-wave.riscv: noc_probe.c
	@mkdir -p $(BUILD)
	$(RISCV_CC) $(CFLAGS) $(DEFS) -DWAVE $< -o $@

$(BUILD)/noc_probe-%.riscv: noc_probe.c
	@mkdir -p $(BUILD)
	$(RISCV_CC) $(CFLAGS) $(DEFS) -DPROBE_$* $< -o $@

clean:
	rm -rf $(BUILD)
