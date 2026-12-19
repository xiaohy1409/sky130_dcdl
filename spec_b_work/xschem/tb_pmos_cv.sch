v {xschem version=3.4.8RC file_version=1.3}
G {}
K {}
V {}
S {}
F {}
E {}
N 100 0 180 0 {lab=Vcap}
N 220 -30 220 30 {lab=VDD}
N 100 160 180 160 {lab=Vcap_n}
N 220 130 220 190 {lab=0}
C {sky130_fd_pr/pfet_01v8.sym} 200 0 0 0 {name=MCAP_P
W=0.96
L=0.15
nf=1
mult=1
ad="expr('int((@nf + 1)/2) * @W / @nf * 0.29')"
pd="expr('2*int((@nf + 1)/2) * (@W / @nf + 0.29)')"
as="expr('int((@nf + 2)/2) * @W / @nf * 0.29')"
ps="expr('2*int((@nf + 2)/2) * (@W / @nf + 0.29)')"
nrd="expr('0.29 / @W ')" nrs="expr('0.29 / @W ')"
sa=0 sb=0 sd=0
model=pfet_01v8
spiceprefix=X}
C {lab_pin.sym} 100 0 0 0 {name=p_vcap sig_type=std_logic lab=Vcap}
C {lab_pin.sym} 220 -30 0 0 {name=p_vdd_cap sig_type=std_logic lab=VDD}
C {vsource.sym} 0 30 0 0 {name=VCAP value="DC 0.9 AC 1" savecurrent=false}
C {lab_pin.sym} 0 0 0 0 {name=p_vcap_src sig_type=std_logic lab=Vcap}
C {gnd.sym} 0 60 0 0 {name=g_vcap lab=0}
C {vsource.sym} -140 30 0 0 {name=VDD value=1.8 savecurrent=false}
C {lab_pin.sym} -140 0 0 0 {name=p_vdd_src sig_type=std_logic lab=VDD}
C {gnd.sym} -140 60 0 0 {name=g_vdd lab=0}
C {sky130_fd_pr/nfet_01v8.sym} 200 160 0 0 {name=MCAP_N
W=0.96
L=0.15
nf=1
mult=1
ad="expr('int((@nf + 1)/2) * @W / @nf * 0.29')"
pd="expr('2*int((@nf + 1)/2) * (@W / @nf + 0.29)')"
as="expr('int((@nf + 2)/2) * @W / @nf * 0.29')"
ps="expr('2*int((@nf + 2)/2) * (@W / @nf + 0.29)')"
nrd="expr('0.29 / @W ')" nrs="expr('0.29 / @W ')"
sa=0 sb=0 sd=0
model=nfet_01v8
spiceprefix=X}
C {lab_pin.sym} 100 160 0 0 {name=p_vcapn sig_type=std_logic lab=Vcap_n}
C {gnd.sym} 220 190 0 0 {name=g_mcapn lab=0}
C {vsource.sym} 0 190 0 0 {name=VCAP_N value="DC 0.9 AC 1" savecurrent=false}
C {lab_pin.sym} 0 160 0 0 {name=p_vcapn_src sig_type=std_logic lab=Vcap_n}
C {gnd.sym} 0 220 0 0 {name=g_vcapn lab=0}
C {code.sym} -140 280 0 0 {
name=TT_MODELS
only_toplevel=true
format="tcleval( @value )"
value="
.lib $::SKYWATER_MODELS/sky130.lib.spice tt
"
spice_ignore=false
}
C {code_shown.sym} 40 280 0 0 {name=SIM_SCRIPT only_toplevel=true value="
.temp 27
.control
setplot new
set cvplot = $curplot
let vcap_v    = vector(91) * 0
let c_pmos_ff = vector(91) * 0
let c_nmos_ff = vector(91) * 0

let idx = 0
while idx < 91
  let vg = idx * 0.02
  set vgs = $&vg
  alter @vcap[dc]   = $vgs
  alter @vcap_n[dc] = $vgs
  ac lin 1 1e9 1e9
  let cp_val = -imag(i(vcap))   / (2 * 3.14159265358979 * 1e9) * 1e15
  let cn_val = -imag(i(vcap_n)) / (2 * 3.14159265358979 * 1e9) * 1e15
  set cps = $&cp_val
  set cns = $&cn_val
  destroy $curplot
  setplot $cvplot
  let vcap_v[idx]    = $vgs
  let c_pmos_ff[idx] = $cps
  let c_nmos_ff[idx] = $cns
  let idx = idx + 1
end

setplot $cvplot
setscale vcap_v
write ../results/pmos_cv.raw c_pmos_ff c_nmos_ff
echo Done_PMOS_CV_raw
.endc
"}
