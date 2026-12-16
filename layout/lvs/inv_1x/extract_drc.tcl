addpath /home/xiaohi/Projects/sky130_dcdl/layout/mag
load inv_1x
select top cell
drc style drc(full)
drc check
drc catchup
set n_drc [drc list count total]
puts "=== FULL DRC ERRORS (inv_1x): $n_drc ==="
if {$n_drc > 0} {
    puts [drc listall why]
}
extract path .
extract all
ext2spice lvs
ext2spice -p . -o inv_1x_layout.spice
quit -noprompt
