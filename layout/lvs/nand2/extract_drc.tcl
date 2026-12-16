addpath /home/xiaohi/Projects/sky130_dcdl/layout/mag
load nand2
select top cell
drc style drc(full)
drc check
drc catchup
set n_drc [drc list count total]
puts "=== FULL DRC ERRORS (nand2): $n_drc ==="
if {$n_drc > 0} {
    puts [drc listall why]
}
extract path .
extract all
ext2spice lvs
ext2spice -p . -o nand2_layout.spice
quit -noprompt
