v {xschem version=3.4.8RC file_version=1.3}
G {}
K {}
V {}
S {}
F {}
E {}
T {TOP CLOCK PATH: 2-STAGE SHUNT-CAPACITOR INVERTER DCDL (r7_even_nf: TG 1.15/2.10u, CAP 0.42u, even nf)} 60 -150 0 0 0.34 0.34 {}
T {STAGE 0 CAPACITOR ARRAY (64 UNIT CELLS -> MID0)} 560 150 0 0 0.28 0.28 {}
T {STAGE 1 CAPACITOR ARRAY (64 UNIT CELLS -> MID1)} 560 1165 0 0 0.28 0.28 {}
T {LSB BUFFERS (A2..A0)} -420 90 0 0 0.24 0.24 {}
C {iopin.sym} -440 -100 0 0 {name=p_vdd lab=VDD}
C {iopin.sym} -440 -60 0 0 {name=p_vss lab=VSS}
C {ipin.sym} -20 0 0 0 {name=p_in lab=IN}
N -20 0 80 0 {lab=IN}
C {sky130_fd_pr/pfet_01v8.sym} 100 -50 0 0 {name=MP_DRV0
W=50.0
L=0.15
nf=20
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
N 80 -50 80 50 {lab=IN}
N 120 -20 120 20 {lab=MID0}
N 120 -80 150 -80 {lab=VDD}
N 120 -50 150 -50 {lab=VDD}
N 150 -80 150 -50 {lab=VDD}
C {lab_pin.sym} 150 -80 1 0 {name=pvdd_DRV0 sig_type=std_logic lab=VDD}
N 120 80 150 80 {lab=VSS}
N 120 50 150 50 {lab=VSS}
N 150 50 150 80 {lab=VSS}
C {lab_pin.sym} 150 80 3 0 {name=pvss_DRV0 sig_type=std_logic lab=VSS}
C {sky130_fd_pr/pfet_01v8.sym} 700 -50 0 0 {name=MP_BUF0
W=45.0
L=0.15
nf=18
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
C {sky130_fd_pr/nfet_01v8.sym} 700 50 0 0 {name=MN_BUF0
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
N 680 -50 680 50 {lab=MID0}
N 720 -20 720 20 {lab=STG1}
N 720 -80 750 -80 {lab=VDD}
N 720 -50 750 -50 {lab=VDD}
N 750 -80 750 -50 {lab=VDD}
C {lab_pin.sym} 750 -80 1 0 {name=pvdd_BUF0 sig_type=std_logic lab=VDD}
N 720 80 750 80 {lab=VSS}
N 720 50 750 50 {lab=VSS}
N 750 50 750 80 {lab=VSS}
C {lab_pin.sym} 750 80 3 0 {name=pvss_BUF0 sig_type=std_logic lab=VSS}
C {sky130_fd_pr/pfet_01v8.sym} 1200 -50 0 0 {name=MP_DRV1
W=50.0
L=0.15
nf=20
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
C {sky130_fd_pr/nfet_01v8.sym} 1200 50 0 0 {name=MN_DRV1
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
N 1180 -50 1180 50 {lab=STG1}
N 1220 -20 1220 20 {lab=MID1}
N 1220 -80 1250 -80 {lab=VDD}
N 1220 -50 1250 -50 {lab=VDD}
N 1250 -80 1250 -50 {lab=VDD}
C {lab_pin.sym} 1250 -80 1 0 {name=pvdd_DRV1 sig_type=std_logic lab=VDD}
N 1220 80 1250 80 {lab=VSS}
N 1220 50 1250 50 {lab=VSS}
N 1250 50 1250 80 {lab=VSS}
C {lab_pin.sym} 1250 80 3 0 {name=pvss_DRV1 sig_type=std_logic lab=VSS}
C {sky130_fd_pr/pfet_01v8.sym} 1800 -50 0 0 {name=MP_BUF1
W=45.0
L=0.15
nf=18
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
C {sky130_fd_pr/nfet_01v8.sym} 1800 50 0 0 {name=MN_BUF1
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
N 1780 -50 1780 50 {lab=MID1}
N 1820 -20 1820 20 {lab=OUT}
N 1820 -80 1850 -80 {lab=VDD}
N 1820 -50 1850 -50 {lab=VDD}
N 1850 -80 1850 -50 {lab=VDD}
C {lab_pin.sym} 1850 -80 1 0 {name=pvdd_BUF1 sig_type=std_logic lab=VDD}
N 1820 80 1850 80 {lab=VSS}
N 1820 50 1850 50 {lab=VSS}
N 1850 50 1850 80 {lab=VSS}
C {lab_pin.sym} 1850 80 3 0 {name=pvss_BUF1 sig_type=std_logic lab=VSS}
N 120 0 680 0 {lab=MID0}
N 720 0 1180 0 {lab=STG1}
N 1220 0 1780 0 {lab=MID1}
N 1820 0 1920 0 {lab=OUT}
C {lab_pin.sym} 260 0 3 0 {name=p_mid0_main sig_type=std_logic lab=MID0}
C {lab_pin.sym} 950 0 3 0 {name=p_stg1_main sig_type=std_logic lab=STG1}
C {lab_pin.sym} 1380 0 3 0 {name=p_mid1_main sig_type=std_logic lab=MID1}
C {opin.sym} 1920 0 0 0 {name=p_out lab=OUT}
N 380 0 380 180 {lab=MID0}
N 140 180 1860 180 {lab=MID0}
N 140 180 140 220 {lab=MID0}
N 380 180 380 220 {lab=MID0}
N 620 180 620 220 {lab=MID0}
N 860 180 860 220 {lab=MID0}
N 1100 180 1100 220 {lab=MID0}
N 1340 180 1340 220 {lab=MID0}
N 1580 180 1580 220 {lab=MID0}
N 1860 180 1860 220 {lab=MID0}
N 1500 0 1500 110 {lab=MID1}
N 1500 110 2040 110 {lab=MID1}
N 2040 110 2040 920 {lab=MID1}
N 140 920 2040 920 {lab=MID1}
N 140 920 140 960 {lab=MID1}
N 380 920 380 960 {lab=MID1}
N 620 920 620 960 {lab=MID1}
N 860 920 860 960 {lab=MID1}
N 1100 920 1100 960 {lab=MID1}
N 1340 920 1340 960 {lab=MID1}
N 1580 920 1580 960 {lab=MID1}
N 1860 920 1860 960 {lab=MID1}
C {decoder_4to15.sym} -240 680 0 0 {name=x17}
C {lab_pin.sym} -240 480 1 0 {name=pdec_vdd sig_type=std_logic lab=VDD}
C {lab_pin.sym} -240 880 3 0 {name=pdec_vss sig_type=std_logic lab=VSS}
C {ipin.sym} -440 620 0 0 {name=p_A6 lab=A6}
N -440 620 -340 620 {lab=A6}
C {ipin.sym} -440 660 0 0 {name=p_A5 lab=A5}
N -440 660 -340 660 {lab=A5}
C {ipin.sym} -440 700 0 0 {name=p_A4 lab=A4}
N -440 700 -340 700 {lab=A4}
C {ipin.sym} -440 740 0 0 {name=p_A3 lab=A3}
N -440 740 -340 740 {lab=A3}
C {ipin.sym} -440 170 0 0 {name=p_A2 lab=A2}
N -440 170 -380 170 {lab=A2}
C {inv_1x.sym} -340 170 0 0 {name=x21}
C {inv_1x.sym} -200 170 0 0 {name=x23}
N -300 170 -240 170 {lab=#net3}
N -340 140 -340 130 {lab=VDD}
N -200 140 -200 130 {lab=VDD}
N -340 130 -200 130 {lab=VDD}
C {lab_pin.sym} -275 130 0 0 {name=pA2_vdd sig_type=std_logic lab=VDD}
N -340 200 -340 210 {lab=VSS}
N -200 200 -200 210 {lab=VSS}
N -340 210 -200 210 {lab=VSS}
C {lab_pin.sym} -275 210 0 0 {name=pA2_vss sig_type=std_logic lab=VSS}
N -160 170 -100 170 {lab=A2_BUF}
N -100 170 -100 460 {lab=A2_BUF}
N -100 460 1720 460 {lab=A2_BUF}
C {ipin.sym} -440 270 0 0 {name=p_A1 lab=A1}
N -440 270 -380 270 {lab=A1}
C {inv_1x.sym} -340 270 0 0 {name=x20}
C {inv_1x.sym} -200 270 0 0 {name=x22}
N -300 270 -240 270 {lab=#net2}
N -340 240 -340 230 {lab=VDD}
N -200 240 -200 230 {lab=VDD}
N -340 230 -200 230 {lab=VDD}
C {lab_pin.sym} -275 230 0 0 {name=pA1_vdd sig_type=std_logic lab=VDD}
N -340 300 -340 310 {lab=VSS}
N -200 300 -200 310 {lab=VSS}
N -340 310 -200 310 {lab=VSS}
C {lab_pin.sym} -275 310 0 0 {name=pA1_vss sig_type=std_logic lab=VSS}
N -160 270 -120 270 {lab=A1_BUF}
N -120 270 -120 480 {lab=A1_BUF}
N -120 480 1740 480 {lab=A1_BUF}
C {ipin.sym} -440 370 0 0 {name=p_A0 lab=A0}
N -440 370 -380 370 {lab=A0}
C {inv_1x.sym} -340 370 0 0 {name=x18}
C {inv_1x.sym} -200 370 0 0 {name=x19}
N -300 370 -240 370 {lab=#net1}
N -340 340 -340 330 {lab=VDD}
N -200 340 -200 330 {lab=VDD}
N -340 330 -200 330 {lab=VDD}
C {lab_pin.sym} -275 330 0 0 {name=pA0_vdd sig_type=std_logic lab=VDD}
N -340 400 -340 410 {lab=VSS}
N -200 400 -200 410 {lab=VSS}
N -340 410 -200 410 {lab=VSS}
C {lab_pin.sym} -275 410 0 0 {name=pA0_vss sig_type=std_logic lab=VSS}
N -160 370 -140 370 {lab=A0_BUF}
N -140 370 -140 500 {lab=A0_BUF}
N -140 500 1760 500 {lab=A0_BUF}
C {cap_bank_8x.sym} 140 300 0 0 {name=x1}
C {cap_bank_8x.sym} 140 1040 0 0 {name=x9}
C {lab_pin.sym} 220 280 2 0 {name=pm0_vdd0 sig_type=std_logic lab=VDD}
C {lab_pin.sym} 220 320 2 0 {name=pm0_vss0 sig_type=std_logic lab=VSS}
C {lab_pin.sym} 220 1020 2 0 {name=pm1_vdd0 sig_type=std_logic lab=VDD}
C {lab_pin.sym} 220 1060 2 0 {name=pm1_vss0 sig_type=std_logic lab=VSS}
N -140 540 20 540 {lab=T1}
N -140 560 40 560 {lab=T2}
N 20 260 20 1000 {lab=T1}
N 20 260 60 260 {lab=T1}
N 20 1000 60 1000 {lab=T1}
N 40 290 40 1030 {lab=T2}
N 40 290 60 290 {lab=T2}
N 40 1030 60 1030 {lab=T2}
C {cap_bank_8x.sym} 380 300 0 0 {name=x2}
C {cap_bank_8x.sym} 380 1040 0 0 {name=x10}
C {lab_pin.sym} 460 280 2 0 {name=pm0_vdd1 sig_type=std_logic lab=VDD}
C {lab_pin.sym} 460 320 2 0 {name=pm0_vss1 sig_type=std_logic lab=VSS}
C {lab_pin.sym} 460 1020 2 0 {name=pm1_vdd1 sig_type=std_logic lab=VDD}
C {lab_pin.sym} 460 1060 2 0 {name=pm1_vss1 sig_type=std_logic lab=VSS}
N -140 580 260 580 {lab=T3}
N -140 600 280 600 {lab=T4}
N 260 260 260 1000 {lab=T3}
N 260 260 300 260 {lab=T3}
N 260 1000 300 1000 {lab=T3}
N 280 290 280 1030 {lab=T4}
N 280 290 300 290 {lab=T4}
N 280 1030 300 1030 {lab=T4}
C {cap_bank_8x.sym} 620 300 0 0 {name=x3}
C {cap_bank_8x.sym} 620 1040 0 0 {name=x11}
C {lab_pin.sym} 700 280 2 0 {name=pm0_vdd2 sig_type=std_logic lab=VDD}
C {lab_pin.sym} 700 320 2 0 {name=pm0_vss2 sig_type=std_logic lab=VSS}
C {lab_pin.sym} 700 1020 2 0 {name=pm1_vdd2 sig_type=std_logic lab=VDD}
C {lab_pin.sym} 700 1060 2 0 {name=pm1_vss2 sig_type=std_logic lab=VSS}
N -140 620 500 620 {lab=T5}
N -140 640 520 640 {lab=T6}
N 500 260 500 1000 {lab=T5}
N 500 260 540 260 {lab=T5}
N 500 1000 540 1000 {lab=T5}
N 520 290 520 1030 {lab=T6}
N 520 290 540 290 {lab=T6}
N 520 1030 540 1030 {lab=T6}
C {cap_bank_8x.sym} 860 300 0 0 {name=x4}
C {cap_bank_8x.sym} 860 1040 0 0 {name=x12}
C {lab_pin.sym} 940 280 2 0 {name=pm0_vdd3 sig_type=std_logic lab=VDD}
C {lab_pin.sym} 940 320 2 0 {name=pm0_vss3 sig_type=std_logic lab=VSS}
C {lab_pin.sym} 940 1020 2 0 {name=pm1_vdd3 sig_type=std_logic lab=VDD}
C {lab_pin.sym} 940 1060 2 0 {name=pm1_vss3 sig_type=std_logic lab=VSS}
N -140 660 740 660 {lab=T7}
N -140 680 760 680 {lab=T8}
N 740 260 740 1000 {lab=T7}
N 740 260 780 260 {lab=T7}
N 740 1000 780 1000 {lab=T7}
N 760 290 760 1030 {lab=T8}
N 760 290 780 290 {lab=T8}
N 760 1030 780 1030 {lab=T8}
C {cap_bank_8x.sym} 1100 300 0 0 {name=x5}
C {cap_bank_8x.sym} 1100 1040 0 0 {name=x13}
C {lab_pin.sym} 1180 280 2 0 {name=pm0_vdd4 sig_type=std_logic lab=VDD}
C {lab_pin.sym} 1180 320 2 0 {name=pm0_vss4 sig_type=std_logic lab=VSS}
C {lab_pin.sym} 1180 1020 2 0 {name=pm1_vdd4 sig_type=std_logic lab=VDD}
C {lab_pin.sym} 1180 1060 2 0 {name=pm1_vss4 sig_type=std_logic lab=VSS}
N -140 700 980 700 {lab=T9}
N -140 720 1000 720 {lab=T10}
N 980 260 980 1000 {lab=T9}
N 980 260 1020 260 {lab=T9}
N 980 1000 1020 1000 {lab=T9}
N 1000 290 1000 1030 {lab=T10}
N 1000 290 1020 290 {lab=T10}
N 1000 1030 1020 1030 {lab=T10}
C {cap_bank_8x.sym} 1340 300 0 0 {name=x6}
C {cap_bank_8x.sym} 1340 1040 0 0 {name=x14}
C {lab_pin.sym} 1420 280 2 0 {name=pm0_vdd5 sig_type=std_logic lab=VDD}
C {lab_pin.sym} 1420 320 2 0 {name=pm0_vss5 sig_type=std_logic lab=VSS}
C {lab_pin.sym} 1420 1020 2 0 {name=pm1_vdd5 sig_type=std_logic lab=VDD}
C {lab_pin.sym} 1420 1060 2 0 {name=pm1_vss5 sig_type=std_logic lab=VSS}
N -140 740 1220 740 {lab=T11}
N -140 760 1240 760 {lab=T12}
N 1220 260 1220 1000 {lab=T11}
N 1220 260 1260 260 {lab=T11}
N 1220 1000 1260 1000 {lab=T11}
N 1240 290 1240 1030 {lab=T12}
N 1240 290 1260 290 {lab=T12}
N 1240 1030 1260 1030 {lab=T12}
C {cap_bank_8x.sym} 1580 300 0 0 {name=x7}
C {cap_bank_8x.sym} 1580 1040 0 0 {name=x15}
C {lab_pin.sym} 1660 280 2 0 {name=pm0_vdd6 sig_type=std_logic lab=VDD}
C {lab_pin.sym} 1660 320 2 0 {name=pm0_vss6 sig_type=std_logic lab=VSS}
C {lab_pin.sym} 1660 1020 2 0 {name=pm1_vdd6 sig_type=std_logic lab=VDD}
C {lab_pin.sym} 1660 1060 2 0 {name=pm1_vss6 sig_type=std_logic lab=VSS}
N -140 780 1460 780 {lab=T13}
N -140 800 1480 800 {lab=T14}
N 1460 260 1460 1000 {lab=T13}
N 1460 260 1500 260 {lab=T13}
N 1460 1000 1500 1000 {lab=T13}
N 1480 290 1480 1030 {lab=T14}
N 1480 290 1500 290 {lab=T14}
N 1480 1030 1500 1030 {lab=T14}
C {cap_bank_8x_lsb.sym} 1860 340 0 0 {name=x8}
C {cap_bank_8x_lsb.sym} 1860 1080 0 0 {name=x16}
C {lab_pin.sym} 1940 320 2 0 {name=pm0_lvdd sig_type=std_logic lab=VDD}
C {lab_pin.sym} 1940 360 2 0 {name=pm0_lvss sig_type=std_logic lab=VSS}
C {lab_pin.sym} 1940 1060 2 0 {name=pm1_lvdd sig_type=std_logic lab=VDD}
C {lab_pin.sym} 1940 1100 2 0 {name=pm1_lvss sig_type=std_logic lab=VSS}
N -140 820 1700 820 {lab=T15}
N 1700 260 1700 1000 {lab=T15}
N 1700 260 1780 260 {lab=T15}
N 1700 1000 1780 1000 {lab=T15}
N 1720 290 1720 1030 {lab=A2_BUF}
N 1720 290 1780 290 {lab=A2_BUF}
N 1720 1030 1780 1030 {lab=A2_BUF}
N 1740 320 1740 1060 {lab=A1_BUF}
N 1740 320 1780 320 {lab=A1_BUF}
N 1740 1060 1780 1060 {lab=A1_BUF}
N 1760 500 1760 1090 {lab=A0_BUF}
N 1760 1090 1780 1090 {lab=A0_BUF}
C {lab_pin.sym} 1780 350 0 0 {name=pm0_l0 sig_type=std_logic lab=VSS}
