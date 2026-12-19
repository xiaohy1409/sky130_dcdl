v {xschem version=3.4.8RC file_version=1.3}
G {}
K {}
V {}
S {}
F {}
E {}
N -60 -230 -60 -130 {lab=IN_RAW}
N -100 -180 -60 -180 {lab=IN_RAW}
N -20 -200 -20 -160 {lab=#net1}
N -20 -180 40 -180 {lab=#net1}
N -20 -260 10 -260 {lab=VDD}
N -20 -230 10 -230 {lab=VDD}
N 10 -260 10 -230 {lab=VDD}
N -20 -100 10 -100 {lab=VSS}
N -20 -130 10 -130 {lab=VSS}
N 10 -130 10 -100 {lab=VSS}
N 100 -230 100 -130 {lab=#net1}
N 60 -180 100 -180 {lab=#net1}
N 140 -200 140 -160 {lab=IN}
N 140 -180 200 -180 {lab=IN}
N 140 -260 170 -260 {lab=VDD}
N 140 -230 170 -230 {lab=VDD}
N 170 -260 170 -230 {lab=VDD}
N 140 -100 170 -100 {lab=VSS}
N 140 -130 170 -130 {lab=VSS}
N 170 -130 170 -100 {lab=VSS}
N 40 -180 60 -180 {lab=#net1}
N 660 -230 660 -130 {lab=OUT}
N 620 -180 660 -180 {lab=OUT}
N 700 -200 700 -160 {lab=OUT_LOAD}
N 700 -180 760 -180 {lab=OUT_LOAD}
N 700 -260 730 -260 {lab=VDD}
N 700 -230 730 -230 {lab=VDD}
N 730 -260 730 -230 {lab=VDD}
N 700 -100 730 -100 {lab=VSS}
N 700 -130 730 -130 {lab=VSS}
N 730 -130 730 -100 {lab=VSS}
N -190 -60 -190 140 {lab=A0}
N -190 -60 280 -60 {lab=A0}
N -120 -30 -120 140 {lab=A1}
N -120 -40 -120 -30 {lab=A1}
N -120 -40 280 -40 {lab=A1}
N -50 -20 -50 140 {lab=A2}
N -50 -20 280 -20 {lab=A2}
N 20 0 20 140 {lab=A3}
N 20 0 280 0 {lab=A3}
N 90 20 90 140 {lab=A4}
N 90 20 280 20 {lab=A4}
N 160 40 160 140 {lab=A5}
N 160 40 280 40 {lab=A5}
N 230 60 230 140 {lab=A6}
N 230 60 280 60 {lab=A6}
N 200 -180 260 -180 {lab=IN}
N 260 -180 260 -100 {lab=IN}
N 260 -100 280 -100 {lab=IN}
C {lab_pin.sym} 260 -100 0 0 {name=p_in sig_type=std_logic lab=IN}
C {lab_pin.sym} 520 -100 2 0 {name=p_out sig_type=std_logic lab=OUT}
C {lab_pin.sym} 400 -160 1 0 {name=p_vdd sig_type=std_logic lab=VDD}
C {lab_pin.sym} 400 160 0 0 {name=p_vss sig_type=std_logic lab=VSS}
C {sky130_fd_pr/pfet_01v8.sym} -40 -230 0 0 {name=MP_IN1
W=40.0
L=0.15
nf=40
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
C {sky130_fd_pr/nfet_01v8.sym} -40 -130 0 0 {name=MN_IN1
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
model=nfet_01v8
spiceprefix=X
}
C {lab_pin.sym} 10 -260 1 0 {name=pvdd_IN1 sig_type=std_logic lab=VDD}
C {lab_pin.sym} -10 -100 3 0 {name=pvss_IN1 sig_type=std_logic lab=VSS}
C {sky130_fd_pr/pfet_01v8.sym} 120 -230 0 0 {name=MP_IN2
W=30.0
L=0.15
nf=30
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
C {sky130_fd_pr/nfet_01v8.sym} 120 -130 0 0 {name=MN_IN2
W=12.0
L=0.15
nf=12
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
C {lab_pin.sym} 170 -260 1 0 {name=pvdd_IN2 sig_type=std_logic lab=VDD}
C {lab_pin.sym} 150 -100 3 0 {name=pvss_IN2 sig_type=std_logic lab=VSS}
C {lab_pin.sym} -100 -180 0 0 {name=p_inraw sig_type=std_logic lab=IN_RAW}
C {sky130_fd_pr/pfet_01v8.sym} 680 -230 0 0 {name=MP_LOAD
W=40.0
L=0.15
nf=40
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
C {sky130_fd_pr/nfet_01v8.sym} 680 -130 0 0 {name=MN_LOAD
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
model=nfet_01v8
spiceprefix=X
}
C {lab_pin.sym} 730 -260 1 0 {name=pvdd_LOAD sig_type=std_logic lab=VDD}
C {lab_pin.sym} 720 -100 3 0 {name=pvss_LOAD sig_type=std_logic lab=VSS}
C {lab_pin.sym} 620 -180 0 0 {name=p_out_ld sig_type=std_logic lab=OUT}
C {lab_pin.sym} 760 -180 2 0 {name=p_outld sig_type=std_logic lab=OUT_LOAD}
C {vsource.sym} -260 -180 0 0 {name=VIN value="PULSE(0 1.8 0.25n 40p 40p 0.6n 1.6n)" savecurrent=false}
C {lab_pin.sym} -260 -210 0 0 {name=p_vin sig_type=std_logic lab=IN_RAW}
C {gnd.sym} -260 -150 0 0 {name=g_vin lab=0}
C {vsource.sym} -260 -60 0 0 {name=VDD value=1.8 savecurrent=false}
C {lab_pin.sym} -260 -90 0 0 {name=p_vdd_src sig_type=std_logic lab=VDD}
C {gnd.sym} -260 -30 0 0 {name=g_vdd lab=0}
C {vsource.sym} -260 40 0 0 {name=VVSS value=0 savecurrent=false}
C {lab_pin.sym} -260 10 0 0 {name=p_vss_src sig_type=std_logic lab=VSS}
C {gnd.sym} -260 70 0 0 {name=g_vss lab=0}
C {vsource.sym} -190 170 0 0 {name=VA0 value=0 savecurrent=false}
C {lab_pin.sym} -190 140 0 0 {name=ps_A0 sig_type=std_logic lab=A0}
C {gnd.sym} -190 200 0 0 {name=g_A0 lab=0}
C {vsource.sym} -120 170 0 0 {name=VA1 value=0 savecurrent=false}
C {lab_pin.sym} -120 140 0 0 {name=ps_A1 sig_type=std_logic lab=A1}
C {gnd.sym} -120 200 0 0 {name=g_A1 lab=0}
C {vsource.sym} -50 170 0 0 {name=VA2 value=0 savecurrent=false}
C {lab_pin.sym} -50 140 0 0 {name=ps_A2 sig_type=std_logic lab=A2}
C {gnd.sym} -50 200 0 0 {name=g_A2 lab=0}
C {vsource.sym} 20 170 0 0 {name=VA3 value=0 savecurrent=false}
C {lab_pin.sym} 20 140 0 0 {name=ps_A3 sig_type=std_logic lab=A3}
C {gnd.sym} 20 200 0 0 {name=g_A3 lab=0}
C {vsource.sym} 90 170 0 0 {name=VA4 value=0 savecurrent=false}
C {lab_pin.sym} 90 140 0 0 {name=ps_A4 sig_type=std_logic lab=A4}
C {gnd.sym} 90 200 0 0 {name=g_A4 lab=0}
C {vsource.sym} 160 170 0 0 {name=VA5 value=0 savecurrent=false}
C {lab_pin.sym} 160 140 0 0 {name=ps_A5 sig_type=std_logic lab=A5}
C {gnd.sym} 160 200 0 0 {name=g_A5 lab=0}
C {vsource.sym} 230 170 0 0 {name=VA6 value=0 savecurrent=false}
C {lab_pin.sym} 230 140 0 0 {name=ps_A6 sig_type=std_logic lab=A6}
C {gnd.sym} 230 200 0 0 {name=g_A6 lab=0}
C {code.sym} -70 300 0 0 {
name=TT_MODELS
only_toplevel=true
format="tcleval( @value )"
value="
.lib $::SKYWATER_MODELS/sky130.lib.spice tt
"
spice_ignore=false
}
C {code_shown.sym} 190 300 0 0 {name=SIM_SCRIPT only_toplevel=true value="
.temp 27
.option rshunt=1e12 reltol=1e-4
.tran 1p 1.45n 0 3p

.control
set numdgt=12
set filetype=binary
save v(IN) v(OUT)

setcs datfile = "../results/dcdl_7bit_128codes_tt.dat"
setcs rawfile = "../results/dcdl_7bit_128codes_tt.raw"

echo code b6 b5 b4 b3 b2 b1 b0 tp_rise_ps tp_fall_ps > $datfile
unset appendwrite
set first = 1

foreach b6 0 1
 foreach b5 0 1
  foreach b4 0 1
   foreach b3 0 1
    foreach b2 0 1
     foreach b1 0 1
      foreach b0 0 1

       let va0 = 1.8 * $b0
       let va1 = 1.8 * $b1
       let va2 = 1.8 * $b2
       let va3 = 1.8 * $b3
       let va4 = 1.8 * $b4
       let va5 = 1.8 * $b5
       let va6 = 1.8 * $b6

       alter VA0 dc = $&va0
       alter VA1 dc = $&va1
       alter VA2 dc = $&va2
       alter VA3 dc = $&va3
       alter VA4 dc = $&va4
       alter VA5 dc = $&va5
       alter VA6 dc = $&va6

       run

       let code = 64*$b6 + 32*$b5 + 16*$b4 + 8*$b3 + 4*$b2 + 2*$b1 + $b0

       * Save v(IN) once (code 0) + unique vout_<code> for all 128 codes into .raw for GAW
       let vout_$&code = v(OUT)
       if $first = 1
         write $rawfile v(IN) vout_$&code
         set appendwrite
         set first = 0
       else
         write $rawfile vout_$&code
       end

       meas tran tr TRIG v(IN) VAL=0.9 RISE=1 TARG v(OUT) VAL=0.9 RISE=1
       meas tran tf TRIG v(IN) VAL=0.9 FALL=1 TARG v(OUT) VAL=0.9 FALL=1
       let tr_ps = tr * 1e12
       let tf_ps = tf * 1e12

       echo $&code $b6 $b5 $b4 $b3 $b2 $b1 $b0 $&tr_ps $&tf_ps >> $datfile

       destroy all

      end
     end
    end
   end
  end
 end
end

echo FULL 128-CODE SWEEP COMPLETED (DAT + GAW RAW SAVED)
.endc
"}
C {dcdl_7bit_specB.sym} 400 0 0 0 {name=x1}
