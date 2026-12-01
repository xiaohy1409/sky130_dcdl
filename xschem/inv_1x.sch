v {xschem version=3.4.8RC file_version=1.3}
G {}
K {}
V {}
S {}
F {}
E {}
C {sky130_fd_pr/pfet_01v8.sym} 0 -40 0 0 {name=MP1
W=16.0
L=0.15
nf=16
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
C {sky130_fd_pr/nfet_01v8.sym} 0 40 0 0 {name=MN1
W=8.0
L=0.15
nf=8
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
N -20 -40 -20 40 {lab=A}
N -60 0 -20 0 {lab=A}
C {ipin.sym} -60 0 0 0 {name=p_a lab=A}
N 20 -10 20 10 {lab=Y}
N 20 0 60 0 {lab=Y}
C {opin.sym} 60 0 0 0 {name=p_y lab=Y}
N 20 -70 50 -70 {lab=VDD}
N 20 -40 50 -40 {lab=VDD}
N 50 -70 50 -40 {lab=VDD}
C {iopin.sym} 50 -70 0 0 {name=p_vdd lab=VDD}
N 20 70 50 70 {lab=VSS}
N 20 40 50 40 {lab=VSS}
N 50 40 50 70 {lab=VSS}
C {iopin.sym} 50 70 0 0 {name=p_vss lab=VSS}
