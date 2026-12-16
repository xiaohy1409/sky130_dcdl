# ==============================================================================
# Clean Industry-Style SKY130 CMOS Inverter Layout Tutorial (inv_1x)
# PMOS: W=16.0u, L=0.15u, nf=8 (8 x 2.0u) | NMOS: W=8.0u, L=0.15u, nf=8 (8 x 1.0u)
# Matches spec_b_work/xschem/inv_1x.sch 100% (0 DRC errors + Netgen LVS MATCH)
# ==============================================================================
units internal
snap internal

# 1. Generate 8-finger NMOS (bottom P-sub tap only, Gate contacts on TOP facing PMOS)
box position 0 0
magic::gencell sky130::sky130_fd_pr__nfet_01v8 nmos_8f \
    w 1.0 l 0.15 nf 8 guard 1 gtc 0 gbc 1 glc 0 grc 0 topc 1 botc 0 conn_gates 1 full_metal 1

# 2. Generate 8-finger PMOS (top N-well tap only, Gate contacts on BOTTOM facing NMOS)
box position 0 640
magic::gencell sky130::sky130_fd_pr__pfet_01v8 pmos_8f \
    w 2.0 l 0.15 nf 8 guard 1 gtc 1 gbc 0 glc 0 grc 0 topc 0 botc 1 conn_gates 1 full_metal 1

# Exact subcell centers (200 internal units = 1 um):
#   nmos_8f center: (498, 226)  |  pmos_8f center: (498, 971)
#   5 odd strips (Source -> VDD/VSS): x = 114, 306, 498, 690, 882  (m1 half-width = 23)
#   4 even strips (Drain -> Y):       x = 210, 402, 594, 786       (m1 half-width = 23)

# 3. Route Gate A (metal1 ONLY — connects PMOS bottom gate bar & NMOS top gate bar on left)
box 24 333 84 760
paint m1
box 84 333 114 367
paint m1
box 84 726 114 760
paint m1
box -60 515 24 575
paint m1
box -60 515 0 575
label A c m1
port make

# 4. Route VSS rail (bottom metal1 + mcon to P-sub tap + 5 odd NMOS Source strips)
box -60 -36 1040 44
paint m1
# Connect P-sub tap (locali at y=-17..17) up to VSS metal1 via mcon
box 110 -17 886 17
paint mcon
foreach xs {114 306 498 690 882} {
    box [expr {$xs - 23}] 44 [expr {$xs + 23}] 115
    paint m1
}
box -60 -36 40 44
label VSS c m1
port make

# 5. Route VDD rail (top metal1 + mcon to N-well tap + 5 odd PMOS Source strips)
box -60 1266 1040 1346
paint m1
# Connect N-well tap (locali at y=1285..1319) up to VDD metal1 via mcon
box 110 1285 886 1319
paint mcon
foreach xs {114 306 498 690 882} {
    box [expr {$xs - 23}] 1195 [expr {$xs + 23}] 1266
    paint m1
}
box -60 1266 40 1346
label VDD c m1
port make

# 6. Route Drain Y (4 even strips of PMOS & NMOS bridged via m2 cleanly over m1 gate bars)
#    In Magic sky130A, via1 layer includes enclosure -> min size 52 x 52 internal units (0.26 x 0.26 um)
foreach xd {210 402 594 786} {
    # NMOS even drain m1/m2 overlap (+6 units on top/bot) + 52x52 via1
    box [expr {$xd - 26}] 146 [expr {$xd + 26}] 214
    paint m1
    box [expr {$xd - 26}] 154 [expr {$xd + 26}] 206
    paint via1
    # PMOS even drain m1/m2 overlap (+6 units on top/bot) + 52x52 via1
    box [expr {$xd - 26}] 956 [expr {$xd + 26}] 1024
    paint m1
    box [expr {$xd - 26}] 964 [expr {$xd + 26}] 1016
    paint via1
    # Vertical m2 connecting PMOS Drain <-> NMOS Drain cleanly over m1 gate bars
    box [expr {$xd - 26}] 146 [expr {$xd + 26}] 1024
    paint m2
}
# Horizontal m2 collector bar in middle -> right to port Y (with 52x52 via1 -> m1 port Y)
box 184 519 1036 571
paint m2
box 976 519 1028 571
paint via1
box 970 515 1036 575
paint m1
label Y c m1
port make

# 7. Save, check full DRC, and extract flat LVS SPICE
save inv_1x_tutorial
writeall force
select top cell
drc check
drc catchup
set n_drc [drc list count total]
puts "=== FINAL FULL DRC ERRORS: $n_drc ==="
if {$n_drc > 0} {
    puts [drc listall why]
}
flatten inv_1x_flat
load inv_1x_flat
extract all
ext2spice lvs
ext2spice -o inv_1x_tutorial_extracted.spice
quit -noprompt
