v {xschem version=3.4.8RC file_version=1.3}
G {}
K {}
V {}
S {}
F {}
E {}
N 80 -50 80 50 {lab=IN}
N 40 0 80 0 {lab=IN}
N 120 -20 120 20 {lab=MID0}
N 120 0 180 0 {lab=MID0}
N 120 -80 150 -80 {lab=VDD}
N 120 -50 150 -50 {lab=VDD}
N 150 -80 150 -50 {lab=VDD}
N 120 80 150 80 {lab=VSS}
N 120 50 150 50 {lab=VSS}
N 150 50 150 80 {lab=VSS}
N 380 -50 380 50 {lab=MID0}
N 340 0 380 0 {lab=MID0}
N 420 -20 420 20 {lab=STG1}
N 420 0 480 0 {lab=STG1}
N 420 -80 450 -80 {lab=VDD}
N 420 -50 450 -50 {lab=VDD}
N 450 -80 450 -50 {lab=VDD}
N 420 80 450 80 {lab=VSS}
N 420 50 450 50 {lab=VSS}
N 450 50 450 80 {lab=VSS}
N 680 -50 680 50 {lab=STG1}
N 640 0 680 0 {lab=STG1}
N 720 -20 720 20 {lab=MID1}
N 720 0 780 0 {lab=MID1}
N 720 -80 750 -80 {lab=VDD}
N 720 -50 750 -50 {lab=VDD}
N 750 -80 750 -50 {lab=VDD}
N 720 80 750 80 {lab=VSS}
N 720 50 750 50 {lab=VSS}
N 750 50 750 80 {lab=VSS}
N 980 -50 980 50 {lab=MID1}
N 940 0 980 0 {lab=MID1}
N 1020 -20 1020 20 {lab=OUT}
N 1020 0 1080 0 {lab=OUT}
N 1020 -80 1050 -80 {lab=VDD}
N 1020 -50 1050 -50 {lab=VDD}
N 1050 -80 1050 -50 {lab=VDD}
N 1020 80 1050 80 {lab=VSS}
N 1020 50 1050 50 {lab=VSS}
N 1050 50 1050 80 {lab=VSS}
N 180 0 340 0 {lab=MID0}
N 480 0 640 0 {lab=STG1}
N 780 0 940 0 {lab=MID1}
N -360 -160 -260 -160 {lab=#net1}
N -350 -40 -260 -40 {lab=#net2}
N -330 90 -250 90 {lab=#net3}
C {sky130_fd_pr/pfet_01v8.sym} 100 -50 0 0 {name=MP_DRV0
W=50.0
L=0.15
nf=50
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
C {sky130_fd_pr/nfet_01v8.sym} 100 50 0 0 {name=MN_DRV0
W=20.0
L=0.15
nf=20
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
C {lab_pin.sym} 150 -80 1 0 {name=pvdd_DRV0 sig_type=std_logic lab=VDD}
C {lab_pin.sym} 150 80 3 0 {name=pvss_DRV0 sig_type=std_logic lab=VSS}
C {sky130_fd_pr/pfet_01v8.sym} 400 -50 0 0 {name=MP_BUF0
W=45.0
L=0.15
nf=45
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
C {sky130_fd_pr/nfet_01v8.sym} 400 50 0 0 {name=MN_BUF0
W=18.0
L=0.15
nf=18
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
C {lab_pin.sym} 440 -80 1 0 {name=pvdd_BUF0 sig_type=std_logic lab=VDD}
C {lab_pin.sym} 450 80 3 0 {name=pvss_BUF0 sig_type=std_logic lab=VSS}
C {sky130_fd_pr/pfet_01v8.sym} 700 -50 0 0 {name=MP_DRV1
W=50.0
L=0.15
nf=50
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
C {sky130_fd_pr/nfet_01v8.sym} 700 50 0 0 {name=MN_DRV1
W=20.0
L=0.15
nf=20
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
C {lab_pin.sym} 740 -80 1 0 {name=pvdd_DRV1 sig_type=std_logic lab=VDD}
C {lab_pin.sym} 740 80 3 0 {name=pvss_DRV1 sig_type=std_logic lab=VSS}
C {sky130_fd_pr/pfet_01v8.sym} 1000 -50 0 0 {name=MP_BUF1
W=45.0
L=0.15
nf=45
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
C {sky130_fd_pr/nfet_01v8.sym} 1000 50 0 0 {name=MN_BUF1
W=18.0
L=0.15
nf=18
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
C {lab_pin.sym} 1050 -80 0 0 {name=pvdd_BUF1 sig_type=std_logic lab=VDD}
C {lab_pin.sym} 1040 80 3 0 {name=pvss_BUF1 sig_type=std_logic lab=VSS}
C {lab_pin.sym} 250 0 3 0 {name=p_mid0_main sig_type=std_logic lab=MID0}
C {lab_pin.sym} 550 0 3 0 {name=p_stg1_main sig_type=std_logic lab=STG1}
C {lab_pin.sym} 870 0 3 0 {name=p_mid1_main sig_type=std_logic lab=MID1}
C {ipin.sym} 40 0 0 0 {name=p_in lab=IN}
C {opin.sym} 1080 0 0 0 {name=p_out lab=OUT}
C {iopin.sym} 40 -140 0 0 {name=p_vdd lab=VDD}
C {iopin.sym} 40 -180 0 0 {name=p_vss lab=VSS}
C {ipin.sym} -490 -160 0 0 {name=p_A0 lab=A0}
C {lab_pin.sym} -440 -160 0 0 {name=pba0_1a sig_type=std_logic lab=A0}
C {lab_pin.sym} -400 -190 1 0 {name=pba0_1vdd sig_type=std_logic lab=VDD}
C {lab_pin.sym} -400 -130 0 0 {name=pba0_1vss sig_type=std_logic lab=VSS}
C {lab_pin.sym} -180 -160 2 0 {name=pba0_2y sig_type=std_logic lab=A0_BUF}
C {lab_pin.sym} -220 -190 1 0 {name=pba0_2vdd sig_type=std_logic lab=VDD}
C {lab_pin.sym} -220 -130 0 0 {name=pba0_2vss sig_type=std_logic lab=VSS}
C {ipin.sym} -500 -40 0 0 {name=p_A1 lab=A1}
C {lab_pin.sym} -430 -40 0 0 {name=pba1_1a sig_type=std_logic lab=A1}
C {lab_pin.sym} -390 -70 0 0 {name=pba1_1vdd sig_type=std_logic lab=VDD}
C {lab_pin.sym} -390 -10 0 0 {name=pba1_1vss sig_type=std_logic lab=VSS}
C {lab_pin.sym} -180 -40 2 0 {name=pba1_2y sig_type=std_logic lab=A1_BUF}
C {lab_pin.sym} -220 -70 1 0 {name=pba1_2vdd sig_type=std_logic lab=VDD}
C {lab_pin.sym} -220 -10 0 0 {name=pba1_2vss sig_type=std_logic lab=VSS}
C {ipin.sym} -480 100 0 0 {name=p_A2 lab=A2}
C {lab_pin.sym} -410 90 0 0 {name=pba2_1a sig_type=std_logic lab=A2}
C {lab_pin.sym} -370 60 1 0 {name=pba2_1vdd sig_type=std_logic lab=VDD}
C {lab_pin.sym} -370 120 0 0 {name=pba2_1vss sig_type=std_logic lab=VSS}
C {lab_pin.sym} -170 90 2 0 {name=pba2_2y sig_type=std_logic lab=A2_BUF}
C {lab_pin.sym} -210 60 1 0 {name=pba2_2vdd sig_type=std_logic lab=VDD}
C {lab_pin.sym} -210 120 0 0 {name=pba2_2vss sig_type=std_logic lab=VSS}
C {lab_pin.sym} -320 180 1 0 {name=pdec_vdd sig_type=std_logic lab=VDD}
C {lab_pin.sym} -320 580 0 0 {name=pdec_vss sig_type=std_logic lab=VSS}
C {ipin.sym} -420 320 0 0 {name=p_A6 lab=A6}
C {ipin.sym} -420 360 0 0 {name=p_A5 lab=A5}
C {ipin.sym} -420 400 0 0 {name=p_A4 lab=A4}
C {ipin.sym} -420 440 0 0 {name=p_A3 lab=A3}
C {lab_pin.sym} -220 240 2 0 {name=pdec_T1 sig_type=std_logic lab=T1}
C {lab_pin.sym} -220 260 2 0 {name=pdec_T2 sig_type=std_logic lab=T2}
C {lab_pin.sym} -220 280 2 0 {name=pdec_T3 sig_type=std_logic lab=T3}
C {lab_pin.sym} -220 300 2 0 {name=pdec_T4 sig_type=std_logic lab=T4}
C {lab_pin.sym} -220 320 2 0 {name=pdec_T5 sig_type=std_logic lab=T5}
C {lab_pin.sym} -220 340 2 0 {name=pdec_T6 sig_type=std_logic lab=T6}
C {lab_pin.sym} -220 360 2 0 {name=pdec_T7 sig_type=std_logic lab=T7}
C {lab_pin.sym} -220 380 2 0 {name=pdec_T8 sig_type=std_logic lab=T8}
C {lab_pin.sym} -220 400 2 0 {name=pdec_T9 sig_type=std_logic lab=T9}
C {lab_pin.sym} -220 420 2 0 {name=pdec_T10 sig_type=std_logic lab=T10}
C {lab_pin.sym} -220 440 2 0 {name=pdec_T11 sig_type=std_logic lab=T11}
C {lab_pin.sym} -220 460 2 0 {name=pdec_T12 sig_type=std_logic lab=T12}
C {lab_pin.sym} -220 480 2 0 {name=pdec_T13 sig_type=std_logic lab=T13}
C {lab_pin.sym} -220 500 2 0 {name=pdec_T14 sig_type=std_logic lab=T14}
C {lab_pin.sym} -220 520 2 0 {name=pdec_T15 sig_type=std_logic lab=T15}
C {lab_pin.sym} -20 180 1 0 {name=pm0_m0 sig_type=std_logic lab=MID0}
C {lab_pin.sym} -100 220 0 0 {name=pm0_a0 sig_type=std_logic lab=T1}
C {lab_pin.sym} -100 250 0 0 {name=pm0_b0 sig_type=std_logic lab=T2}
C {lab_pin.sym} 60 240 2 0 {name=pm0_vdd0 sig_type=std_logic lab=VDD}
C {lab_pin.sym} 60 280 2 0 {name=pm0_vss0 sig_type=std_logic lab=VSS}
C {lab_pin.sym} 220 180 1 0 {name=pm0_m1 sig_type=std_logic lab=MID0}
C {lab_pin.sym} 140 220 0 0 {name=pm0_a1 sig_type=std_logic lab=T3}
C {lab_pin.sym} 140 250 0 0 {name=pm0_b1 sig_type=std_logic lab=T4}
C {lab_pin.sym} 300 240 2 0 {name=pm0_vdd1 sig_type=std_logic lab=VDD}
C {lab_pin.sym} 300 280 2 0 {name=pm0_vss1 sig_type=std_logic lab=VSS}
C {lab_pin.sym} 480 180 1 0 {name=pm0_m2 sig_type=std_logic lab=MID0}
C {lab_pin.sym} 400 220 0 0 {name=pm0_a2 sig_type=std_logic lab=T5}
C {lab_pin.sym} 400 250 0 0 {name=pm0_b2 sig_type=std_logic lab=T6}
C {lab_pin.sym} 560 240 2 0 {name=pm0_vdd2 sig_type=std_logic lab=VDD}
C {lab_pin.sym} 560 280 2 0 {name=pm0_vss2 sig_type=std_logic lab=VSS}
C {lab_pin.sym} 730 180 1 0 {name=pm0_m3 sig_type=std_logic lab=MID0}
C {lab_pin.sym} 650 220 0 0 {name=pm0_a3 sig_type=std_logic lab=T7}
C {lab_pin.sym} 650 250 0 0 {name=pm0_b3 sig_type=std_logic lab=T8}
C {lab_pin.sym} 810 240 2 0 {name=pm0_vdd3 sig_type=std_logic lab=VDD}
C {lab_pin.sym} 810 280 2 0 {name=pm0_vss3 sig_type=std_logic lab=VSS}
C {lab_pin.sym} 990 190 1 0 {name=pm0_m4 sig_type=std_logic lab=MID0}
C {lab_pin.sym} 910 230 0 0 {name=pm0_a4 sig_type=std_logic lab=T9}
C {lab_pin.sym} 910 260 0 0 {name=pm0_b4 sig_type=std_logic lab=T10}
C {lab_pin.sym} 1070 250 2 0 {name=pm0_vdd4 sig_type=std_logic lab=VDD}
C {lab_pin.sym} 1070 290 2 0 {name=pm0_vss4 sig_type=std_logic lab=VSS}
C {lab_pin.sym} 1260 200 1 0 {name=pm0_m5 sig_type=std_logic lab=MID0}
C {lab_pin.sym} 1180 240 0 0 {name=pm0_a5 sig_type=std_logic lab=T11}
C {lab_pin.sym} 1180 270 0 0 {name=pm0_b5 sig_type=std_logic lab=T12}
C {lab_pin.sym} 1340 260 2 0 {name=pm0_vdd5 sig_type=std_logic lab=VDD}
C {lab_pin.sym} 1340 300 2 0 {name=pm0_vss5 sig_type=std_logic lab=VSS}
C {lab_pin.sym} 1510 200 1 0 {name=pm0_m6 sig_type=std_logic lab=MID0}
C {lab_pin.sym} 1430 240 0 0 {name=pm0_a6 sig_type=std_logic lab=T13}
C {lab_pin.sym} 1430 270 0 0 {name=pm0_b6 sig_type=std_logic lab=T14}
C {lab_pin.sym} 1590 260 2 0 {name=pm0_vdd6 sig_type=std_logic lab=VDD}
C {lab_pin.sym} 1590 300 2 0 {name=pm0_vss6 sig_type=std_logic lab=VSS}
C {lab_pin.sym} 1810 160 1 0 {name=pm0_mlsb sig_type=std_logic lab=MID0}
C {lab_pin.sym} 1730 200 0 0 {name=pm0_lt sig_type=std_logic lab=T15}
C {lab_pin.sym} 1730 230 0 0 {name=pm0_l2 sig_type=std_logic lab=A2_BUF}
C {lab_pin.sym} 1730 260 0 0 {name=pm0_l1 sig_type=std_logic lab=A1_BUF}
C {lab_pin.sym} 1730 290 0 0 {name=pm0_l0 sig_type=std_logic lab=VSS}
C {lab_pin.sym} 1890 260 2 0 {name=pm0_lvdd sig_type=std_logic lab=VDD}
C {lab_pin.sym} 1890 300 2 0 {name=pm0_lvss sig_type=std_logic lab=VSS}
C {lab_pin.sym} -20 470 1 0 {name=pm1_m0 sig_type=std_logic lab=MID1}
C {lab_pin.sym} -100 510 0 0 {name=pm1_a0 sig_type=std_logic lab=T1}
C {lab_pin.sym} -100 540 0 0 {name=pm1_b0 sig_type=std_logic lab=T2}
C {lab_pin.sym} 60 530 2 0 {name=pm1_vdd0 sig_type=std_logic lab=VDD}
C {lab_pin.sym} 60 570 2 0 {name=pm1_vss0 sig_type=std_logic lab=VSS}
C {lab_pin.sym} 220 470 1 0 {name=pm1_m1 sig_type=std_logic lab=MID1}
C {lab_pin.sym} 140 510 0 0 {name=pm1_a1 sig_type=std_logic lab=T3}
C {lab_pin.sym} 140 540 0 0 {name=pm1_b1 sig_type=std_logic lab=T4}
C {lab_pin.sym} 300 530 2 0 {name=pm1_vdd1 sig_type=std_logic lab=VDD}
C {lab_pin.sym} 300 570 2 0 {name=pm1_vss1 sig_type=std_logic lab=VSS}
C {lab_pin.sym} 480 470 1 0 {name=pm1_m2 sig_type=std_logic lab=MID1}
C {lab_pin.sym} 400 510 0 0 {name=pm1_a2 sig_type=std_logic lab=T5}
C {lab_pin.sym} 400 540 0 0 {name=pm1_b2 sig_type=std_logic lab=T6}
C {lab_pin.sym} 560 530 2 0 {name=pm1_vdd2 sig_type=std_logic lab=VDD}
C {lab_pin.sym} 560 570 2 0 {name=pm1_vss2 sig_type=std_logic lab=VSS}
C {lab_pin.sym} 730 470 1 0 {name=pm1_m3 sig_type=std_logic lab=MID1}
C {lab_pin.sym} 650 510 0 0 {name=pm1_a3 sig_type=std_logic lab=T7}
C {lab_pin.sym} 650 540 0 0 {name=pm1_b3 sig_type=std_logic lab=T8}
C {lab_pin.sym} 810 530 2 0 {name=pm1_vdd3 sig_type=std_logic lab=VDD}
C {lab_pin.sym} 810 570 2 0 {name=pm1_vss3 sig_type=std_logic lab=VSS}
C {lab_pin.sym} 990 480 1 0 {name=pm1_m4 sig_type=std_logic lab=MID1}
C {lab_pin.sym} 910 520 0 0 {name=pm1_a4 sig_type=std_logic lab=T9}
C {lab_pin.sym} 910 550 0 0 {name=pm1_b4 sig_type=std_logic lab=T10}
C {lab_pin.sym} 1070 540 2 0 {name=pm1_vdd4 sig_type=std_logic lab=VDD}
C {lab_pin.sym} 1070 580 2 0 {name=pm1_vss4 sig_type=std_logic lab=VSS}
C {lab_pin.sym} 1260 490 1 0 {name=pm1_m5 sig_type=std_logic lab=MID1}
C {lab_pin.sym} 1180 530 0 0 {name=pm1_a5 sig_type=std_logic lab=T11}
C {lab_pin.sym} 1180 560 0 0 {name=pm1_b5 sig_type=std_logic lab=T12}
C {lab_pin.sym} 1340 550 2 0 {name=pm1_vdd5 sig_type=std_logic lab=VDD}
C {lab_pin.sym} 1340 590 2 0 {name=pm1_vss5 sig_type=std_logic lab=VSS}
C {lab_pin.sym} 1510 490 1 0 {name=pm1_m6 sig_type=std_logic lab=MID1}
C {lab_pin.sym} 1430 530 0 0 {name=pm1_a6 sig_type=std_logic lab=T13}
C {lab_pin.sym} 1430 560 0 0 {name=pm1_b6 sig_type=std_logic lab=T14}
C {lab_pin.sym} 1590 550 2 0 {name=pm1_vdd6 sig_type=std_logic lab=VDD}
C {lab_pin.sym} 1590 590 2 0 {name=pm1_vss6 sig_type=std_logic lab=VSS}
C {lab_pin.sym} 1810 450 1 0 {name=pm1_mlsb sig_type=std_logic lab=MID1}
C {lab_pin.sym} 1730 490 0 0 {name=pm1_lt sig_type=std_logic lab=T15}
C {lab_pin.sym} 1730 520 0 0 {name=pm1_l2 sig_type=std_logic lab=A2_BUF}
C {lab_pin.sym} 1730 550 0 0 {name=pm1_l1 sig_type=std_logic lab=A1_BUF}
C {lab_pin.sym} 1730 580 0 0 {name=pm1_l0 sig_type=std_logic lab=A0_BUF}
C {lab_pin.sym} 1890 550 2 0 {name=pm1_lvdd sig_type=std_logic lab=VDD}
C {lab_pin.sym} 1890 590 2 0 {name=pm1_lvss sig_type=std_logic lab=VSS}
C {cap_bank_8x.sym} -20 260 0 0 {name=x1}
C {cap_bank_8x.sym} 220 260 0 0 {name=x2}
C {cap_bank_8x.sym} 480 260 0 0 {name=x3}
C {cap_bank_8x.sym} 730 260 0 0 {name=x4}
C {cap_bank_8x.sym} 990 270 0 0 {name=x5}
C {cap_bank_8x.sym} 1260 280 0 0 {name=x6}
C {cap_bank_8x.sym} 1510 280 0 0 {name=x7}
C {cap_bank_8x.sym} -20 550 0 0 {name=x9}
C {cap_bank_8x.sym} 220 550 0 0 {name=x10}
C {cap_bank_8x.sym} 480 550 0 0 {name=x11}
C {cap_bank_8x.sym} 730 550 0 0 {name=x12}
C {cap_bank_8x.sym} 990 560 0 0 {name=x13}
C {cap_bank_8x.sym} 1260 570 0 0 {name=x14}
C {cap_bank_8x.sym} 1510 570 0 0 {name=x15}
C {cap_bank_8x_lsb.sym} 1810 280 0 0 {name=x8}
C {cap_bank_8x_lsb.sym} 1810 570 0 0 {name=x16}
C {decoder_4to15.sym} -320 380 0 0 {name=x17}
C {inv_1x.sym} -400 -160 0 0 {name=x18}
C {inv_1x.sym} -220 -160 0 0 {name=x19}
C {inv_1x.sym} -390 -40 0 0 {name=x20}
C {inv_1x.sym} -370 90 0 0 {name=x21}
C {inv_1x.sym} -220 -40 0 0 {name=x22}
C {inv_1x.sym} -210 90 0 0 {name=x23}
