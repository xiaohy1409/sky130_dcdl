set _pex_dir [file dirname [file normalize [info script]]]
addpath [file normalize "${_pex_dir}/../mag"]
load dcdl_7bit_specB
flatten dcdl_7bit_specB_flat
load dcdl_7bit_specB_flat
select top cell
extract path .
extract do local
extract all

# 1. Flattened PEX-C (avoid `ext2spice lvs`, which corrupts substrate cap lumping in Magic 8.3)
ext2spice format ngspice
ext2spice cthresh 0.01
ext2spice rthresh infinite
ext2spice extresist off
ext2spice scale off
ext2spice subcircuit top on
ext2spice global off
ext2spice -p . -o dcdl_7bit_specB_pex_c.spice
puts "=== PEX-C EXTRACTED ==="

# 2. Flattened PEX-RC (use `extract no coupling` before `extresist` to avoid Magic 8.3
#    double-counting coupling capacitance into both ground rnodes and coupling caps)
extract no coupling
extract all
ext2sim labels on
ext2sim -p .
# extract ALL nets (default skips nets below delay/resistance thresholds -> IN/STG1/MID1/OUT were ideal)
extresist threshold 0
extresist minresist 0
extresist mindelay 0
extresist all
ext2spice format ngspice
ext2spice cthresh 0.01
ext2spice rthresh 0
ext2spice extresist on
ext2spice scale off
ext2spice subcircuit top on
ext2spice global off
ext2spice -p . -o dcdl_7bit_specB_pex_rc.spice
puts "=== PEX-RC EXTRACTED ==="
quit -noprompt
