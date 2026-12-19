v {xschem version=3.4.8RC file_version=1.3}
G {}
K {}
V {}
S {}
F {}
E {}
C {decoder_4to15.sym} 200 0 0 0 {name=XDEC}
C {lab_pin.sym} 200 -200 0 0 {name=p_vdd sig_type=std_logic lab=VDD}
C {lab_pin.sym} 200 200 0 0 {name=p_vss sig_type=std_logic lab=VSS}
C {lab_pin.sym} 100 -60 0 0 {name=pd_B3 sig_type=std_logic lab=B3}
C {vsource.sym} -200 260 0 0 {name=VB3 value=0 savecurrent=false}
C {lab_pin.sym} -200 230 0 0 {name=ps_B3 sig_type=std_logic lab=B3}
C {gnd.sym} -200 290 0 0 {name=g_B3 lab=0}
C {lab_pin.sym} 100 -20 0 0 {name=pd_B2 sig_type=std_logic lab=B2}
C {vsource.sym} -130 260 0 0 {name=VB2 value=0 savecurrent=false}
C {lab_pin.sym} -130 230 0 0 {name=ps_B2 sig_type=std_logic lab=B2}
C {gnd.sym} -130 290 0 0 {name=g_B2 lab=0}
C {lab_pin.sym} 100 20 0 0 {name=pd_B1 sig_type=std_logic lab=B1}
C {vsource.sym} -60 260 0 0 {name=VB1 value=0 savecurrent=false}
C {lab_pin.sym} -60 230 0 0 {name=ps_B1 sig_type=std_logic lab=B1}
C {gnd.sym} -60 290 0 0 {name=g_B1 lab=0}
C {lab_pin.sym} 100 60 0 0 {name=pd_B0 sig_type=std_logic lab=B0}
C {vsource.sym} 10 260 0 0 {name=VB0 value=0 savecurrent=false}
C {lab_pin.sym} 10 230 0 0 {name=ps_B0 sig_type=std_logic lab=B0}
C {gnd.sym} 10 290 0 0 {name=g_B0 lab=0}
C {lab_pin.sym} 300 -140 0 0 {name=pd_T1 sig_type=std_logic lab=T1}
C {lab_pin.sym} 300 -120 0 0 {name=pd_T2 sig_type=std_logic lab=T2}
C {lab_pin.sym} 300 -100 0 0 {name=pd_T3 sig_type=std_logic lab=T3}
C {lab_pin.sym} 300 -80 0 0 {name=pd_T4 sig_type=std_logic lab=T4}
C {lab_pin.sym} 300 -60 0 0 {name=pd_T5 sig_type=std_logic lab=T5}
C {lab_pin.sym} 300 -40 0 0 {name=pd_T6 sig_type=std_logic lab=T6}
C {lab_pin.sym} 300 -20 0 0 {name=pd_T7 sig_type=std_logic lab=T7}
C {lab_pin.sym} 300 0 0 0 {name=pd_T8 sig_type=std_logic lab=T8}
C {lab_pin.sym} 300 20 0 0 {name=pd_T9 sig_type=std_logic lab=T9}
C {lab_pin.sym} 300 40 0 0 {name=pd_T10 sig_type=std_logic lab=T10}
C {lab_pin.sym} 300 60 0 0 {name=pd_T11 sig_type=std_logic lab=T11}
C {lab_pin.sym} 300 80 0 0 {name=pd_T12 sig_type=std_logic lab=T12}
C {lab_pin.sym} 300 100 0 0 {name=pd_T13 sig_type=std_logic lab=T13}
C {lab_pin.sym} 300 120 0 0 {name=pd_T14 sig_type=std_logic lab=T14}
C {lab_pin.sym} 300 140 0 0 {name=pd_T15 sig_type=std_logic lab=T15}
C {vsource.sym} -200 0 0 0 {name=VDD value=1.8 savecurrent=false}
C {lab_pin.sym} -200 -30 0 0 {name=ps_vdd sig_type=std_logic lab=VDD}
C {gnd.sym} -200 30 0 0 {name=g_vdd lab=0}
C {vsource.sym} -200 120 0 0 {name=VVSS value=0 savecurrent=false}
C {lab_pin.sym} -200 90 0 0 {name=ps_vss sig_type=std_logic lab=VSS}
C {gnd.sym} -200 150 0 0 {name=g_vss lab=0}
C {code.sym} -200 380 0 0 {
name=TT_MODELS
only_toplevel=true
format="tcleval( @value )"
value="
.lib $::SKYWATER_MODELS/sky130.lib.spice tt
"
spice_ignore=false
}
C {code_shown.sym} 40 380 0 0 {name=SIM_SCRIPT only_toplevel=true value="
.temp 27
.option rshunt=1e12
.control
echo code T15 T14 T13 T12 T11 T10 T9 T8 T7 T6 T5 T4 T3 T2 T1 > "../results/decoder_4to15_verify.dat"
foreach b3 0 1
 foreach b2 0 1
  foreach b1 0 1
   foreach b0 0 1
    let v3 = 1.8 * $b3
    let v2 = 1.8 * $b2
    let v1 = 1.8 * $b1
    let v0 = 1.8 * $b0
    alter VB3 dc = $&v3
    alter VB2 dc = $&v2
    alter VB1 dc = $&v1
    alter VB0 dc = $&v0
    op
    let code = 8*$b3 + 4*$b2 + 2*$b1 + $b0
    let o1  = v(T1)  > 0.9
    let o2  = v(T2)  > 0.9
    let o3  = v(T3)  > 0.9
    let o4  = v(T4)  > 0.9
    let o5  = v(T5)  > 0.9
    let o6  = v(T6)  > 0.9
    let o7  = v(T7)  > 0.9
    let o8  = v(T8)  > 0.9
    let o9  = v(T9)  > 0.9
    let o10 = v(T10) > 0.9
    let o11 = v(T11) > 0.9
    let o12 = v(T12) > 0.9
    let o13 = v(T13) > 0.9
    let o14 = v(T14) > 0.9
    let o15 = v(T15) > 0.9
    echo $&code $&o15 $&o14 $&o13 $&o12 $&o11 $&o10 $&o9 $&o8 $&o7 $&o6 $&o5 $&o4 $&o3 $&o2 $&o1 >> "../results/decoder_4to15_verify.dat"
   end
  end
 end
end
quit
.endc
"}
