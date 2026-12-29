read_lef /home/ubuntu/.ciel/sky130A/libs.ref/sky130_fd_sc_hd/techlef/sky130_fd_sc_hd__nom.tlef
read_lef /home/ubuntu/.ciel/sky130A/libs.ref/sky130_fd_sc_hd/lef/sky130_fd_sc_hd.lef
read_def /home/ubuntu/GitHub/sky130-current-dac/.loom/worktrees/issue-7/flow/results/dac_digital.def
read_liberty /home/ubuntu/.ciel/sky130A/libs.ref/sky130_fd_sc_hd/lib/sky130_fd_sc_hd__tt_025C_1v80.lib
set_cmd_units -time ns -capacitance pF
create_clock -name clk -period 10.0 [get_ports clk]
set_propagated_clock [get_clocks clk]
set klt_ports_by_name [dict create]
foreach klt_port [concat [all_inputs] [all_outputs]] {
    dict set klt_ports_by_name [get_full_name $klt_port] $klt_port
}
proc klt_port_problem {klt_name klt_allowed} {
    global klt_ports_by_name
    if {![dict exists $klt_ports_by_name $klt_name]} { return not_found }
    set klt_port [dict get $klt_ports_by_name $klt_name]
    set klt_dir [get_property $klt_port direction]
    if {[lsearch -exact $klt_allowed $klt_dir] < 0} {
        return "direction_$klt_dir"
    }
    return ""
}
set klt_port_errors {}
foreach {klt_side klt_name klt_allowed} [list ] {
    set klt_problem [klt_port_problem $klt_name $klt_allowed]
    if {$klt_problem ne ""} {
        lappend klt_port_errors [list $klt_side $klt_name $klt_problem]
    }
}
puts "===KLT_STA_PORT_CHECK_BEGIN==="
foreach klt_err $klt_port_errors {
    puts "[lindex $klt_err 0]\t[lindex $klt_err 1]\t[lindex $klt_err 2]"
}
puts "===KLT_STA_PORT_CHECK_END==="
if {[llength $klt_port_errors] > 0} {
    exit 3
}
set klt_clock_port [get_ports clk]
set klt_non_clock_inputs [lsearch -inline -all -not -exact [all_inputs] $klt_clock_port]
set_input_delay 3.0 -clock clk $klt_non_clock_inputs
set_output_delay 3.0 -clock clk [all_outputs]
set klt_transition_clock_port [get_ports clk]
set klt_transition_candidates [lsearch -inline -all -not -exact [all_inputs] $klt_transition_clock_port]
set klt_transition_mapped [list ]
set klt_transition_default_ports {}
foreach klt_port $klt_transition_candidates {
    if {[lsearch -exact $klt_transition_mapped [get_full_name $klt_port]] < 0} {
        lappend klt_transition_default_ports $klt_port
    }
}
if {[llength $klt_transition_default_ports] > 0} {
    set_input_transition 0.1 $klt_transition_default_ports
}
set_driving_cell -lib_cell sky130_fd_sc_hd__buf_2 -pin X -from_pin A [get_ports clk]
set klt_load_mapped [list ]
set klt_load_default_ports {}
foreach klt_port [all_outputs] {
    if {[lsearch -exact $klt_load_mapped [get_full_name $klt_port]] < 0} {
        lappend klt_load_default_ports $klt_port
    }
}
if {[llength $klt_load_default_ports] > 0} {
    set_load 0.02 $klt_load_default_ports
}
set klt_spef_nets [list {VDD} {VSS} {b_q[0]} {b_q[1]} {b_q[2]} {b_q[3]} {clk} {clknet_0_clk} {clknet_3_0__leaf_clk} {clknet_3_1__leaf_clk} {clknet_3_2__leaf_clk} {clknet_3_3__leaf_clk} {clknet_3_4__leaf_clk} {clknet_3_5__leaf_clk} {clknet_3_6__leaf_clk} {clknet_3_7__leaf_clk} {din[0]} {din[1]} {din[2]} {din[3]} {din[4]} {din[5]} {din[6]} {din[7]} {din[8]} {din[9]} {t_d[0]} {t_d[10]} {t_d[11]} {t_d[12]} {t_d[13]} {t_d[14]} {t_d[15]} {t_d[16]} {t_d[17]} {t_d[18]} {t_d[19]} {t_d[1]} {t_d[20]} {t_d[21]} {t_d[22]} {t_d[23]} {t_d[24]} {t_d[25]} {t_d[26]} {t_d[27]} {t_d[28]} {t_d[29]} {t_d[2]} {t_d[30]} {t_d[32]} {t_d[33]} {t_d[34]} {t_d[35]} {t_d[36]} {t_d[37]} {t_d[38]} {t_d[39]} {t_d[3]} {t_d[40]} {t_d[41]} {t_d[42]} {t_d[43]} {t_d[44]} {t_d[45]} {t_d[46]} {t_d[47]} {t_d[48]} {t_d[49]} {t_d[4]} {t_d[50]} {t_d[51]} {t_d[52]} {t_d[53]} {t_d[54]} {t_d[55]} {t_d[56]} {t_d[57]} {t_d[58]} {t_d[59]} {t_d[5]} {t_d[60]} {t_d[61]} {t_d[62]} {t_d[6]} {t_d[7]} {t_d[8]} {t_d[9]} {t_q[0]} {t_q[10]} {t_q[11]} {t_q[12]} {t_q[13]} {t_q[14]} {t_q[15]} {t_q[16]} {t_q[17]} {t_q[18]} {t_q[19]} {t_q[1]} {t_q[20]} {t_q[21]} {t_q[22]} {t_q[23]} {t_q[24]} {t_q[25]} {t_q[26]} {t_q[27]} {t_q[28]} {t_q[29]} {t_q[2]} {t_q[30]} {t_q[31]} {t_q[32]} {t_q[33]} {t_q[34]} {t_q[35]} {t_q[36]} {t_q[37]} {t_q[38]} {t_q[39]} {t_q[3]} {t_q[40]} {t_q[41]} {t_q[42]} {t_q[43]} {t_q[44]} {t_q[45]} {t_q[46]} {t_q[47]} {t_q[48]} {t_q[49]} {t_q[4]} {t_q[50]} {t_q[51]} {t_q[52]} {t_q[53]} {t_q[54]} {t_q[55]} {t_q[56]} {t_q[57]} {t_q[58]} {t_q[59]} {t_q[5]} {t_q[60]} {t_q[61]} {t_q[62]} {t_q[6]} {t_q[7]} {t_q[8]} {t_q[9]} {u_dec/_000_} {u_dec/_001_} {u_dec/_002_} {u_dec/_003_} {u_dec/_004_} {u_dec/_006_} {u_dec/_009_} {u_dec/_010_} {u_dec/_011_} {u_dec/_012_} {u_dec/_014_} {u_dec/_015_} {u_dec/_016_} {u_dec/_017_} {u_dec/_018_} {u_dec/_019_} {u_dec/_020_} {u_dec/_021_} {u_dec/_022_} {u_dec/_023_} {u_dec/_025_} {u_dec/_026_} {u_dec/_027_} {u_dec/_028_} {u_dec/_029_} {u_dec/_030_} {u_dec/_031_} {u_dec/_033_} {u_dec/_034_} {u_dec/_035_} {u_dec/_036_} {u_dec/_037_} {u_dec/_038_} {u_dec/_039_} {u_dec/_040_} {u_dec/net10} {u_dec/net11} {u_dec/net12} {u_dec/net7} {u_dec/net8} {u_dec/net9}]
foreach klt_spef_net $klt_spef_nets {
    set klt_spef_have($klt_spef_net) 1
}
set klt_design_total 0
set klt_design_annotated 0
set klt_design_exempt 0
set klt_design_missing {}
set klt_design_missing_limit 20
foreach klt_design_net [get_nets -quiet *] {
    set klt_design_name [get_full_name $klt_design_net]
    set klt_design_have($klt_design_name) 1
    if {![catch {
        set klt_pins [get_pins -quiet -of_objects $klt_design_net]
        set klt_ports [get_ports -quiet -of_objects $klt_design_net]
        catch {[sta::sta_to_db_net $klt_design_net] getSigType} klt_sig
        if {$klt_sig in {POWER GROUND}} {
            set klt_exempt supply
        } elseif {(([llength $klt_pins] == 0
                && [[sta::sta_to_db_net $klt_design_net] getTermCount] == 0)
            || ([llength $klt_pins] == 1
            && [get_property [lindex $klt_pins 0] direction] eq "output"))
            && [llength $klt_ports] == 0} {
            set klt_exempt driver_only
        } elseif {[llength $klt_pins] == 0 && [llength $klt_ports] == 1
            && [sta::is_object [lindex $klt_ports 0]]
            && [get_property [lindex $klt_ports 0] direction] eq "input"
            && [[sta::sta_to_db_net $klt_design_net] getITermCount] == 0} {
            set klt_exempt loadless_input
        } else {
            set klt_exempt ""
        }
        set klt_exempt
    } klt_exempt_reason] && $klt_exempt_reason ne ""} {
        if {![info exists klt_design_exempt]} {set klt_design_exempt 0}
        incr klt_design_exempt
        continue
    }
    incr klt_design_total
    if {[info exists klt_spef_have($klt_design_name)]} {
        incr klt_design_annotated
    } elseif {[llength $klt_design_missing] < $klt_design_missing_limit} {
        lappend klt_design_missing $klt_design_name
    }
}
set klt_spef_annotated 0
foreach klt_spef_net $klt_spef_nets {
    if {[info exists klt_design_have($klt_spef_net)]} {
        incr klt_spef_annotated
    }
}
puts "===KLT_STA_SPEF_NET_CHECK_BEGIN==="
puts "$klt_spef_annotated [llength $klt_spef_nets]"
puts "$klt_design_annotated $klt_design_total"
puts "===KLT_STA_SPEF_NET_CHECK_END==="
puts "===KLT_STA_SPEF_MISSING_NETS_BEGIN==="
foreach klt_missing_net $klt_design_missing {
    puts $klt_missing_net
}
puts "===KLT_STA_SPEF_MISSING_NETS_END==="
puts "===KLT_STA_SPEF_EXEMPT_NETS_BEGIN==="
puts "$klt_design_exempt"
puts "===KLT_STA_SPEF_EXEMPT_NETS_END==="
puts "===KLT_STA_DELAY_PRE_BEGIN==="
report_checks -path_delay min_max -digits 6 -unconstrained
puts "===KLT_STA_DELAY_PRE_END==="
puts "===KLT_STA_SPEF_READ_BEGIN==="
read_spef /home/ubuntu/GitHub/sky130-current-dac/.loom/worktrees/issue-7/flow/results/dac_digital.spef
puts "===KLT_STA_SPEF_READ_END==="
puts "===KLT_STA_DELAY_POST_BEGIN==="
report_checks -path_delay min_max -digits 6 -unconstrained
puts "===KLT_STA_DELAY_POST_END==="
puts "===KLT_STA_PARASITIC_ANNOTATION_BEGIN==="
if {[catch {report_parasitic_annotation -report_unannotated} klt_parasitic_annotation_msg]} {
  catch {report_parasitic_annotation} klt_parasitic_annotation_msg
}
puts "===KLT_STA_PARASITIC_ANNOTATION_END==="
puts "===KLT_STA_FLOATING_DRIVERS_BEGIN==="
proc klt_driver_key {obj} {
  return [string map [list \\ ""] [get_full_name $obj]]
}
proc klt_unique_driver {drivers obj} {
  set key [klt_driver_key $obj]
  return [expr {[dict exists $drivers $key] && [dict get $drivers $key] eq [list $obj]}]
}
set klt_drivers {}
set klt_output_pins {}
if {[catch {
  foreach klt_port [get_ports -quiet *] {
    if {![catch {get_property $klt_port direction} klt_dir]
        && $klt_dir eq "output"} {continue}
    dict lappend klt_drivers [klt_driver_key $klt_port] $klt_port
  }
  foreach klt_pin [get_pins -hierarchical *] {
    if {[catch {get_property $klt_pin direction} klt_dir]} {set klt_dir unknown}
    if {$klt_dir eq "input"} {continue}
    dict lappend klt_drivers [klt_driver_key $klt_pin] $klt_pin
    if {$klt_dir eq "output"} {lappend klt_output_pins $klt_pin}
  }
}]} {set klt_drivers {}}
foreach klt_pin $klt_output_pins {
  catch {
    if {![klt_unique_driver $klt_drivers $klt_pin]} {continue}
    set klt_nets [get_nets -quiet -of_objects $klt_pin]
    set klt_floating [expr {[llength $klt_nets] == 0}]
    if {!$klt_floating} {
      set klt_net [lindex $klt_nets 0]
      set klt_floating [expr {[llength [get_pins -quiet -of_objects $klt_net]] <= 1 && [llength [get_ports -quiet -of_objects $klt_net]] == 0}]
    }
    if {$klt_floating} {
      puts "KLT_FLOATING_DRIVER [get_full_name $klt_pin]"
    }
  }
}
puts "===KLT_STA_FLOATING_DRIVERS_END==="
puts "===KLT_STA_DRIVER_NETS_BEGIN==="
foreach klt_pin $klt_output_pins {
  catch {
    if {![klt_unique_driver $klt_drivers $klt_pin]} {continue}
    set klt_nets [get_nets -quiet -of_objects $klt_pin]
    if {[llength $klt_nets] == 1} {
      set klt_net [lindex $klt_nets 0]
      set klt_n [llength [get_pins -quiet -of_objects $klt_net]]
      if {$klt_n > 0} {
        puts "KLT_DRIVER_NET [get_full_name $klt_pin] $klt_n [get_full_name $klt_net]"
      }
    }
  }
}
puts "===KLT_STA_DRIVER_NETS_END==="
puts "===KLT_STA_LOADLESS_INPUTS_BEGIN==="
foreach klt_net [get_nets -quiet *] {
  catch {
    set klt_ports [get_ports -quiet -of_objects $klt_net]
    if {[llength $klt_ports] == 1} {
      set klt_port [lindex $klt_ports 0]
      if {[sta::is_object $klt_port]
          && [klt_unique_driver $klt_drivers $klt_port]
          && [get_property $klt_port direction] eq "input"
          && [llength [get_pins -quiet -of_objects $klt_net]] == 0
          && [[sta::sta_to_db_net $klt_net] getITermCount] == 0} {
        puts "KLT_LOADLESS_INPUT [get_full_name $klt_port]"
      }
    }
  } klt_loadless_inputs_msg
}
puts "===KLT_STA_LOADLESS_INPUTS_END==="
puts "===KLT_STA_CLOCK_LATENCY_BEGIN==="
catch {report_clock_latency -digits 6} klt_clock_latency_msg
puts "===KLT_STA_CLOCK_LATENCY_END==="
puts "===KLT_STA_CLOCK_SINK_COUNT_BEGIN==="
if {[catch {
        set klt_sink_clks [get_clocks clk]
        if {[llength $klt_sink_clks] != 1} {
            error "get_clocks did not name exactly one clock"
        }
        llength [all_registers -clock $klt_sink_clks -clock_pins]
    } klt_sink_msg]} {
        puts "KLT_STA_CLOCK_SINK_COUNT_ERROR [string map [list \n { } \t { }] $klt_sink_msg]"
    } else {
        puts "KLT_STA_CLOCK_SINK_COUNT $klt_sink_msg"
    }
