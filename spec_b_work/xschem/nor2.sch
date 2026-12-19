v {xschem version=3.4.8RC file_version=1.3}
G {}
K {}
V {}
S {}
F {}
E {}
C {sky130_fd_pr/pfet_01v8.sym} 0 -120 0 0 {name=MP1
W=2.0
L=0.15
nf=2
mult=1
ad="expr('int((@nf + 1)/2) * @W / @nf * 0.29')"
pd="expr('2*int((@nf + 1)/2) * (@W / @nf + 0.29)')"
as="expr('int((@nf + 2)/2) * @W / @nf * 0.29')"
ps="expr('2*int((@nf + 2)/2) * (@W / @nf + 0.29)')"
nrd="expr('0.29 / @W ')" nrs="expr('0.29 / @W ')"
sa=0 sb=0 sd=0
model=pfet_01v8
spiceprefix=X
}
C {sky130_fd_pr/pfet_01v8.sym} 0 -40 0 0 {name=MP2
W=2.0
L=0.15
nf=2
mult=1
ad="expr('int((@nf + 1)/2) * @W / @nf * 0.29')"
pd="expr('2*int((@nf + 1)/2) * (@W / @nf + 0.29)')"
as="expr('int((@nf + 2)/2) * @W / @nf * 0.29')"
ps="expr('2*int((@nf + 2)/2) * (@W / @nf + 0.29)')"
nrd="expr('0.29 / @W ')" nrs="expr('0.29 / @W ')"
sa=0 sb=0 sd=0
model=pfet_01v8
spiceprefix=X
}
C {sky130_fd_pr/nfet_01v8.sym} -40 50 0 0 {name=MN1
W=0.5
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
spiceprefix=X
}
C {sky130_fd_pr/nfet_01v8.sym} 60 50 0 0 {name=MN2
W=0.5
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
spiceprefix=X
}
N 20 -150 60 -150 {lab=VDD}
N 20 -120 60 -120 {lab=VDD}
N 20 -40 60 -40 {lab=VDD}
N 60 -150 60 -40 {lab=VDD}
C {iopin.sym} 60 -150 0 0 {name=p_vdd lab=VDD}
N 20 -90 20 -70 {lab=P_MID}
N -20 20 120 20 {lab=Y}
N 20 -10 20 20 {lab=Y}
C {opin.sym} 120 20 0 0 {name=p_y lab=Y}
N -20 80 100 80 {lab=VSS}
N -20 50 -20 80 {lab=VSS}
N 80 50 100 50 {lab=VSS}
N 100 50 100 80 {lab=VSS}
C {iopin.sym} 100 80 0 0 {name=p_vss lab=VSS}
C {lab_pin.sym} -20 -120 0 0 {name=p_a1 sig_type=std_logic lab=A}
C {lab_pin.sym} -60 50 0 0 {name=p_a2 sig_type=std_logic lab=A}
C {lab_pin.sym} -20 -40 0 0 {name=p_b1 sig_type=std_logic lab=B}
C {lab_pin.sym} 40 50 0 0 {name=p_b2 sig_type=std_logic lab=B}
C {ipin.sym} -120 -120 0 0 {name=p_a lab=A}
C {ipin.sym} -120 -40 0 0 {name=p_b lab=B}
