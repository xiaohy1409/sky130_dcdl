addpath /home/xiaohi/Projects/sky130_dcdl/layout/mag
load cap_bank_8x
select top cell
drc style drc(full)
drc check
drc catchup
set n_drc [drc list count total]
puts "=== FULL DRC ERRORS (cap_bank_8x): $n_drc ==="
if {$n_drc > 0} {
    puts [drc listall why]
}
extract path .
extract all
ext2spice lvs
ext2spice -p . -o cap_bank_8x_layout.spice
quit -noprompt
