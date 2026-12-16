addpath /home/xiaohi/Projects/sky130_dcdl/layout/mag
load decoder_4to15
select top cell
drc style drc(full)
drc check
drc catchup
set n_drc [drc list count total]
puts "=== FULL DRC ERRORS (decoder_4to15): $n_drc ==="
if {$n_drc > 0} {
    puts [drc listall why]
}
extract path .
extract all
ext2spice lvs
ext2spice -p . -o decoder_4to15_layout.spice
quit -noprompt
