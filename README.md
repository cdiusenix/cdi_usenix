# CDI Artifact Release

**Paper:** "99% Accurate and Blind: Fundamental Limits of Intrusion Detectability in Centralized Automotive Electrical/Electronic Architectures"
**Venue:** USENIX Security 2026
**Repository:** anonymous artifact release for the USENIX Security 2026 submission

This repository holds the artifacts needed to reproduce the CDI capacity measurements and the hardware phase-transition result in the paper. Cross-references below point to the figures, tables, and theorems of the submitted version.

---

## What is included

| File | Description |
|---|---|
| `firmware/core1_ids.c` | FreeRTOS IDS task (Core 1): fixed-point Miller-Madow entropy estimator, CDI scalar, detection rules, UART log output |
| `firmware/sja1105_spi.c` | SJA1105Q SPI driver (Core 0): DSPI init, register read/write, VLAN config, mirror configure. `sja1105_disable_mirror()` is stubbed (see the Ethical Considerations appendix) |
| `python/cdi_compute.py` | Python implementation of Theorem 5.4 (Equation 13): CDI capacity computation for all 11 surveyed systems |
| `python/plot_phase_transition.py` | Reproduces Figure 5 (capacity bounds across 11 systems) and Figure 7 (the CDI/H(V) vs TPR phase transition, Experiment 1) |
| `data/can_log.asc` | PEAK PCAN-USB ground-truth CAN log showing IDS alert count = 0 during the impact-stage injection after lateral movement |

## What is NOT included (withheld)

Per the Ethical Considerations appendix of the paper, three components that together would form a functional exploit chain are withheld:

- The complete Scapy LWIP overflow payload (execution stage)
- The SPI byte sequence for the mirror-disable primitive (lateral movement), stubbed in `sja1105_spi.c`
- The FlexCAN MB0 register write sequence (impact stage)

Full release follows 90 days after paper acceptance.

---

## Reproducing CDI capacity measurements

### Requirements
```
pip install matplotlib numpy
```

### Run the CDI audit (Table 3)
```bash
python python/cdi_compute.py
```
Expected output: the 11-system audit table with C_CDI best and worst per system, against the H(V) = 11.3 bit narrative entropy. Reliable detection needs C_CDI >= H(V) - 1, about 10.3 bits; no audited system clears it.

### Generate the capacity-bounds plot (Figure 5)
```bash
python python/plot_phase_transition.py
# Saves: fig_cdi_bounds.pdf, fig_phase_transition.pdf, fig_cdimap.pdf
```

### Reproduce a specific system (for example VoltageIDS at all narrative steps)
```bash
python python/cdi_compute.py --system VoltageIDS
```

### Parse a hardware UART log
```bash
python python/cdi_compute.py --uart <uart_capture.txt>
```
The UART log format is produced by `firmware/core1_ids.c` over the MPC5748G debug UART (115200 8N1).

---

## Verifying the phase-transition result (Experiment 1, Figure 7)

The hardcoded `EXP1_DATA` in `plot_phase_transition.py` reproduces the five operating points from the proof-of-concept results (Section 8.3): CDI/H(V) = 1.50, 1.20, 1.00, 0.80, 0.50 against measured TPR.

To supply your own measurements:
```bash
python python/plot_phase_transition.py --exp1 my_data.csv
```
CSV format: `cdi_ratio,tpr[,fnr,sd]` (header row required).

---

## Firmware build notes

The firmware targets NXP S32 Design Studio 3.5 (Eclipse-based IDE) with the `powerpc-eabivle-gcc` cross-compiler from the S32DS Power Architecture toolchain.

Key build flags (from `Makefile`):
```
-mcpu=e200z4 -mvle -mhard-float -O2 -fno-common
```

The IDS task runs on Core 1 (e200z2, 80 MHz). The gateway and SPI driver run on Core 0 (e200z4, 160 MHz). Shared memory is at `0x40000000` (SRAM_0).

To build (requires S32DS installed):
```bash
make all
```

To flash via OpenSDA or P&E Micro JTAG:
```bash
make flash
```

---

## Hardware setup

- NXP MPC5748G DEVKIT (order code: DEVKIT-MPC5748G)
- NXP SJA1105Q-EVB (order code: SJA1105Q-EVB)
- Ethernet cable: SJA1105Q Port 0 to attacker laptop (Scapy)
- Ethernet cable: SJA1105Q Port 4 to MPC5748G RGMII
- Ethernet cable: SJA1105Q Port 1 to MPC5748G Core 1 IDS port
- SPI: MPC5748G DSPI_0 (PA13 CS) to SJA1105Q SPI slave
- PEAK PCAN-USB Pro: MPC5748G FlexCAN_0 to USB (ground-truth logging)
- USB-UART: MPC5748G LPUART_0 to host PC (UART log capture)

The testbed block diagram is Figure 6 of the paper; the bench photograph is Figure 8 (Appendix C).

---

## Correspondence to paper claims

| Paper claim | Artifact | How to verify |
|---|---|---|
| Theorem 5.4: C_CDI formula (Eq. 13) | `cdi_compute.py:cdi_capacity()` | Run `cdi_compute.py`; check printed values against the audit table (Table 3) and the parameter tables (Appendix B) |
| H(V) = 11.3 bits | `cdi_compute.py:H_V` | Inspect source; derivation in the attacker model (Section 4.2) |
| Capacity bounds (Figure 5) | `plot_phase_transition.py:plot_capacity_bounds()` | `python plot_phase_transition.py` produces `fig_cdi_bounds.pdf` |
| Phase transition (Figure 7, Experiment 1) | `plot_phase_transition.py:EXP1_DATA` | `python plot_phase_transition.py` produces `fig_phase_transition.pdf` |
| IDS blind after lateral movement | `data/can_log.asc` | Open in PCAN-View or run `python cdi_compute.py --uart` |
| Miller-Madow estimator | `firmware/core1_ids.c:calc_entropy()` | Cross-check with `cdi_compute.py:miller_madow()` |
| C_CDI drops to 0 after lateral movement | `firmware/core1_ids.c:calc_ccdi()` | Inspect: returns 0 when `SHM_MIRROR == 0` |

---

## License

Firmware and Python scripts: MIT License (see below).
CAN log data: CC0 (public domain dedication).

The withheld exploit components are not licensed for release at this time.

```
MIT License

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software to deal in the Software without restriction, including without
limitation the rights to use, copy, modify, merge, publish, distribute,
sublicense, and/or sell copies of the Software, and to permit persons to whom
the Software is furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND.
```