puts "===KLT_STA_CLOCK_SINK_COUNT_END==="
report_worst_slack_metric -setup
report_worst_slack_metric -hold
report_tns_metric -setup
report_tns_metric -hold
report_fmax_metric
set klt_power_pins [dict create]
set klt_power_missing {}
foreach klt_power_name [list _00_/Q _01_/Q _02_/Q _03_/Q _04_/Q _05_/Q _06_/Q _07_/Q _08_/Q _09_/Q _10_/Q _11_/Q _12_/Q _13_/Q _14_/Q _15_/Q _16_/Q _17_/Q _18_/Q _19_/Q _20_/Q _21_/Q _22_/Q _23_/Q _24_/Q _25_/Q _26_/Q _27_/Q _28_/Q _29_/Q _30_/Q _31_/D _31_/Q _32_/Q _33_/Q _34_/Q _35_/Q _36_/Q _37_/Q _38_/Q _39_/Q _40_/Q _41_/Q _42_/Q _43_/Q _44_/Q _45_/Q _46_/Q _47_/Q _48_/Q _49_/Q _50_/Q _51_/Q _52_/Q _53_/Q _54_/Q _55_/Q _56_/Q _57_/Q _58_/Q _59_/Q _60_/Q _61_/Q _62_/Q _63_/D _63_/Q _64_/D _64_/Q _65_/D _65_/Q _66_/D _66_/Q clkbuf_0_clk/A clkbuf_0_clk/X clkbuf_3_0__f_clk/X clkbuf_3_1__f_clk/X clkbuf_3_2__f_clk/X clkbuf_3_3__f_clk/X clkbuf_3_4__f_clk/X clkbuf_3_5__f_clk/X clkbuf_3_6__f_clk/X clkbuf_3_7__f_clk/X u_dec/_041_/A u_dec/_041_/X u_dec/_042_/A u_dec/_042_/X u_dec/_043_/Y u_dec/_045_/Y u_dec/_046_/A u_dec/_046_/X u_dec/_047_/Y u_dec/_048_/Y u_dec/_049_/A u_dec/_049_/X u_dec/_050_/A u_dec/_050_/X u_dec/_051_/Y u_dec/_052_/Y u_dec/_053_/A u_dec/_053_/X u_dec/_054_/Y u_dec/_055_/Y u_dec/_057_/A u_dec/_057_/X u_dec/_058_/Y u_dec/_059_/Y u_dec/_060_/A1 u_dec/_060_/Y u_dec/_061_/Y u_dec/_062_/A1 u_dec/_062_/B1 u_dec/_062_/Y u_dec/_063_/Y u_dec/_064_/A1 u_dec/_064_/A2 u_dec/_064_/Y u_dec/_065_/Y u_dec/_066_/A1 u_dec/_066_/A2 u_dec/_066_/Y u_dec/_067_/Y u_dec/_068_/B u_dec/_068_/Y u_dec/_069_/Y u_dec/_070_/Y u_dec/_071_/Y u_dec/_072_/Y u_dec/_073_/Y u_dec/_074_/B u_dec/_074_/Y u_dec/_075_/Y u_dec/_076_/Y u_dec/_077_/Y u_dec/_078_/Y u_dec/_079_/B u_dec/_079_/C u_dec/_079_/D u_dec/_079_/Y u_dec/_080_/Y u_dec/_081_/Y u_dec/_083_/Y u_dec/_085_/Y u_dec/_087_/Y u_dec/_088_/Y u_dec/_089_/Y u_dec/_090_/Y u_dec/_091_/Y u_dec/_092_/Y u_dec/_093_/Y u_dec/_094_/Y u_dec/_095_/Y u_dec/_096_/A2 u_dec/_096_/Y u_dec/_097_/Y u_dec/_098_/Y u_dec/_099_/Y u_dec/_100_/Y u_dec/_101_/Y u_dec/_102_/Y u_dec/_103_/Y u_dec/_104_/Y u_dec/_106_/Y u_dec/_107_/Y u_dec/_108_/Y u_dec/_109_/Y u_dec/_110_/Y u_dec/_111_/Y u_dec/_112_/Y u_dec/_113_/Y u_dec/_114_/Y u_dec/_115_/Y u_dec/_116_/Y u_dec/_117_/Y u_dec/_118_/Y u_dec/_119_/Y u_dec/_120_/Y u_dec/_121_/Y u_dec/_122_/Y u_dec/_123_/Y u_dec/_124_/Y u_dec/_125_/Y u_dec/_126_/Y u_dec/_127_/Y u_dec/_128_/Y u_dec/_129_/A u_dec/_129_/X u_dec/_130_/Y u_dec/_131_/Y u_dec/_132_/Y u_dec/_133_/Y u_dec/_134_/Y u_dec/_135_/Y u_dec/_136_/Y u_dec/_137_/X u_dec/_138_/Y u_dec/_139_/Y u_dec/_140_/Y u_dec/_141_/Y u_dec/_142_/Y u_dec/_143_/Y u_dec/place10/X u_dec/place11/X u_dec/place12/X u_dec/place7/X u_dec/place8/X u_dec/place9/X] {
    if {[string index $klt_power_name 0] ne "-"
            && ![catch {get_pins -quiet $klt_power_name} klt_power_hits]
            && [llength $klt_power_hits] == 1
            && [get_full_name [lindex $klt_power_hits 0]] eq $klt_power_name} {
        dict set klt_power_pins $klt_power_name [lindex $klt_power_hits 0]
        continue
    }
    if {![info exists klt_power_all]} {
        set klt_power_all [dict create]
        foreach klt_power_pin [get_pins -hierarchical *] {
            dict set klt_power_all [get_full_name $klt_power_pin] $klt_power_pin
        }
    }
    if {[dict exists $klt_power_all $klt_power_name]} {
        dict set klt_power_pins $klt_power_name [dict get $klt_power_all $klt_power_name]
    } else {
        lappend klt_power_missing $klt_power_name
    }
}
if {[llength $klt_power_missing] > 0} {
    puts stderr "\[ERROR KLT-POWER-PINS\] constraints.power_activity_pins: no instance pin named exactly [join $klt_power_missing {, }] in the design (pins are 'instance/PIN'; top-level ports, globs and bus ranges are not accepted)"
    exit 1
}
set_power_activity -pins [list [dict get $klt_power_pins _00_/Q]] -activity 0.1582 -duty 0.9209
set_power_activity -pins [list [dict get $klt_power_pins _01_/Q]] -activity 0.22461 -duty 0.8877
set_power_activity -pins [list [dict get $klt_power_pins _02_/Q]] -activity 0.27539 -duty 0.8623
set_power_activity -pins [list [dict get $klt_power_pins _03_/Q]] -activity 0.32227 -duty 0.83887
set_power_activity -pins [list [dict get $klt_power_pins _04_/Q]] -activity 0.36133 -duty 0.81934
set_power_activity -pins [list [dict get $klt_power_pins _05_/Q]] -activity 0.39648 -duty 0.80176
set_power_activity -pins [list [dict get $klt_power_pins _06_/Q]] -activity 0.42773 -duty 0.78613
set_power_activity -pins [list [dict get $klt_power_pins _07_/Q]] -activity 0.45898 -duty 0.77051
set_power_activity -pins [list [dict get $klt_power_pins _08_/Q]] -activity 0.49023 -duty 0.75488
set_power_activity -pins [list [dict get $klt_power_pins _09_/Q]] -activity 0.51758 -duty 0.74121
set_power_activity -pins [list [dict get $klt_power_pins _10_/Q]] -activity 0.54492 -duty 0.72754
set_power_activity -pins [list [dict get $klt_power_pins _11_/Q]] -activity 0.56836 -duty 0.71582
set_power_activity -pins [list [dict get $klt_power_pins _12_/Q]] -activity 0.5957 -duty 0.70215
set_power_activity -pins [list [dict get $klt_power_pins _13_/Q]] -activity 0.61914 -duty 0.69043
set_power_activity -pins [list [dict get $klt_power_pins _14_/Q]] -activity 0.64258 -duty 0.67871
set_power_activity -pins [list [dict get $klt_power_pins _15_/Q]] -activity 0.66602 -duty 0.66699
set_power_activity -pins [list [dict get $klt_power_pins _16_/Q]] -activity 0.68945 -duty 0.65527
set_power_activity -pins [list [dict get $klt_power_pins _17_/Q]] -activity 0.71289 -duty 0.64355
set_power_activity -pins [list [dict get $klt_power_pins _18_/Q]] -activity 0.73242 -duty 0.63379
set_power_activity -pins [list [dict get $klt_power_pins _19_/Q]] -activity 0.75586 -duty 0.62207
set_power_activity -pins [list [dict get $klt_power_pins _20_/Q]] -activity 0.77539 -duty 0.6123
set_power_activity -pins [list [dict get $klt_power_pins _21_/Q]] -activity 0.79883 -duty 0.60059
set_power_activity -pins [list [dict get $klt_power_pins _22_/Q]] -activity 0.81836 -duty 0.59082
set_power_activity -pins [list [dict get $klt_power_pins _23_/Q]] -activity 0.83789 -duty 0.58105
set_power_activity -pins [list [dict get $klt_power_pins _24_/Q]] -activity 0.86133 -duty 0.56934
set_power_activity -pins [list [dict get $klt_power_pins _25_/Q]] -activity 0.88086 -duty 0.55957
set_power_activity -pins [list [dict get $klt_power_pins _26_/Q]] -activity 0.90039 -duty 0.5498
set_power_activity -pins [list [dict get $klt_power_pins _27_/Q]] -activity 0.90039 -duty 0.54004
set_power_activity -pins [list [dict get $klt_power_pins _28_/Q]] -activity 0.90039 -duty 0.53027
set_power_activity -pins [list [dict get $klt_power_pins _29_/Q]] -activity 0.90039 -duty 0.52051
set_power_activity -pins [list [dict get $klt_power_pins _30_/Q]] -activity 0.90039 -duty 0.51074
set_power_activity -pins [list [dict get $klt_power_pins _31_/D]] -activity 0.90039 -duty 0.50098
set_power_activity -pins [list [dict get $klt_power_pins _31_/Q]] -activity 0.90039 -duty 0.50098
set_power_activity -pins [list [dict get $klt_power_pins _32_/Q]] -activity 0.90039 -duty 0.48926
set_power_activity -pins [list [dict get $klt_power_pins _33_/Q]] -activity 0.90039 -duty 0.47949
set_power_activity -pins [list [dict get $klt_power_pins _34_/Q]] -activity 0.90039 -duty 0.46973
set_power_activity -pins [list [dict get $klt_power_pins _35_/Q]] -activity 0.90039 -duty 0.45996
set_power_activity -pins [list [dict get $klt_power_pins _36_/Q]] -activity 0.90039 -duty 0.4502
set_power_activity -pins [list [dict get $klt_power_pins _37_/Q]] -activity 0.88086 -duty 0.44043
set_power_activity -pins [list [dict get $klt_power_pins _38_/Q]] -activity 0.86133 -duty 0.43066
set_power_activity -pins [list [dict get $klt_power_pins _39_/Q]] -activity 0.83789 -duty 0.41895
set_power_activity -pins [list [dict get $klt_power_pins _40_/Q]] -activity 0.81836 -duty 0.40918
set_power_activity -pins [list [dict get $klt_power_pins _41_/Q]] -activity 0.79883 -duty 0.39941
set_power_activity -pins [list [dict get $klt_power_pins _42_/Q]] -activity 0.77539 -duty 0.3877
set_power_activity -pins [list [dict get $klt_power_pins _43_/Q]] -activity 0.75586 -duty 0.37793
set_power_activity -pins [list [dict get $klt_power_pins _44_/Q]] -activity 0.73242 -duty 0.36621
set_power_activity -pins [list [dict get $klt_power_pins _45_/Q]] -activity 0.71289 -duty 0.35645
set_power_activity -pins [list [dict get $klt_power_pins _46_/Q]] -activity 0.68945 -duty 0.34473
set_power_activity -pins [list [dict get $klt_power_pins _47_/Q]] -activity 0.66602 -duty 0.33301
set_power_activity -pins [list [dict get $klt_power_pins _48_/Q]] -activity 0.64258 -duty 0.32129
set_power_activity -pins [list [dict get $klt_power_pins _49_/Q]] -activity 0.61914 -duty 0.30957
set_power_activity -pins [list [dict get $klt_power_pins _50_/Q]] -activity 0.5957 -duty 0.29785
set_power_activity -pins [list [dict get $klt_power_pins _51_/Q]] -activity 0.56836 -duty 0.28418
set_power_activity -pins [list [dict get $klt_power_pins _52_/Q]] -activity 0.54492 -duty 0.27246
set_power_activity -pins [list [dict get $klt_power_pins _53_/Q]] -activity 0.51758 -duty 0.25879
set_power_activity -pins [list [dict get $klt_power_pins _54_/Q]] -activity 0.49023 -duty 0.24512
set_power_activity -pins [list [dict get $klt_power_pins _55_/Q]] -activity 0.45898 -duty 0.22949
set_power_activity -pins [list [dict get $klt_power_pins _56_/Q]] -activity 0.42773 -duty 0.21387
set_power_activity -pins [list [dict get $klt_power_pins _57_/Q]] -activity 0.39648 -duty 0.19824
set_power_activity -pins [list [dict get $klt_power_pins _58_/Q]] -activity 0.36133 -duty 0.18066
set_power_activity -pins [list [dict get $klt_power_pins _59_/Q]] -activity 0.32227 -duty 0.16113
set_power_activity -pins [list [dict get $klt_power_pins _60_/Q]] -activity 0.27539 -duty 0.1377
set_power_activity -pins [list [dict get $klt_power_pins _61_/Q]] -activity 0.22461 -duty 0.1123
set_power_activity -pins [list [dict get $klt_power_pins _62_/Q]] -activity 0.1582 -duty 0.0791
set_power_activity -pins [list [dict get $klt_power_pins _63_/D]] -activity 0.4707 -duty 0.49902
set_power_activity -pins [list [dict get $klt_power_pins _63_/Q]] -activity 0.4707 -duty 0.49902
set_power_activity -pins [list [dict get $klt_power_pins _64_/D]] -activity 0.48242 -duty 0.49902
set_power_activity -pins [list [dict get $klt_power_pins _64_/Q]] -activity 0.48242 -duty 0.49902
set_power_activity -pins [list [dict get $klt_power_pins _65_/D]] -activity 0.49414 -duty 0.49902
set_power_activity -pins [list [dict get $klt_power_pins _65_/Q]] -activity 0.49414 -duty 0.49902
set_power_activity -pins [list [dict get $klt_power_pins _66_/D]] -activity 0.51758 -duty 0.49902
set_power_activity -pins [list [dict get $klt_power_pins _66_/Q]] -activity 0.51758 -duty 0.49902
set_power_activity -pins [list [dict get $klt_power_pins clkbuf_0_clk/A]] -activity 2.0 -duty 0.5
set_power_activity -pins [list [dict get $klt_power_pins clkbuf_0_clk/X]] -activity 2.0 -duty 0.5
set_power_activity -pins [list [dict get $klt_power_pins clkbuf_3_0__f_clk/X]] -activity 2.0 -duty 0.5
set_power_activity -pins [list [dict get $klt_power_pins clkbuf_3_1__f_clk/X]] -activity 2.0 -duty 0.5
set_power_activity -pins [list [dict get $klt_power_pins clkbuf_3_2__f_clk/X]] -activity 2.0 -duty 0.5
set_power_activity -pins [list [dict get $klt_power_pins clkbuf_3_3__f_clk/X]] -activity 2.0 -duty 0.5
set_power_activity -pins [list [dict get $klt_power_pins clkbuf_3_4__f_clk/X]] -activity 2.0 -duty 0.5
set_power_activity -pins [list [dict get $klt_power_pins clkbuf_3_5__f_clk/X]] -activity 2.0 -duty 0.5
set_power_activity -pins [list [dict get $klt_power_pins clkbuf_3_6__f_clk/X]] -activity 2.0 -duty 0.5
set_power_activity -pins [list [dict get $klt_power_pins clkbuf_3_7__f_clk/X]] -activity 2.0 -duty 0.5
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_041_/A]] -activity 0.70117 -duty 0.49902
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_041_/X]] -activity 0.70117 -duty 0.49902
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_042_/A]] -activity 0.90039 -duty 0.50098
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_042_/X]] -activity 0.90039 -duty 0.50098
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_043_/Y]] -activity 0.66602 -duty 0.66699
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_045_/Y]] -activity 0.66602 -duty 0.33301
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_046_/A]] -activity 0.43164 -duty 0.49902
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_046_/X]] -activity 0.43164 -duty 0.49902
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_047_/Y]] -activity 0.43164 -duty 0.50098
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_048_/Y]] -activity 0.45898 -duty 0.22949
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_049_/A]] -activity 0.43164 -duty 0.49902
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_049_/X]] -activity 0.43164 -duty 0.49902
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_050_/A]] -activity 0.67773 -duty 0.49902
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_050_/X]] -activity 0.67773 -duty 0.49902
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_051_/Y]] -activity 0.55273 -duty 0.70605
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_052_/Y]] -activity 0.32227 -duty 0.16113
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_053_/A]] -activity 0.47461 -duty 0.49902
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_053_/X]] -activity 0.47461 -duty 0.49902
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_054_/Y]] -activity 0.35742 -duty 0.82129
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_055_/Y]] -activity 0.22461 -duty 0.1123
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_057_/A]] -activity 0.54883 -duty 0.49902
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_057_/X]] -activity 0.54883 -duty 0.49902
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_058_/Y]] -activity 0.41992 -duty 0.72559
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_059_/Y]] -activity 0.1582 -duty 0.0791
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_060_/A1]] -activity 0.47461 -duty 0.49902
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_060_/Y]] -activity 0.4707 -duty 0.76465
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_061_/Y]] -activity 0.27539 -duty 0.1377
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_062_/A1]] -activity 0.47461 -duty 0.49902
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_062_/B1]] -activity 0.67773 -duty 0.49902
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_062_/Y]] -activity 0.61133 -duty 0.3916
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_063_/Y]] -activity 0.36133 -duty 0.18066
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_064_/A1]] -activity 0.67773 -duty 0.49902
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_064_/A2]] -activity 0.47461 -duty 0.49902
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_064_/Y]] -activity 0.49805 -duty 0.60254
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_065_/Y]] -activity 0.39648 -duty 0.19824
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_066_/A1]] -activity 0.67773 -duty 0.49902
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_066_/A2]] -activity 0.47461 -duty 0.49902
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_066_/Y]] -activity 0.45508 -duty 0.55371
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_067_/Y]] -activity 0.42773 -duty 0.21387
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_068_/B]] -activity 0.67773 -duty 0.49902
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_068_/Y]] -activity 0.55664 -duty 0.2959
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_069_/Y]] -activity 0.56836 -duty 0.28418
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_070_/Y]] -activity 0.50195 -duty 0.38965
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_071_/Y]] -activity 0.49023 -duty 0.24512
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_072_/Y]] -activity 0.50195 -duty 0.39941
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_073_/Y]] -activity 0.51758 -duty 0.25879
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_074_/B]] -activity 0.47461 -duty 0.49902
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_074_/Y]] -activity 0.30273 -duty 0.16504
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_075_/Y]] -activity 0.54492 -duty 0.27246
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_076_/Y]] -activity 0.5957 -duty 0.29785
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_077_/Y]] -activity 0.36133 -duty 0.18066
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_078_/Y]] -activity 0.61914 -duty 0.30957
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_079_/B]] -activity 0.67773 -duty 0.49902
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_079_/C]] -activity 0.47461 -duty 0.49902
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_079_/D]] -activity 0.54883 -duty 0.49902
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_079_/Y]] -activity 0.22852 -duty 0.11426
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_080_/Y]] -activity 0.64258 -duty 0.32129
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_081_/Y]] -activity 0.70117 -duty 0.50098
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_083_/Y]] -activity 0.90039 -duty 0.49902
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_085_/Y]] -activity 0.75586 -duty 0.37793
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_087_/Y]] -activity 0.70117 -duty 0.47754
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_088_/Y]] -activity 0.68945 -duty 0.34473
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_089_/Y]] -activity 0.56055 -duty 0.31152
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_090_/Y]] -activity 0.83789 -duty 0.41895
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_091_/Y]] -activity 0.71289 -duty 0.35645
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_092_/Y]] -activity 0.73242 -duty 0.36621
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_093_/Y]] -activity 0.77539 -duty 0.3877
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_094_/Y]] -activity 0.79883 -duty 0.39941
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_095_/Y]] -activity 0.81836 -duty 0.40918
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_096_/A2]] -activity 0.67773 -duty 0.49902
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_096_/Y]] -activity 0.80273 -duty 0.58887
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_097_/Y]] -activity 0.90039 -duty 0.45996
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_098_/Y]] -activity 0.86133 -duty 0.43066
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_099_/Y]] -activity 0.88086 -duty 0.44043
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_100_/Y]] -activity 0.90039 -duty 0.4502
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_101_/Y]] -activity 0.90039 -duty 0.46973
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_102_/Y]] -activity 0.90039 -duty 0.47949
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_103_/Y]] -activity 0.90039 -duty 0.48926
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_104_/Y]] -activity 0.66602 -duty 0.33301
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_106_/Y]] -activity 0.66602 -duty 0.66699
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_107_/Y]] -activity 0.90039 -duty 0.45996
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_108_/Y]] -activity 0.90039 -duty 0.54004
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_109_/Y]] -activity 0.90039 -duty 0.51074
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_110_/Y]] -activity 0.55664 -duty 0.69043
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_111_/Y]] -activity 0.83789 -duty 0.58105
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_112_/Y]] -activity 0.90039 -duty 0.52051
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_113_/Y]] -activity 0.3418 -duty 0.1709
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_114_/Y]] -activity 0.90039 -duty 0.53027
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_115_/Y]] -activity 0.90039 -duty 0.5498
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_116_/Y]] -activity 0.88086 -duty 0.55957
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_117_/Y]] -activity 0.50195 -duty 0.6123
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_118_/Y]] -activity 0.80273 -duty 0.41113
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_119_/Y]] -activity 0.86133 -duty 0.56934
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_120_/Y]] -activity 0.41211 -duty 0.20605
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_121_/Y]] -activity 0.75586 -duty 0.62207
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_122_/Y]] -activity 0.81836 -duty 0.59082
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_123_/Y]] -activity 0.79883 -duty 0.60059
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_124_/Y]] -activity 0.77539 -duty 0.6123
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_125_/Y]] -activity 0.73242 -duty 0.63379
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_126_/Y]] -activity 0.71289 -duty 0.64355
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_127_/Y]] -activity 0.68945 -duty 0.65527
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_128_/Y]] -activity 0.64258 -duty 0.67871
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_129_/A]] -activity 0.43164 -duty 0.49902
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_129_/X]] -activity 0.45898 -duty 0.77051
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_130_/Y]] -activity 0.61914 -duty 0.69043
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_131_/Y]] -activity 0.5957 -duty 0.70215
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_132_/Y]] -activity 0.56836 -duty 0.71582
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_133_/Y]] -activity 0.54492 -duty 0.72754
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_134_/Y]] -activity 0.51758 -duty 0.74121
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_135_/Y]] -activity 0.49023 -duty 0.75488
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_136_/Y]] -activity 0.32227 -duty 0.83887
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_137_/X]] -activity 0.42773 -duty 0.78613
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_138_/Y]] -activity 0.39648 -duty 0.80176
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_139_/Y]] -activity 0.36133 -duty 0.81934
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_140_/Y]] -activity 0.27539 -duty 0.8623
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_141_/Y]] -activity 0.49023 -duty 0.28613
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_142_/Y]] -activity 0.22461 -duty 0.8877
set_power_activity -pins [list [dict get $klt_power_pins u_dec/_143_/Y]] -activity 0.1582 -duty 0.9209
set_power_activity -pins [list [dict get $klt_power_pins u_dec/place10/X]] -activity 0.70117 -duty 0.50098
set_power_activity -pins [list [dict get $klt_power_pins u_dec/place11/X]] -activity 0.66602 -duty 0.66699
set_power_activity -pins [list [dict get $klt_power_pins u_dec/place12/X]] -activity 0.66602 -duty 0.66699
set_power_activity -pins [list [dict get $klt_power_pins u_dec/place7/X]] -activity 0.66602 -duty 0.33301
set_power_activity -pins [list [dict get $klt_power_pins u_dec/place8/X]] -activity 0.90039 -duty 0.49902
set_power_activity -pins [list [dict get $klt_power_pins u_dec/place9/X]] -activity 0.90039 -duty 0.49902
report_power_metric
puts "===KLT_STA_POWER_GROUPS_BEGIN==="
catch {report_power -format json} klt_group_report_error
puts "===KLT_STA_POWER_GROUPS_END==="
report_clock_skew_metric -setup
puts "===KLT_STA_SETUP_VIOLATIONS_BEGIN==="
report_check_types -max_delay -recovery -clock_gating_setup -violators -format end
puts "===KLT_STA_SETUP_VIOLATIONS_END==="
puts "===KLT_STA_HOLD_VIOLATIONS_BEGIN==="
report_check_types -min_delay -removal -clock_gating_hold -violators -format end
puts "===KLT_STA_HOLD_VIOLATIONS_END==="
set klt_path_pins [dict create]
proc klt_note_path_pins {path_end} {
    foreach side {startpoint endpoint} {
        catch {
            set pin [get_property $path_end $side]
            dict set ::klt_path_pins [get_full_name $pin] $pin
        }
    }
}
puts "===KLT_STA_WORST_PATHS_BEGIN==="
if {[catch {
    foreach klt_path_side {max min} {
        foreach klt_pe [find_timing_paths -path_delay $klt_path_side -group_path_count 1 -endpoint_path_count 1] {
            puts "PATH\t$klt_path_side\t[$klt_pe check_role]\t[$klt_pe slack]\t[get_full_name [get_property $klt_pe startpoint]]\t[get_full_name [get_property $klt_pe endpoint]]"
            klt_note_path_pins $klt_pe
        }
    }
} klt_worst_path_error]} {
    puts "ERROR\t[string map [list \n { } \t { }] $klt_worst_path_error]"
}
puts "===KLT_STA_WORST_PATHS_END==="
proc klt_register_net {pin registers} {
    if {[$pin is_top_level_port]} { return "" }
    set cell [get_cells -of_objects $pin]
    if {![dict exists $registers [get_full_name $cell]]} { return "" }
    set nets {}
    set used {}
    foreach out [get_pins -of_objects $cell] {
        if {[get_property $out direction] ne "output"} { continue }
        set net [lindex [get_nets -quiet -of_objects $out] 0]
        if {$net eq "" || $net eq "NULL"} { continue }
        lappend nets $net
        if {[llength [get_pins -quiet -of_objects $net]] > 1 || [llength [get_ports -quiet -of_objects $net]] > 0} {
            lappend used $net
        }
    }
    if {[llength $nets] > 1} { set nets $used }
    if {[llength $nets] != 1} { return "" }
    return [get_full_name [lindex $nets 0]]
}
puts "===KLT_STA_REGISTER_NETS_BEGIN==="
catch {
    set klt_registers [dict create]
    if {[dict size $klt_path_pins] > 0} {
        foreach klt_register [all_registers -cells] {
            dict set klt_registers [get_full_name $klt_register] 1
        }
    }
    dict for {klt_pin_name klt_pin} $klt_path_pins {
        if {![catch {klt_register_net $klt_pin $klt_registers} klt_net] && $klt_net ne ""} {
            puts "NET\t$klt_pin_name\t$klt_net"
        }
    }
}
puts "===KLT_STA_REGISTER_NETS_END==="
set_cmd_units -time ns -capacitance pF
puts "===KLT_STA_MAX_SLEW_BEGIN==="
set klt_elec_rep {}
if {[catch {
  sta::redirect_string_begin
  report_check_types -max_slew -violators -digits 5
  set klt_elec_rep [sta::redirect_string_end]
} klt_elec_msg]} {
  catch {sta::redirect_string_end}
  puts "KLT_ELECTRICAL_UNSUPPORTED"
} else {
  foreach klt_elec_line [split $klt_elec_rep "\n"] {
    puts $klt_elec_line
    if {[string match "*(VIOLATED)*" $klt_elec_line]} {
      if {[catch {lindex $klt_elec_line 0} klt_elec_pin]} {
        set klt_elec_pin [lindex [split [string trim $klt_elec_line]] 0]
      }
      set klt_elec_obj [get_pins -quiet $klt_elec_pin]
      if {[llength $klt_elec_obj]} {
        set klt_elec_net [get_nets -quiet -of_objects $klt_elec_obj]
        set klt_elec_net_name [expr {[llength $klt_elec_net] ? [get_full_name $klt_elec_net] : $klt_elec_pin}]
      } else {
        set klt_elec_net_name $klt_elec_pin
      }
      puts "KLT_ELECTRICAL_NET $klt_elec_pin $klt_elec_net_name"
    }
  }
  puts "KLT_ELECTRICAL_OK"
}
puts "===KLT_STA_MAX_SLEW_END==="
puts "===KLT_STA_MAX_SLEW_CENSUS_BEGIN==="
set klt_census_rep {}
if {[catch {
  sta::redirect_string_begin
  report_check_types -max_slew -max_count 2147483647 -no_line_splits -digits 5
  set klt_census_rep [sta::redirect_string_end]
  unset -nocomplain klt_limited
  array set klt_limited {}
  set klt_in_rows 0
  foreach klt_line [split $klt_census_rep "\n"] {
    set klt_line [string trim $klt_line]
    if {$klt_line eq ""} {
      continue
    }
    set klt_fields [lsearch -all -inline -not -exact [split $klt_line] {}]
    set klt_is_row [expr {[lindex $klt_fields end] in {(MET) (VIOLATED)}}]
    if {!$klt_in_rows} {
      if {$klt_is_row} {
        error "limit census: unreadable report row"
      }
      set klt_in_rows [regexp {^-+$} $klt_line]
      continue
    }
    if {!$klt_is_row || [llength $klt_fields] != 5} {
      error "limit census: unreadable report row"
    }
    foreach klt_number [lrange $klt_fields end-3 end-1] {
      if {![string is double -strict $klt_number]} {
        error "limit census: unreadable report row"
      }
    }
    set klt_key [lindex $klt_fields 0]
    set klt_limited($klt_key) 1
  }
  if {!$klt_in_rows && [string trim $klt_census_rep] ne ""} {
    error "limit census: unreadable report row"
  }
  set klt_population 0
  set klt_unlimited 0
  set klt_skipped 0
  set klt_unlimited_sample {}
  foreach klt_pin [concat [get_pins -hierarchical *] [::sta::get_ports_or_pins *]] {
    set klt_name [get_full_name $klt_pin]
    incr klt_population
    if {[::sta::is_ideal_clock $klt_pin]} {
      incr klt_skipped
      continue
    }
    if {![info exists klt_limited($klt_name)]} {
      incr klt_unlimited
      if {[llength $klt_unlimited_sample] < 5} {
        lappend klt_unlimited_sample $klt_name
      }
    }
  }
  set klt_limited_count [array size klt_limited]
  if {$klt_limited_count + $klt_unlimited + $klt_skipped != $klt_population} {
    error "limit census does not add up: $klt_limited_count + $klt_unlimited + $klt_skipped != $klt_population"
  }
  puts "KLT_LIMIT_CENSUS population=$klt_population limited=$klt_limited_count unlimited=$klt_unlimited skipped=$klt_skipped"
  foreach klt_name $klt_unlimited_sample { puts "KLT_LIMIT_UNLIMITED $klt_name" }
} klt_census_msg]} {
  catch {sta::redirect_string_end}
  puts "KLT_LIMIT_CENSUS_UNSUPPORTED"
} else {
  puts "KLT_LIMIT_CENSUS_OK"
}
puts "===KLT_STA_MAX_SLEW_CENSUS_END==="
puts "===KLT_STA_MAX_CAP_BEGIN==="
set klt_elec_rep {}
if {[catch {
  sta::redirect_string_begin
  report_check_types -max_capacitance -violators -digits 5
  set klt_elec_rep [sta::redirect_string_end]
} klt_elec_msg]} {
  catch {sta::redirect_string_end}
  puts "KLT_ELECTRICAL_UNSUPPORTED"
} else {
  foreach klt_elec_line [split $klt_elec_rep "\n"] {
    puts $klt_elec_line
    if {[string match "*(VIOLATED)*" $klt_elec_line]} {
      if {[catch {lindex $klt_elec_line 0} klt_elec_pin]} {
        set klt_elec_pin [lindex [split [string trim $klt_elec_line]] 0]
      }
      set klt_elec_obj [get_pins -quiet $klt_elec_pin]
      if {[llength $klt_elec_obj]} {
        set klt_elec_net [get_nets -quiet -of_objects $klt_elec_obj]
        set klt_elec_net_name [expr {[llength $klt_elec_net] ? [get_full_name $klt_elec_net] : $klt_elec_pin}]
      } else {
        set klt_elec_net_name $klt_elec_pin
      }
      puts "KLT_ELECTRICAL_NET $klt_elec_pin $klt_elec_net_name"
    }
  }
  puts "KLT_ELECTRICAL_OK"
}
puts "===KLT_STA_MAX_CAP_END==="
puts "===KLT_STA_MAX_CAP_CENSUS_BEGIN==="
set klt_census_rep {}
if {[catch {
  sta::redirect_string_begin
  report_check_types -max_capacitance -max_count 2147483647 -no_line_splits -digits 5
  set klt_census_rep [sta::redirect_string_end]
  unset -nocomplain klt_limited
  array set klt_limited {}
  set klt_in_rows 0
  foreach klt_line [split $klt_census_rep "\n"] {
    set klt_line [string trim $klt_line]
    if {$klt_line eq ""} {
      continue
    }
    set klt_fields [lsearch -all -inline -not -exact [split $klt_line] {}]
    set klt_is_row [expr {[lindex $klt_fields end] in {(MET) (VIOLATED)}}]
    if {!$klt_in_rows} {
      if {$klt_is_row} {
        error "limit census: unreadable report row"
      }
      set klt_in_rows [regexp {^-+$} $klt_line]
      continue
    }
    if {!$klt_is_row || [llength $klt_fields] != 5} {
      error "limit census: unreadable report row"
    }
    foreach klt_number [lrange $klt_fields end-3 end-1] {
      if {![string is double -strict $klt_number]} {
        error "limit census: unreadable report row"
      }
    }
    set klt_key [lindex $klt_fields 0]
    set klt_limited($klt_key) 1
  }
  if {!$klt_in_rows && [string trim $klt_census_rep] ne ""} {
    error "limit census: unreadable report row"
  }
  set klt_population 0
  set klt_unlimited 0
  set klt_skipped 0
  set klt_unlimited_sample {}
  foreach klt_pin [concat [get_pins -hierarchical *] [::sta::get_ports_or_pins *]] {
    set klt_name [get_full_name $klt_pin]
    incr klt_population
    if {[::sta::is_ideal_clock $klt_pin] || ![$klt_pin is_driver] || [::sta::pin_sim_logic_value $klt_pin] in {0 1}} {
      incr klt_skipped
      continue
    }
    if {![info exists klt_limited($klt_name)]} {
      incr klt_unlimited
      if {[llength $klt_unlimited_sample] < 5} {
        lappend klt_unlimited_sample $klt_name
      }
    }
  }
  set klt_limited_count [array size klt_limited]
  if {$klt_limited_count + $klt_unlimited + $klt_skipped != $klt_population} {
    error "limit census does not add up: $klt_limited_count + $klt_unlimited + $klt_skipped != $klt_population"
  }
  puts "KLT_LIMIT_CENSUS population=$klt_population limited=$klt_limited_count unlimited=$klt_unlimited skipped=$klt_skipped"
  foreach klt_name $klt_unlimited_sample { puts "KLT_LIMIT_UNLIMITED $klt_name" }
} klt_census_msg]} {
  catch {sta::redirect_string_end}
  puts "KLT_LIMIT_CENSUS_UNSUPPORTED"
} else {
  puts "KLT_LIMIT_CENSUS_OK"
}
puts "===KLT_STA_MAX_CAP_CENSUS_END==="
puts "===KLT_STA_MIN_PULSE_BEGIN==="
set klt_elec_rep {}
if {[catch {
  sta::redirect_string_begin
  report_check_types -min_pulse_width -violators -digits 5
  set klt_elec_rep [sta::redirect_string_end]
} klt_elec_msg]} {
  catch {sta::redirect_string_end}
  puts "KLT_ELECTRICAL_UNSUPPORTED"
} else {
  foreach klt_elec_line [split $klt_elec_rep "\n"] {
    puts $klt_elec_line
    if {[string match "*(VIOLATED)*" $klt_elec_line]} {
      if {[catch {lindex $klt_elec_line 0} klt_elec_pin]} {
        set klt_elec_pin [lindex [split [string trim $klt_elec_line]] 0]
      }
      set klt_elec_obj [get_pins -quiet $klt_elec_pin]
      if {[llength $klt_elec_obj]} {
        set klt_elec_net [get_nets -quiet -of_objects $klt_elec_obj]
        set klt_elec_net_name [expr {[llength $klt_elec_net] ? [get_full_name $klt_elec_net] : $klt_elec_pin}]
      } else {
        set klt_elec_net_name $klt_elec_pin
      }
      puts "KLT_ELECTRICAL_NET $klt_elec_pin $klt_elec_net_name"
    }
  }
  puts "KLT_ELECTRICAL_OK"
}
puts "===KLT_STA_MIN_PULSE_END==="
puts "===KLT_STA_MIN_PULSE_CENSUS_BEGIN==="
set klt_census_rep {}
if {[catch {
  sta::redirect_string_begin
  report_check_types -min_pulse_width -max_count 2147483647 -no_line_splits -digits 5
  set klt_census_rep [sta::redirect_string_end]
  unset -nocomplain klt_limited
  array set klt_limited {}
  set klt_in_rows 0
  foreach klt_line [split $klt_census_rep "\n"] {
    set klt_line [string trim $klt_line]
    if {$klt_line eq ""} {
      continue
    }
    set klt_fields [lsearch -all -inline -not -exact [split $klt_line] {}]
    set klt_is_row [expr {[lindex $klt_fields end] in {(MET) (VIOLATED)}}]
    if {!$klt_in_rows} {
      if {$klt_is_row} {
        error "limit census: unreadable report row"
      }
      set klt_in_rows [regexp {^-+$} $klt_line]
      continue
    }
    if {!$klt_is_row || [llength $klt_fields] != 6} {
      error "limit census: unreadable report row"
    }
    foreach klt_number [lrange $klt_fields end-3 end-1] {
      if {![string is double -strict $klt_number]} {
        error "limit census: unreadable report row"
      }
    }
    set klt_key [lindex $klt_fields 0]
    if {[lindex $klt_fields 1] ni {(low) (high)}} {
      error "limit census: unreadable report row"
    }
    append klt_key " " [lindex $klt_fields 1]
    set klt_limited($klt_key) 1
  }
  if {!$klt_in_rows && [string trim $klt_census_rep] ne ""} {
    error "limit census: unreadable report row"
  }
  set klt_population 0
  set klt_unlimited 0
  set klt_skipped 0
  set klt_unlimited_sample {}
  foreach klt_pin [concat [get_pins -hierarchical *] [::sta::get_ports_or_pins *]] {
    set klt_has_clock [llength [get_property $klt_pin clocks]]
    if {!$klt_has_clock && ![get_property $klt_pin is_register_clock]} {
      continue
    }
    set klt_clock_end 0
    foreach klt_vertex [$klt_pin vertices] {
      set klt_is_end 1
      set klt_arc_iter [$klt_vertex out_edge_iterator]
      while {[$klt_arc_iter has_next]} {
        set klt_arc [$klt_arc_iter next]
        set klt_role [$klt_arc role]
        if {($klt_role eq "wire" || $klt_role eq "combinational")
            && ![$klt_arc is_disabled_constraint]
            && ![$klt_arc is_disabled_cond_default]
            && ![$klt_arc is_disabled_loop]} {
          set klt_is_end 0
        }
      }
      $klt_arc_iter finish
      if {$klt_is_end} {
        set klt_clock_end 1
      }
    }
    if {!$klt_clock_end} {
      continue
    }
    incr klt_population 2
    if {!$klt_has_clock} {
      incr klt_skipped 2
      continue
    }
    set klt_name [get_full_name $klt_pin]
    foreach klt_edge {low high} {
      set klt_key "$klt_name ($klt_edge)"
      if {![info exists klt_limited($klt_key)]} {
        incr klt_unlimited
        if {[llength $klt_unlimited_sample] < 5} {
          lappend klt_unlimited_sample $klt_key
        }
      }
    }
  }
  set klt_limited_count [array size klt_limited]
  if {$klt_limited_count + $klt_unlimited + $klt_skipped != $klt_population} {
    error "limit census does not add up: $klt_limited_count + $klt_unlimited + $klt_skipped != $klt_population"
  }
  puts "KLT_LIMIT_CENSUS population=$klt_population limited=$klt_limited_count unlimited=$klt_unlimited skipped=$klt_skipped"
  foreach klt_name $klt_unlimited_sample { puts "KLT_LIMIT_UNLIMITED $klt_name" }
} klt_census_msg]} {
  catch {sta::redirect_string_end}
  puts "KLT_LIMIT_CENSUS_UNSUPPORTED"
} else {
  puts "KLT_LIMIT_CENSUS_OK"
}
puts "===KLT_STA_MIN_PULSE_CENSUS_END==="
puts "===KLT_STA_MIN_PERIOD_BEGIN==="
set klt_elec_rep {}
if {[catch {
  sta::redirect_string_begin
  report_check_types -min_period -violators -digits 5
  set klt_elec_rep [sta::redirect_string_end]
} klt_elec_msg]} {
  catch {sta::redirect_string_end}
  puts "KLT_ELECTRICAL_UNSUPPORTED"
} else {
  foreach klt_elec_line [split $klt_elec_rep "\n"] {
    puts $klt_elec_line
    if {[string match "*(VIOLATED)*" $klt_elec_line]} {
      if {[catch {lindex $klt_elec_line 0} klt_elec_pin]} {
        set klt_elec_pin [lindex [split [string trim $klt_elec_line]] 0]
      }
      set klt_elec_obj [get_pins -quiet $klt_elec_pin]
      if {[llength $klt_elec_obj]} {
        set klt_elec_net [get_nets -quiet -of_objects $klt_elec_obj]
        set klt_elec_net_name [expr {[llength $klt_elec_net] ? [get_full_name $klt_elec_net] : $klt_elec_pin}]
      } else {
        set klt_elec_net_name $klt_elec_pin
      }
      puts "KLT_ELECTRICAL_NET $klt_elec_pin $klt_elec_net_name"
    }
  }
  puts "KLT_ELECTRICAL_OK"
}
puts "===KLT_STA_MIN_PERIOD_END==="
puts "===KLT_STA_MIN_PERIOD_CENSUS_BEGIN==="
set klt_census_rep {}
if {[catch {
  sta::redirect_string_begin
  report_check_types -min_period -max_count 2147483647 -no_line_splits -digits 5
  set klt_census_rep [sta::redirect_string_end]
  unset -nocomplain klt_limited
  array set klt_limited {}
  set klt_in_rows 0
  foreach klt_line [split $klt_census_rep "\n"] {
    set klt_line [string trim $klt_line]
    if {$klt_line eq ""} {
      continue
    }
    set klt_fields [lsearch -all -inline -not -exact [split $klt_line] {}]
    set klt_is_row [expr {[lindex $klt_fields end] in {(MET) (VIOLATED)}}]
    if {!$klt_in_rows} {
      if {$klt_is_row} {
        error "limit census: unreadable report row"
      }
      set klt_in_rows [regexp {^-+$} $klt_line]
      continue
    }
    if {!$klt_is_row || [llength $klt_fields] != 5} {
      error "limit census: unreadable report row"
    }
    foreach klt_number [lrange $klt_fields end-3 end-1] {
      if {![string is double -strict $klt_number]} {
        error "limit census: unreadable report row"
      }
    }
    set klt_key [lindex $klt_fields 0]
    set klt_limited($klt_key) 1
  }
  if {!$klt_in_rows && [string trim $klt_census_rep] ne ""} {
    error "limit census: unreadable report row"
  }
  set klt_population 0
  set klt_unlimited 0
  set klt_skipped 0
  set klt_unlimited_sample {}
  foreach klt_pin [concat [get_pins -hierarchical *] [::sta::get_ports_or_pins *]] {
    set klt_has_clock [llength [get_property $klt_pin clocks]]
    if {!$klt_has_clock && ![get_property $klt_pin is_register_clock]} {
      continue
    }
    set klt_clock_end 0
    foreach klt_vertex [$klt_pin vertices] {
      set klt_is_end 1
      set klt_arc_iter [$klt_vertex out_edge_iterator]
      while {[$klt_arc_iter has_next]} {
        set klt_arc [$klt_arc_iter next]
        set klt_role [$klt_arc role]
        if {($klt_role eq "wire" || $klt_role eq "combinational")
            && ![$klt_arc is_disabled_constraint]
            && ![$klt_arc is_disabled_cond_default]
            && ![$klt_arc is_disabled_loop]} {
          set klt_is_end 0
        }
      }
      $klt_arc_iter finish
      if {$klt_is_end} {
        set klt_clock_end 1
      }
    }
    if {!$klt_clock_end} {
      continue
    }
    incr klt_population 1
    if {!$klt_has_clock} {
      incr klt_skipped 1
      continue
    }
    set klt_name [get_full_name $klt_pin]
    if {![info exists klt_limited($klt_name)]} {
      incr klt_unlimited
      if {[llength $klt_unlimited_sample] < 5} {
        lappend klt_unlimited_sample $klt_name
      }
    }
  }
  set klt_limited_count [array size klt_limited]
  if {$klt_limited_count + $klt_unlimited + $klt_skipped != $klt_population} {
    error "limit census does not add up: $klt_limited_count + $klt_unlimited + $klt_skipped != $klt_population"
  }
  puts "KLT_LIMIT_CENSUS population=$klt_population limited=$klt_limited_count unlimited=$klt_unlimited skipped=$klt_skipped"
  foreach klt_name $klt_unlimited_sample { puts "KLT_LIMIT_UNLIMITED $klt_name" }
} klt_census_msg]} {
  catch {sta::redirect_string_end}
  puts "KLT_LIMIT_CENSUS_UNSUPPORTED"
} else {
  puts "KLT_LIMIT_CENSUS_OK"
}
puts "===KLT_STA_MIN_PERIOD_CENSUS_END==="
puts "===KLT_STA_CONSTRAINT_COMPLETENESS_BEGIN==="
if {[catch {
    set klt_cc_inputs [all_inputs]
    puts "CHECK\tinput_ports_hex\t[llength $klt_cc_inputs]"
    foreach klt_cc_port $klt_cc_inputs {
        set klt_cc_name [get_full_name $klt_cc_port]
        puts "ITEM\tinput_ports_hex\t[binary encode hex [encoding convertto utf-8 $klt_cc_name]]"
    }
} klt_cc_error]} {
    puts "ERROR\tinput_ports_hex\t[string map [list \n { } \t { }] $klt_cc_error]"
}
foreach {klt_cc_check klt_cc_flags} {unconstrained_endpoints {0 0 0 0 1 0 0} unclocked_registers {0 0 0 1 0 0 0}} {
    if {[catch {
        set klt_cc_pins {}
        foreach klt_cc_record [sta::check_timing_cmd {*}$klt_cc_flags] {
            lappend klt_cc_pins {*}[lrange $klt_cc_record 1 end]
        }
        puts "CHECK\t$klt_cc_check\t[llength $klt_cc_pins]"
        foreach klt_cc_pin [lrange $klt_cc_pins 0 19] {
            puts "ITEM\t$klt_cc_check\t[string map [list \n { } \t { }] $klt_cc_pin]"
        }
    } klt_cc_error]} {
        puts "ERROR\t$klt_cc_check\t[string map [list \n { } \t { }] $klt_cc_error]"
    }
}
puts "===KLT_STA_CONSTRAINT_COMPLETENESS_END==="
