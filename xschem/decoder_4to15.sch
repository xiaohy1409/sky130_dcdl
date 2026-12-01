v {xschem version=3.4.8RC file_version=1.3}
G {}
K {}
V {}
S {}
F {}
E {}
N 40 -200 100 -200 {lab=R1B}
N 40 -100 100 -100 {lab=R2B}
N 40 -0 100 0 {lab=R3B}
N 40 140 100 140 {lab=C1B}
N 40 240 100 240 {lab=C2B}
N 40 340 100 340 {lab=C3B}
N 440 -280 520 -280 {lab=T1B}
N 440 -190 520 -190 {lab=T2B}
N 440 -100 520 -100 {lab=T3B}
N 440 20 460 20 {lab=M1_1}
N 460 20 460 30 {lab=M1_1}
N 460 30 520 30 {lab=M1_1}
N 440 110 450 110 {lab=M1_2}
N 450 110 450 120 {lab=M1_2}
N 450 120 520 120 {lab=M1_2}
N 440 200 450 200 {lab=M1_3}
N 450 200 450 210 {lab=M1_3}
N 450 210 520 210 {lab=M1_3}
N 440 320 450 320 {lab=M2_1}
N 450 320 450 330 {lab=M2_1}
N 450 330 520 330 {lab=M2_1}
N 440 410 450 410 {lab=M2_2}
N 450 410 450 420 {lab=M2_2}
N 450 420 520 420 {lab=M2_2}
N 440 500 450 500 {lab=M2_3}
N 450 500 450 510 {lab=M2_3}
N 450 510 520 510 {lab=M2_3}
N 440 620 520 620 {lab=T13B}
N 440 710 520 710 {lab=T14B}
N 440 800 520 800 {lab=T15B}
C {ipin.sym} -200 -100 0 0 {name=pin_B3 lab=B3}
C {ipin.sym} -200 -60 0 0 {name=pin_B2 lab=B2}
C {ipin.sym} -200 -20 0 0 {name=pin_B1 lab=B1}
C {ipin.sym} -200 20 0 0 {name=pin_B0 lab=B0}
C {iopin.sym} -200 -180 0 0 {name=pin_vdd lab=VDD}
C {iopin.sym} -200 -140 0 0 {name=pin_vss lab=VSS}
C {lab_pin.sym} -40 -210 0 0 {name=p_X_R1N_a sig_type=std_logic lab=B3}
C {lab_pin.sym} -40 -190 0 0 {name=p_X_R1N_b sig_type=std_logic lab=B2}
C {lab_pin.sym} 0 -235 0 0 {name=p_X_R1N_vdd sig_type=std_logic lab=VDD}
C {lab_pin.sym} 0 -165 0 0 {name=p_X_R1N_vss sig_type=std_logic lab=VSS}
C {lab_pin.sym} 70 -200 3 0 {name=p_X_R1_a sig_type=std_logic lab=R1B}
C {lab_pin.sym} 180 -200 2 0 {name=p_X_R1_y sig_type=std_logic lab=T4_INT}
C {lab_pin.sym} 140 -230 0 0 {name=p_X_R1_vdd sig_type=std_logic lab=VDD}
C {lab_pin.sym} 140 -170 0 0 {name=p_X_R1_vss sig_type=std_logic lab=VSS}
C {lab_pin.sym} -40 -100 0 0 {name=p_X_R2B_a sig_type=std_logic lab=B3}
C {lab_pin.sym} 70 -100 3 0 {name=p_X_R2B_y sig_type=std_logic lab=R2B}
C {lab_pin.sym} 0 -130 0 0 {name=p_X_R2B_vdd sig_type=std_logic lab=VDD}
C {lab_pin.sym} 0 -70 0 0 {name=p_X_R2B_vss sig_type=std_logic lab=VSS}
C {lab_pin.sym} 180 -100 2 0 {name=p_X_R2_y sig_type=std_logic lab=T8_INT}
C {lab_pin.sym} 140 -130 0 0 {name=p_X_R2_vdd sig_type=std_logic lab=VDD}
C {lab_pin.sym} 140 -70 0 0 {name=p_X_R2_vss sig_type=std_logic lab=VSS}
C {lab_pin.sym} -40 -10 0 0 {name=p_X_R3N_a sig_type=std_logic lab=B3}
C {lab_pin.sym} -40 10 0 0 {name=p_X_R3N_b sig_type=std_logic lab=B2}
C {lab_pin.sym} 60 0 3 0 {name=p_X_R3N_y sig_type=std_logic lab=R3B}
C {lab_pin.sym} 0 -35 0 0 {name=p_X_R3N_vdd sig_type=std_logic lab=VDD}
C {lab_pin.sym} 0 35 0 0 {name=p_X_R3N_vss sig_type=std_logic lab=VSS}
C {lab_pin.sym} 180 0 2 0 {name=p_X_R3_y sig_type=std_logic lab=T12_INT}
C {lab_pin.sym} 140 -30 0 0 {name=p_X_R3_vdd sig_type=std_logic lab=VDD}
C {lab_pin.sym} 140 30 0 0 {name=p_X_R3_vss sig_type=std_logic lab=VSS}
C {lab_pin.sym} -40 130 0 0 {name=p_X_C1N_a sig_type=std_logic lab=B1}
C {lab_pin.sym} -40 150 0 0 {name=p_X_C1N_b sig_type=std_logic lab=B0}
C {lab_pin.sym} 0 105 0 0 {name=p_X_C1N_vdd sig_type=std_logic lab=VDD}
C {lab_pin.sym} 0 175 0 0 {name=p_X_C1N_vss sig_type=std_logic lab=VSS}
C {lab_pin.sym} 70 140 3 0 {name=p_X_C1_a sig_type=std_logic lab=C1B}
C {lab_pin.sym} 180 140 2 0 {name=p_X_C1_y sig_type=std_logic lab=C1}
C {lab_pin.sym} 140 110 0 0 {name=p_X_C1_vdd sig_type=std_logic lab=VDD}
C {lab_pin.sym} 140 170 0 0 {name=p_X_C1_vss sig_type=std_logic lab=VSS}
C {lab_pin.sym} -40 240 0 0 {name=p_X_C2B_a sig_type=std_logic lab=B1}
C {lab_pin.sym} 60 240 3 0 {name=p_X_C2B_y sig_type=std_logic lab=C2B}
C {lab_pin.sym} 0 210 0 0 {name=p_X_C2B_vdd sig_type=std_logic lab=VDD}
C {lab_pin.sym} 0 270 0 0 {name=p_X_C2B_vss sig_type=std_logic lab=VSS}
C {lab_pin.sym} 180 240 0 1 {name=p_X_C2_y sig_type=std_logic lab=C2}
C {lab_pin.sym} 140 210 0 0 {name=p_X_C2_vdd sig_type=std_logic lab=VDD}
C {lab_pin.sym} 140 270 0 0 {name=p_X_C2_vss sig_type=std_logic lab=VSS}
C {lab_pin.sym} -40 330 0 0 {name=p_X_C3N_a sig_type=std_logic lab=B1}
C {lab_pin.sym} -40 350 0 0 {name=p_X_C3N_b sig_type=std_logic lab=B0}
C {lab_pin.sym} 70 340 3 0 {name=p_X_C3N_y sig_type=std_logic lab=C3B}
C {lab_pin.sym} 0 305 0 0 {name=p_X_C3N_vdd sig_type=std_logic lab=VDD}
C {lab_pin.sym} 0 375 0 0 {name=p_X_C3N_vss sig_type=std_logic lab=VSS}
C {lab_pin.sym} 180 340 0 1 {name=p_X_C3_y sig_type=std_logic lab=C3}
C {lab_pin.sym} 140 310 0 0 {name=p_X_C3_vdd sig_type=std_logic lab=VDD}
C {lab_pin.sym} 140 370 0 0 {name=p_X_C3_vss sig_type=std_logic lab=VSS}
C {lab_pin.sym} 360 -290 0 0 {name=p_X_T1N_a sig_type=std_logic lab=T4_INT}
C {lab_pin.sym} 360 -270 0 0 {name=p_X_T1N_b sig_type=std_logic lab=C1}
C {lab_pin.sym} 400 -315 0 0 {name=p_X_T1N_vdd sig_type=std_logic lab=VDD}
C {lab_pin.sym} 400 -245 0 0 {name=p_X_T1N_vss sig_type=std_logic lab=VSS}
C {lab_pin.sym} 480 -280 3 0 {name=p_X_T1_a sig_type=std_logic lab=T1B}
C {lab_pin.sym} 560 -310 0 0 {name=p_X_T1_vdd sig_type=std_logic lab=VDD}
C {lab_pin.sym} 560 -250 0 0 {name=p_X_T1_vss sig_type=std_logic lab=VSS}
C {lab_pin.sym} 360 -200 0 0 {name=p_X_T2N_a sig_type=std_logic lab=T4_INT}
C {lab_pin.sym} 360 -180 0 0 {name=p_X_T2N_b sig_type=std_logic lab=C2}
C {lab_pin.sym} 480 -190 3 0 {name=p_X_T2N_y sig_type=std_logic lab=T2B}
C {lab_pin.sym} 400 -225 0 0 {name=p_X_T2N_vdd sig_type=std_logic lab=VDD}
C {lab_pin.sym} 400 -155 0 0 {name=p_X_T2N_vss sig_type=std_logic lab=VSS}
C {lab_pin.sym} 560 -220 0 0 {name=p_X_T2_vdd sig_type=std_logic lab=VDD}
C {lab_pin.sym} 560 -160 0 0 {name=p_X_T2_vss sig_type=std_logic lab=VSS}
C {lab_pin.sym} 360 -110 0 0 {name=p_X_T3N_a sig_type=std_logic lab=T4_INT}
C {lab_pin.sym} 360 -90 0 0 {name=p_X_T3N_b sig_type=std_logic lab=C3}
C {lab_pin.sym} 400 -135 0 0 {name=p_X_T3N_vdd sig_type=std_logic lab=VDD}
C {lab_pin.sym} 400 -65 0 0 {name=p_X_T3N_vss sig_type=std_logic lab=VSS}
C {lab_pin.sym} 470 -100 3 0 {name=p_X_T3_a sig_type=std_logic lab=T3B}
C {lab_pin.sym} 560 -130 0 0 {name=p_X_T3_vdd sig_type=std_logic lab=VDD}
C {lab_pin.sym} 560 -70 0 0 {name=p_X_T3_vss sig_type=std_logic lab=VSS}
C {lab_pin.sym} 360 10 0 0 {name=p_X_T5A_a sig_type=std_logic lab=T4_INT}
C {lab_pin.sym} 360 30 0 0 {name=p_X_T5A_b sig_type=std_logic lab=C1}
C {lab_pin.sym} 400 -15 0 0 {name=p_X_T5A_vdd sig_type=std_logic lab=VDD}
C {lab_pin.sym} 400 55 0 0 {name=p_X_T5A_vss sig_type=std_logic lab=VSS}
C {lab_pin.sym} 520 10 0 0 {name=p_X_T5_a sig_type=std_logic lab=R2B}
C {lab_pin.sym} 460 20 1 0 {name=p_X_T5_b sig_type=std_logic lab=M1_1}
C {lab_pin.sym} 560 -15 0 0 {name=p_X_T5_vdd sig_type=std_logic lab=VDD}
C {lab_pin.sym} 560 55 0 0 {name=p_X_T5_vss sig_type=std_logic lab=VSS}
C {lab_pin.sym} 360 100 0 0 {name=p_X_T6A_a sig_type=std_logic lab=T4_INT}
C {lab_pin.sym} 360 120 0 0 {name=p_X_T6A_b sig_type=std_logic lab=C2}
C {lab_pin.sym} 400 75 0 0 {name=p_X_T6A_vdd sig_type=std_logic lab=VDD}
C {lab_pin.sym} 400 145 0 0 {name=p_X_T6A_vss sig_type=std_logic lab=VSS}
C {lab_pin.sym} 520 100 0 0 {name=p_X_T6_a sig_type=std_logic lab=R2B}
C {lab_pin.sym} 450 110 1 0 {name=p_X_T6_b sig_type=std_logic lab=M1_2}
C {lab_pin.sym} 560 75 0 0 {name=p_X_T6_vdd sig_type=std_logic lab=VDD}
C {lab_pin.sym} 560 145 0 0 {name=p_X_T6_vss sig_type=std_logic lab=VSS}
C {lab_pin.sym} 360 190 0 0 {name=p_X_T7A_a sig_type=std_logic lab=T4_INT}
C {lab_pin.sym} 360 210 0 0 {name=p_X_T7A_b sig_type=std_logic lab=C3}
C {lab_pin.sym} 400 165 0 0 {name=p_X_T7A_vdd sig_type=std_logic lab=VDD}
C {lab_pin.sym} 400 235 0 0 {name=p_X_T7A_vss sig_type=std_logic lab=VSS}
C {lab_pin.sym} 520 190 0 0 {name=p_X_T7_a sig_type=std_logic lab=R2B}
C {lab_pin.sym} 450 200 1 0 {name=p_X_T7_b sig_type=std_logic lab=M1_3}
C {lab_pin.sym} 560 165 0 0 {name=p_X_T7_vdd sig_type=std_logic lab=VDD}
C {lab_pin.sym} 560 235 0 0 {name=p_X_T7_vss sig_type=std_logic lab=VSS}
C {lab_pin.sym} 360 310 0 0 {name=p_X_T9A_a sig_type=std_logic lab=T8_INT}
C {lab_pin.sym} 360 330 0 0 {name=p_X_T9A_b sig_type=std_logic lab=C1}
C {lab_pin.sym} 400 285 0 0 {name=p_X_T9A_vdd sig_type=std_logic lab=VDD}
C {lab_pin.sym} 400 355 0 0 {name=p_X_T9A_vss sig_type=std_logic lab=VSS}
C {lab_pin.sym} 520 310 0 0 {name=p_X_T9_a sig_type=std_logic lab=R3B}
C {lab_pin.sym} 450 320 1 0 {name=p_X_T9_b sig_type=std_logic lab=M2_1}
C {lab_pin.sym} 560 285 0 0 {name=p_X_T9_vdd sig_type=std_logic lab=VDD}
C {lab_pin.sym} 560 355 0 0 {name=p_X_T9_vss sig_type=std_logic lab=VSS}
C {lab_pin.sym} 360 400 0 0 {name=p_X_T10A_a sig_type=std_logic lab=T8_INT}
C {lab_pin.sym} 360 420 0 0 {name=p_X_T10A_b sig_type=std_logic lab=C2}
C {lab_pin.sym} 450 410 1 0 {name=p_X_T10A_y sig_type=std_logic lab=M2_2}
C {lab_pin.sym} 400 375 0 0 {name=p_X_T10A_vdd sig_type=std_logic lab=VDD}
C {lab_pin.sym} 400 445 0 0 {name=p_X_T10A_vss sig_type=std_logic lab=VSS}
C {lab_pin.sym} 520 400 0 0 {name=p_X_T10_a sig_type=std_logic lab=R3B}
C {lab_pin.sym} 560 375 0 0 {name=p_X_T10_vdd sig_type=std_logic lab=VDD}
C {lab_pin.sym} 560 445 0 0 {name=p_X_T10_vss sig_type=std_logic lab=VSS}
C {lab_pin.sym} 360 490 0 0 {name=p_X_T11A_a sig_type=std_logic lab=T8_INT}
C {lab_pin.sym} 360 510 0 0 {name=p_X_T11A_b sig_type=std_logic lab=C3}
C {lab_pin.sym} 450 500 1 0 {name=p_X_T11A_y sig_type=std_logic lab=M2_3}
C {lab_pin.sym} 400 465 0 0 {name=p_X_T11A_vdd sig_type=std_logic lab=VDD}
C {lab_pin.sym} 400 535 0 0 {name=p_X_T11A_vss sig_type=std_logic lab=VSS}
C {lab_pin.sym} 520 490 0 0 {name=p_X_T11_a sig_type=std_logic lab=R3B}
C {lab_pin.sym} 560 465 0 0 {name=p_X_T11_vdd sig_type=std_logic lab=VDD}
C {lab_pin.sym} 560 535 0 0 {name=p_X_T11_vss sig_type=std_logic lab=VSS}
C {lab_pin.sym} 360 610 0 0 {name=p_X_T13N_a sig_type=std_logic lab=T12_INT}
C {lab_pin.sym} 360 630 0 0 {name=p_X_T13N_b sig_type=std_logic lab=C1}
C {lab_pin.sym} 400 585 0 0 {name=p_X_T13N_vdd sig_type=std_logic lab=VDD}
C {lab_pin.sym} 400 655 0 0 {name=p_X_T13N_vss sig_type=std_logic lab=VSS}
C {lab_pin.sym} 470 620 1 0 {name=p_X_T13_a sig_type=std_logic lab=T13B}
C {lab_pin.sym} 560 590 0 0 {name=p_X_T13_vdd sig_type=std_logic lab=VDD}
C {lab_pin.sym} 560 650 0 0 {name=p_X_T13_vss sig_type=std_logic lab=VSS}
C {lab_pin.sym} 360 700 0 0 {name=p_X_T14N_a sig_type=std_logic lab=T12_INT}
C {lab_pin.sym} 360 720 0 0 {name=p_X_T14N_b sig_type=std_logic lab=C2}
C {lab_pin.sym} 400 675 0 0 {name=p_X_T14N_vdd sig_type=std_logic lab=VDD}
C {lab_pin.sym} 400 745 0 0 {name=p_X_T14N_vss sig_type=std_logic lab=VSS}
C {lab_pin.sym} 470 710 3 0 {name=p_X_T14_a sig_type=std_logic lab=T14B}
C {lab_pin.sym} 560 680 0 0 {name=p_X_T14_vdd sig_type=std_logic lab=VDD}
C {lab_pin.sym} 560 740 0 0 {name=p_X_T14_vss sig_type=std_logic lab=VSS}
C {lab_pin.sym} 360 790 0 0 {name=p_X_T15N_a sig_type=std_logic lab=T12_INT}
C {lab_pin.sym} 360 810 0 0 {name=p_X_T15N_b sig_type=std_logic lab=C3}
C {lab_pin.sym} 400 765 0 0 {name=p_X_T15N_vdd sig_type=std_logic lab=VDD}
C {lab_pin.sym} 400 835 0 0 {name=p_X_T15N_vss sig_type=std_logic lab=VSS}
C {lab_pin.sym} 490 800 3 0 {name=p_X_T15_a sig_type=std_logic lab=T15B}
C {lab_pin.sym} 560 770 0 0 {name=p_X_T15_vdd sig_type=std_logic lab=VDD}
C {lab_pin.sym} 560 830 0 0 {name=p_X_T15_vss sig_type=std_logic lab=VSS}
C {nor2.sym} 0 -200 0 0 {name=x1}
C {inv_1x.sym} 140 -200 0 0 {name=x2}
C {inv_1x.sym} 0 -100 0 0 {name=x3}
C {inv_1x.sym} 140 -100 0 0 {name=x4}
C {nand2.sym} 0 0 0 0 {name=x5}
C {inv_1x.sym} 140 0 0 0 {name=x6}
C {nor2.sym} 0 140 0 0 {name=x7}
C {inv_1x.sym} 140 140 0 0 {name=x8}
C {inv_1x.sym} 140 240 0 0 {name=x9}
C {inv_1x.sym} 0 240 0 0 {name=x10}
C {nand2.sym} 0 340 0 0 {name=x11}
C {inv_1x.sym} 140 340 0 0 {name=x12}
C {nor2.sym} 400 -280 0 0 {name=x13}
C {inv_1x.sym} 560 -280 0 0 {name=x14}
C {nor2.sym} 400 -190 0 0 {name=x15}
C {inv_1x.sym} 560 -190 0 0 {name=x16}
C {nor2.sym} 400 -100 0 0 {name=x17}
C {inv_1x.sym} 560 -100 0 0 {name=x18}
C {nand2.sym} 400 20 0 0 {name=x19}
C {nand2.sym} 560 20 0 0 {name=x20}
C {nand2.sym} 400 110 0 0 {name=x21}
C {nand2.sym} 560 110 0 0 {name=x22}
C {nand2.sym} 400 200 0 0 {name=x23}
C {nand2.sym} 560 200 0 0 {name=x24}
C {nand2.sym} 400 320 0 0 {name=x25}
C {nand2.sym} 560 320 0 0 {name=x26}
C {nand2.sym} 400 410 0 0 {name=x27}
C {nand2.sym} 560 410 0 0 {name=x28}
C {nand2.sym} 400 500 0 0 {name=x29}
C {nand2.sym} 560 500 0 0 {name=x30}
C {nand2.sym} 400 620 0 0 {name=x31}
C {inv_1x.sym} 560 620 0 0 {name=x32}
C {nand2.sym} 400 710 0 0 {name=x33}
C {inv_1x.sym} 560 710 0 0 {name=x34}
C {nand2.sym} 400 800 0 0 {name=x35}
C {inv_1x.sym} 560 800 0 0 {name=x36}
N 600 -280 780 -280 {lab=T1_INT}
N 860 -280 960 -280 {lab=T1_M}
N 1040 -280 1120 -280 {lab=T1}
C {inv_1x.sym} 820 -280 0 0 {name=XBUF1_1}
C {lab_pin.sym} 820 -310 0 0 {name=p_b1vdd_1 sig_type=std_logic lab=VDD}
C {lab_pin.sym} 820 -250 0 0 {name=p_b1vss_1 sig_type=std_logic lab=VSS}
C {inv_1x.sym} 1000 -280 0 0 {name=XBUF2_1}
C {lab_pin.sym} 1000 -310 0 0 {name=p_b2vdd_1 sig_type=std_logic lab=VDD}
C {lab_pin.sym} 1000 -250 0 0 {name=p_b2vss_1 sig_type=std_logic lab=VSS}
C {opin.sym} 1120 -280 0 0 {name=pin_T1 lab=T1}
N 600 -190 780 -190 {lab=T2_INT}
N 860 -190 960 -190 {lab=T2_M}
N 1040 -190 1120 -190 {lab=T2}
C {inv_1x.sym} 820 -190 0 0 {name=XBUF1_2}
C {lab_pin.sym} 820 -220 0 0 {name=p_b1vdd_2 sig_type=std_logic lab=VDD}
C {lab_pin.sym} 820 -160 0 0 {name=p_b1vss_2 sig_type=std_logic lab=VSS}
C {inv_1x.sym} 1000 -190 0 0 {name=XBUF2_2}
C {lab_pin.sym} 1000 -220 0 0 {name=p_b2vdd_2 sig_type=std_logic lab=VDD}
C {lab_pin.sym} 1000 -160 0 0 {name=p_b2vss_2 sig_type=std_logic lab=VSS}
C {opin.sym} 1120 -190 0 0 {name=pin_T2 lab=T2}
N 600 -100 780 -100 {lab=T3_INT}
N 860 -100 960 -100 {lab=T3_M}
N 1040 -100 1120 -100 {lab=T3}
C {inv_1x.sym} 820 -100 0 0 {name=XBUF1_3}
C {lab_pin.sym} 820 -130 0 0 {name=p_b1vdd_3 sig_type=std_logic lab=VDD}
C {lab_pin.sym} 820 -70 0 0 {name=p_b1vss_3 sig_type=std_logic lab=VSS}
C {inv_1x.sym} 1000 -100 0 0 {name=XBUF2_3}
C {lab_pin.sym} 1000 -130 0 0 {name=p_b2vdd_3 sig_type=std_logic lab=VDD}
C {lab_pin.sym} 1000 -70 0 0 {name=p_b2vss_3 sig_type=std_logic lab=VSS}
C {opin.sym} 1120 -100 0 0 {name=pin_T3 lab=T3}
N 600 20 780 20 {lab=T5_INT}
N 860 20 960 20 {lab=T5_M}
N 1040 20 1120 20 {lab=T5}
C {inv_1x.sym} 820 20 0 0 {name=XBUF1_5}
C {lab_pin.sym} 820 -10 0 0 {name=p_b1vdd_5 sig_type=std_logic lab=VDD}
C {lab_pin.sym} 820 50 0 0 {name=p_b1vss_5 sig_type=std_logic lab=VSS}
C {inv_1x.sym} 1000 20 0 0 {name=XBUF2_5}
C {lab_pin.sym} 1000 -10 0 0 {name=p_b2vdd_5 sig_type=std_logic lab=VDD}
C {lab_pin.sym} 1000 50 0 0 {name=p_b2vss_5 sig_type=std_logic lab=VSS}
C {opin.sym} 1120 20 0 0 {name=pin_T5 lab=T5}
N 600 110 780 110 {lab=T6_INT}
N 860 110 960 110 {lab=T6_M}
N 1040 110 1120 110 {lab=T6}
C {inv_1x.sym} 820 110 0 0 {name=XBUF1_6}
C {lab_pin.sym} 820 80 0 0 {name=p_b1vdd_6 sig_type=std_logic lab=VDD}
C {lab_pin.sym} 820 140 0 0 {name=p_b1vss_6 sig_type=std_logic lab=VSS}
C {inv_1x.sym} 1000 110 0 0 {name=XBUF2_6}
C {lab_pin.sym} 1000 80 0 0 {name=p_b2vdd_6 sig_type=std_logic lab=VDD}
C {lab_pin.sym} 1000 140 0 0 {name=p_b2vss_6 sig_type=std_logic lab=VSS}
C {opin.sym} 1120 110 0 0 {name=pin_T6 lab=T6}
N 600 200 780 200 {lab=T7_INT}
N 860 200 960 200 {lab=T7_M}
N 1040 200 1120 200 {lab=T7}
C {inv_1x.sym} 820 200 0 0 {name=XBUF1_7}
C {lab_pin.sym} 820 170 0 0 {name=p_b1vdd_7 sig_type=std_logic lab=VDD}
C {lab_pin.sym} 820 230 0 0 {name=p_b1vss_7 sig_type=std_logic lab=VSS}
C {inv_1x.sym} 1000 200 0 0 {name=XBUF2_7}
C {lab_pin.sym} 1000 170 0 0 {name=p_b2vdd_7 sig_type=std_logic lab=VDD}
C {lab_pin.sym} 1000 230 0 0 {name=p_b2vss_7 sig_type=std_logic lab=VSS}
C {opin.sym} 1120 200 0 0 {name=pin_T7 lab=T7}
N 600 320 780 320 {lab=T9_INT}
N 860 320 960 320 {lab=T9_M}
N 1040 320 1120 320 {lab=T9}
C {inv_1x.sym} 820 320 0 0 {name=XBUF1_9}
C {lab_pin.sym} 820 290 0 0 {name=p_b1vdd_9 sig_type=std_logic lab=VDD}
C {lab_pin.sym} 820 350 0 0 {name=p_b1vss_9 sig_type=std_logic lab=VSS}
C {inv_1x.sym} 1000 320 0 0 {name=XBUF2_9}
C {lab_pin.sym} 1000 290 0 0 {name=p_b2vdd_9 sig_type=std_logic lab=VDD}
C {lab_pin.sym} 1000 350 0 0 {name=p_b2vss_9 sig_type=std_logic lab=VSS}
C {opin.sym} 1120 320 0 0 {name=pin_T9 lab=T9}
N 600 410 780 410 {lab=T10_INT}
N 860 410 960 410 {lab=T10_M}
N 1040 410 1120 410 {lab=T10}
C {inv_1x.sym} 820 410 0 0 {name=XBUF1_10}
C {lab_pin.sym} 820 380 0 0 {name=p_b1vdd_10 sig_type=std_logic lab=VDD}
C {lab_pin.sym} 820 440 0 0 {name=p_b1vss_10 sig_type=std_logic lab=VSS}
C {inv_1x.sym} 1000 410 0 0 {name=XBUF2_10}
C {lab_pin.sym} 1000 380 0 0 {name=p_b2vdd_10 sig_type=std_logic lab=VDD}
C {lab_pin.sym} 1000 440 0 0 {name=p_b2vss_10 sig_type=std_logic lab=VSS}
C {opin.sym} 1120 410 0 0 {name=pin_T10 lab=T10}
N 600 500 780 500 {lab=T11_INT}
N 860 500 960 500 {lab=T11_M}
N 1040 500 1120 500 {lab=T11}
C {inv_1x.sym} 820 500 0 0 {name=XBUF1_11}
C {lab_pin.sym} 820 470 0 0 {name=p_b1vdd_11 sig_type=std_logic lab=VDD}
C {lab_pin.sym} 820 530 0 0 {name=p_b1vss_11 sig_type=std_logic lab=VSS}
C {inv_1x.sym} 1000 500 0 0 {name=XBUF2_11}
C {lab_pin.sym} 1000 470 0 0 {name=p_b2vdd_11 sig_type=std_logic lab=VDD}
C {lab_pin.sym} 1000 530 0 0 {name=p_b2vss_11 sig_type=std_logic lab=VSS}
C {opin.sym} 1120 500 0 0 {name=pin_T11 lab=T11}
N 600 620 780 620 {lab=T13_INT}
N 860 620 960 620 {lab=T13_M}
N 1040 620 1120 620 {lab=T13}
C {inv_1x.sym} 820 620 0 0 {name=XBUF1_13}
C {lab_pin.sym} 820 590 0 0 {name=p_b1vdd_13 sig_type=std_logic lab=VDD}
C {lab_pin.sym} 820 650 0 0 {name=p_b1vss_13 sig_type=std_logic lab=VSS}
C {inv_1x.sym} 1000 620 0 0 {name=XBUF2_13}
C {lab_pin.sym} 1000 590 0 0 {name=p_b2vdd_13 sig_type=std_logic lab=VDD}
C {lab_pin.sym} 1000 650 0 0 {name=p_b2vss_13 sig_type=std_logic lab=VSS}
C {opin.sym} 1120 620 0 0 {name=pin_T13 lab=T13}
N 600 710 780 710 {lab=T14_INT}
N 860 710 960 710 {lab=T14_M}
N 1040 710 1120 710 {lab=T14}
C {inv_1x.sym} 820 710 0 0 {name=XBUF1_14}
C {lab_pin.sym} 820 680 0 0 {name=p_b1vdd_14 sig_type=std_logic lab=VDD}
C {lab_pin.sym} 820 740 0 0 {name=p_b1vss_14 sig_type=std_logic lab=VSS}
C {inv_1x.sym} 1000 710 0 0 {name=XBUF2_14}
C {lab_pin.sym} 1000 680 0 0 {name=p_b2vdd_14 sig_type=std_logic lab=VDD}
C {lab_pin.sym} 1000 740 0 0 {name=p_b2vss_14 sig_type=std_logic lab=VSS}
C {opin.sym} 1120 710 0 0 {name=pin_T14 lab=T14}
N 600 800 780 800 {lab=T15_INT}
N 860 800 960 800 {lab=T15_M}
N 1040 800 1120 800 {lab=T15}
C {inv_1x.sym} 820 800 0 0 {name=XBUF1_15}
C {lab_pin.sym} 820 770 0 0 {name=p_b1vdd_15 sig_type=std_logic lab=VDD}
C {lab_pin.sym} 820 830 0 0 {name=p_b1vss_15 sig_type=std_logic lab=VSS}
C {inv_1x.sym} 1000 800 0 0 {name=XBUF2_15}
C {lab_pin.sym} 1000 770 0 0 {name=p_b2vdd_15 sig_type=std_logic lab=VDD}
C {lab_pin.sym} 1000 830 0 0 {name=p_b2vss_15 sig_type=std_logic lab=VSS}
C {opin.sym} 1120 800 0 0 {name=pin_T15 lab=T15}
C {lab_pin.sym} 780 900 0 0 {name=p_b1a_4 sig_type=std_logic lab=T4_INT}
N 860 900 960 900 {lab=T4_M}
N 1040 900 1120 900 {lab=T4}
C {inv_1x.sym} 820 900 0 0 {name=XBUF1_4}
C {lab_pin.sym} 820 870 0 0 {name=p_b1vdd_4 sig_type=std_logic lab=VDD}
C {lab_pin.sym} 820 930 0 0 {name=p_b1vss_4 sig_type=std_logic lab=VSS}
C {inv_1x.sym} 1000 900 0 0 {name=XBUF2_4}
C {lab_pin.sym} 1000 870 0 0 {name=p_b2vdd_4 sig_type=std_logic lab=VDD}
C {lab_pin.sym} 1000 930 0 0 {name=p_b2vss_4 sig_type=std_logic lab=VSS}
C {opin.sym} 1120 900 0 0 {name=pin_T4 lab=T4}
C {lab_pin.sym} 780 990 0 0 {name=p_b1a_8 sig_type=std_logic lab=T8_INT}
N 860 990 960 990 {lab=T8_M}
N 1040 990 1120 990 {lab=T8}
C {inv_1x.sym} 820 990 0 0 {name=XBUF1_8}
C {lab_pin.sym} 820 960 0 0 {name=p_b1vdd_8 sig_type=std_logic lab=VDD}
C {lab_pin.sym} 820 1020 0 0 {name=p_b1vss_8 sig_type=std_logic lab=VSS}
C {inv_1x.sym} 1000 990 0 0 {name=XBUF2_8}
C {lab_pin.sym} 1000 960 0 0 {name=p_b2vdd_8 sig_type=std_logic lab=VDD}
C {lab_pin.sym} 1000 1020 0 0 {name=p_b2vss_8 sig_type=std_logic lab=VSS}
C {opin.sym} 1120 990 0 0 {name=pin_T8 lab=T8}
C {lab_pin.sym} 780 1080 0 0 {name=p_b1a_12 sig_type=std_logic lab=T12_INT}
N 860 1080 960 1080 {lab=T12_M}
N 1040 1080 1120 1080 {lab=T12}
C {inv_1x.sym} 820 1080 0 0 {name=XBUF1_12}
C {lab_pin.sym} 820 1050 0 0 {name=p_b1vdd_12 sig_type=std_logic lab=VDD}
C {lab_pin.sym} 820 1110 0 0 {name=p_b1vss_12 sig_type=std_logic lab=VSS}
C {inv_1x.sym} 1000 1080 0 0 {name=XBUF2_12}
C {lab_pin.sym} 1000 1050 0 0 {name=p_b2vdd_12 sig_type=std_logic lab=VDD}
C {lab_pin.sym} 1000 1110 0 0 {name=p_b2vss_12 sig_type=std_logic lab=VSS}
C {opin.sym} 1120 1080 0 0 {name=pin_T12 lab=T12}
