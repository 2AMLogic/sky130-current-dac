module dac_digital (clk,
    b_q,
    din,
    t_q);
 input clk;
 output [3:0] b_q;
 input [9:0] din;
 output [62:0] t_q;

 wire \u_dec/_000_ ;
 wire \u_dec/_001_ ;
 wire \u_dec/_002_ ;
 wire \u_dec/_003_ ;
 wire \u_dec/_004_ ;
 wire clknet_0_clk;
 wire \u_dec/_006_ ;
 wire clknet_3_0__leaf_clk;
 wire \u_dec/net11 ;
 wire \u_dec/_009_ ;
 wire \u_dec/_010_ ;
 wire \u_dec/_011_ ;
 wire \u_dec/_012_ ;
 wire \u_dec/net12 ;
 wire \u_dec/_014_ ;
 wire \u_dec/_015_ ;
 wire \u_dec/_016_ ;
 wire \u_dec/_017_ ;
 wire \u_dec/_018_ ;
 wire \u_dec/_019_ ;
 wire \u_dec/_020_ ;
 wire \u_dec/_021_ ;
 wire \u_dec/_022_ ;
 wire \u_dec/_023_ ;
 wire \u_dec/net9 ;
 wire \u_dec/_025_ ;
 wire \u_dec/_026_ ;
 wire \u_dec/_027_ ;
 wire \u_dec/_028_ ;
 wire \u_dec/_029_ ;
 wire \u_dec/_030_ ;
 wire \u_dec/_031_ ;
 wire \u_dec/net7 ;
 wire \u_dec/_033_ ;
 wire \u_dec/_034_ ;
 wire \u_dec/_035_ ;
 wire \u_dec/_036_ ;
 wire \u_dec/_037_ ;
 wire \u_dec/_038_ ;
 wire \u_dec/_039_ ;
 wire \u_dec/_040_ ;
 wire \u_dec/net8 ;
 wire \u_dec/net10 ;
 wire clknet_3_1__leaf_clk;
 wire clknet_3_2__leaf_clk;
 wire clknet_3_3__leaf_clk;
 wire clknet_3_4__leaf_clk;
 wire clknet_3_5__leaf_clk;
 wire clknet_3_6__leaf_clk;
 wire clknet_3_7__leaf_clk;
 wire [62:0] t_d;

 sky130_fd_sc_hd__dfxtp_1 _00_ (.CLK(clknet_3_4__leaf_clk),
    .D(t_d[0]),
    .Q(t_q[0]));
 sky130_fd_sc_hd__dfxtp_1 _01_ (.CLK(clknet_3_4__leaf_clk),
    .D(t_d[1]),
    .Q(t_q[1]));
 sky130_fd_sc_hd__dfxtp_1 _02_ (.CLK(clknet_3_0__leaf_clk),
    .D(t_d[2]),
    .Q(t_q[2]));
 sky130_fd_sc_hd__dfxtp_1 _03_ (.CLK(clknet_3_1__leaf_clk),
    .D(t_d[3]),
    .Q(t_q[3]));
 sky130_fd_sc_hd__dfxtp_1 _04_ (.CLK(clknet_3_4__leaf_clk),
    .D(t_d[4]),
    .Q(t_q[4]));
 sky130_fd_sc_hd__dfxtp_1 _05_ (.CLK(clknet_3_1__leaf_clk),
    .D(t_d[5]),
    .Q(t_q[5]));
 sky130_fd_sc_hd__dfxtp_1 _06_ (.CLK(clknet_3_5__leaf_clk),
    .D(t_d[6]),
    .Q(t_q[6]));
 sky130_fd_sc_hd__dfxtp_1 _07_ (.CLK(clknet_3_5__leaf_clk),
    .D(t_d[7]),
    .Q(t_q[7]));
 sky130_fd_sc_hd__dfxtp_1 _08_ (.CLK(clknet_3_1__leaf_clk),
    .D(t_d[8]),
    .Q(t_q[8]));
 sky130_fd_sc_hd__dfxtp_1 _09_ (.CLK(clknet_3_0__leaf_clk),
    .D(t_d[9]),
    .Q(t_q[9]));
 sky130_fd_sc_hd__dfxtp_1 _10_ (.CLK(clknet_3_4__leaf_clk),
    .D(t_d[10]),
    .Q(t_q[10]));
 sky130_fd_sc_hd__dfxtp_1 _11_ (.CLK(clknet_3_1__leaf_clk),
    .D(t_d[11]),
    .Q(t_q[11]));
 sky130_fd_sc_hd__dfxtp_1 _12_ (.CLK(clknet_3_0__leaf_clk),
    .D(t_d[12]),
    .Q(t_q[12]));
 sky130_fd_sc_hd__dfxtp_1 _13_ (.CLK(clknet_3_1__leaf_clk),
    .D(t_d[13]),
    .Q(t_q[13]));
 sky130_fd_sc_hd__dfxtp_1 _14_ (.CLK(clknet_3_4__leaf_clk),
    .D(t_d[14]),
    .Q(t_q[14]));
 sky130_fd_sc_hd__dfxtp_1 _15_ (.CLK(clknet_3_0__leaf_clk),
    .D(t_d[15]),
    .Q(t_q[15]));
 sky130_fd_sc_hd__dfxtp_1 _16_ (.CLK(clknet_3_7__leaf_clk),
    .D(t_d[16]),
    .Q(t_q[16]));
 sky130_fd_sc_hd__dfxtp_1 _17_ (.CLK(clknet_3_4__leaf_clk),
    .D(t_d[17]),
    .Q(t_q[17]));
 sky130_fd_sc_hd__dfxtp_1 _18_ (.CLK(clknet_3_7__leaf_clk),
    .D(t_d[18]),
    .Q(t_q[18]));
 sky130_fd_sc_hd__dfxtp_1 _19_ (.CLK(clknet_3_4__leaf_clk),
    .D(t_d[19]),
    .Q(t_q[19]));
 sky130_fd_sc_hd__dfxtp_1 _20_ (.CLK(clknet_3_4__leaf_clk),
    .D(t_d[20]),
    .Q(t_q[20]));
 sky130_fd_sc_hd__dfxtp_1 _21_ (.CLK(clknet_3_1__leaf_clk),
    .D(t_d[21]),
    .Q(t_q[21]));
 sky130_fd_sc_hd__dfxtp_1 _22_ (.CLK(clknet_3_7__leaf_clk),
    .D(t_d[22]),
    .Q(t_q[22]));
 sky130_fd_sc_hd__dfxtp_1 _23_ (.CLK(clknet_3_5__leaf_clk),
    .D(t_d[23]),
    .Q(t_q[23]));
 sky130_fd_sc_hd__dfxtp_1 _24_ (.CLK(clknet_3_4__leaf_clk),
    .D(t_d[24]),
    .Q(t_q[24]));
 sky130_fd_sc_hd__dfxtp_1 _25_ (.CLK(clknet_3_1__leaf_clk),
    .D(t_d[25]),
    .Q(t_q[25]));
 sky130_fd_sc_hd__dfxtp_1 _26_ (.CLK(clknet_3_7__leaf_clk),
    .D(t_d[26]),
    .Q(t_q[26]));
 sky130_fd_sc_hd__dfxtp_1 _27_ (.CLK(clknet_3_0__leaf_clk),
    .D(t_d[27]),
    .Q(t_q[27]));
 sky130_fd_sc_hd__dfxtp_1 _28_ (.CLK(clknet_3_5__leaf_clk),
    .D(t_d[28]),
    .Q(t_q[28]));
 sky130_fd_sc_hd__dfxtp_1 _29_ (.CLK(clknet_3_0__leaf_clk),
    .D(t_d[29]),
    .Q(t_q[29]));
 sky130_fd_sc_hd__dfxtp_1 _30_ (.CLK(clknet_3_0__leaf_clk),
    .D(t_d[30]),
    .Q(t_q[30]));
 sky130_fd_sc_hd__dfxtp_1 _31_ (.CLK(clknet_3_7__leaf_clk),
    .D(din[9]),
    .Q(t_q[31]));
 sky130_fd_sc_hd__dfxtp_1 _32_ (.CLK(clknet_3_7__leaf_clk),
    .D(t_d[32]),
    .Q(t_q[32]));
 sky130_fd_sc_hd__dfxtp_1 _33_ (.CLK(clknet_3_7__leaf_clk),
    .D(t_d[33]),
    .Q(t_q[33]));
 sky130_fd_sc_hd__dfxtp_1 _34_ (.CLK(clknet_3_6__leaf_clk),
    .D(t_d[34]),
    .Q(t_q[34]));
 sky130_fd_sc_hd__dfxtp_1 _35_ (.CLK(clknet_3_6__leaf_clk),
    .D(t_d[35]),
    .Q(t_q[35]));
 sky130_fd_sc_hd__dfxtp_1 _36_ (.CLK(clknet_3_6__leaf_clk),
    .D(t_d[36]),
    .Q(t_q[36]));
 sky130_fd_sc_hd__dfxtp_1 _37_ (.CLK(clknet_3_0__leaf_clk),
    .D(t_d[37]),
    .Q(t_q[37]));
 sky130_fd_sc_hd__dfxtp_1 _38_ (.CLK(clknet_3_6__leaf_clk),
    .D(t_d[38]),
    .Q(t_q[38]));
 sky130_fd_sc_hd__dfxtp_1 _39_ (.CLK(clknet_3_7__leaf_clk),
    .D(t_d[39]),
    .Q(t_q[39]));
 sky130_fd_sc_hd__dfxtp_1 _40_ (.CLK(clknet_3_0__leaf_clk),
    .D(t_d[40]),
    .Q(t_q[40]));
 sky130_fd_sc_hd__dfxtp_1 _41_ (.CLK(clknet_3_1__leaf_clk),
    .D(t_d[41]),
    .Q(t_q[41]));
 sky130_fd_sc_hd__dfxtp_1 _42_ (.CLK(clknet_3_6__leaf_clk),
    .D(t_d[42]),
    .Q(t_q[42]));
 sky130_fd_sc_hd__dfxtp_1 _43_ (.CLK(clknet_3_2__leaf_clk),
    .D(t_d[43]),
    .Q(t_q[43]));
 sky130_fd_sc_hd__dfxtp_1 _44_ (.CLK(clknet_3_2__leaf_clk),
    .D(t_d[44]),
    .Q(t_q[44]));
 sky130_fd_sc_hd__dfxtp_1 _45_ (.CLK(clknet_3_2__leaf_clk),
    .D(t_d[45]),
    .Q(t_q[45]));
 sky130_fd_sc_hd__dfxtp_1 _46_ (.CLK(clknet_3_6__leaf_clk),
    .D(t_d[46]),
    .Q(t_q[46]));
 sky130_fd_sc_hd__dfxtp_1 _47_ (.CLK(clknet_3_2__leaf_clk),
    .D(t_d[47]),
    .Q(t_q[47]));
 sky130_fd_sc_hd__dfxtp_1 _48_ (.CLK(clknet_3_6__leaf_clk),
    .D(t_d[48]),
    .Q(t_q[48]));
 sky130_fd_sc_hd__dfxtp_1 _49_ (.CLK(clknet_3_3__leaf_clk),
    .D(t_d[49]),
    .Q(t_q[49]));
 sky130_fd_sc_hd__dfxtp_1 _50_ (.CLK(clknet_3_3__leaf_clk),
    .D(t_d[50]),
    .Q(t_q[50]));
 sky130_fd_sc_hd__dfxtp_1 _51_ (.CLK(clknet_3_3__leaf_clk),
    .D(t_d[51]),
    .Q(t_q[51]));
 sky130_fd_sc_hd__dfxtp_1 _52_ (.CLK(clknet_3_3__leaf_clk),
    .D(t_d[52]),
    .Q(t_q[52]));
 sky130_fd_sc_hd__dfxtp_1 _53_ (.CLK(clknet_3_3__leaf_clk),
    .D(t_d[53]),
    .Q(t_q[53]));
 sky130_fd_sc_hd__dfxtp_1 _54_ (.CLK(clknet_3_6__leaf_clk),
    .D(t_d[54]),
    .Q(t_q[54]));
 sky130_fd_sc_hd__dfxtp_1 _55_ (.CLK(clknet_3_3__leaf_clk),
    .D(t_d[55]),
    .Q(t_q[55]));
 sky130_fd_sc_hd__dfxtp_1 _56_ (.CLK(clknet_3_3__leaf_clk),
    .D(t_d[56]),
    .Q(t_q[56]));
 sky130_fd_sc_hd__dfxtp_1 _57_ (.CLK(clknet_3_2__leaf_clk),
    .D(t_d[57]),
    .Q(t_q[57]));
 sky130_fd_sc_hd__dfxtp_1 _58_ (.CLK(clknet_3_3__leaf_clk),
    .D(t_d[58]),
    .Q(t_q[58]));
 sky130_fd_sc_hd__dfxtp_1 _59_ (.CLK(clknet_3_2__leaf_clk),
    .D(t_d[59]),
    .Q(t_q[59]));
 sky130_fd_sc_hd__dfxtp_1 _60_ (.CLK(clknet_3_2__leaf_clk),
    .D(t_d[60]),
    .Q(t_q[60]));
 sky130_fd_sc_hd__dfxtp_1 _61_ (.CLK(clknet_3_2__leaf_clk),
    .D(t_d[61]),
    .Q(t_q[61]));
 sky130_fd_sc_hd__dfxtp_1 _62_ (.CLK(clknet_3_2__leaf_clk),
    .D(t_d[62]),
    .Q(t_q[62]));
 sky130_fd_sc_hd__dfxtp_1 _63_ (.CLK(clknet_3_5__leaf_clk),
    .D(din[0]),
    .Q(b_q[0]));
 sky130_fd_sc_hd__dfxtp_1 _64_ (.CLK(clknet_3_5__leaf_clk),
    .D(din[1]),
    .Q(b_q[1]));
 sky130_fd_sc_hd__dfxtp_1 _65_ (.CLK(clknet_3_5__leaf_clk),
    .D(din[2]),
    .Q(b_q[2]));
 sky130_fd_sc_hd__dfxtp_1 _66_ (.CLK(clknet_3_5__leaf_clk),
    .D(din[3]),
    .Q(b_q[3]));
 sky130_fd_sc_hd__buf_4 clkbuf_0_clk (.A(clk),
    .X(clknet_0_clk));
 sky130_fd_sc_hd__buf_4 clkbuf_3_0__f_clk (.A(clknet_0_clk),
    .X(clknet_3_0__leaf_clk));
 sky130_fd_sc_hd__buf_4 clkbuf_3_1__f_clk (.A(clknet_0_clk),
    .X(clknet_3_1__leaf_clk));
 sky130_fd_sc_hd__buf_4 clkbuf_3_2__f_clk (.A(clknet_0_clk),
    .X(clknet_3_2__leaf_clk));
 sky130_fd_sc_hd__buf_4 clkbuf_3_3__f_clk (.A(clknet_0_clk),
    .X(clknet_3_3__leaf_clk));
 sky130_fd_sc_hd__buf_4 clkbuf_3_4__f_clk (.A(clknet_0_clk),
    .X(clknet_3_4__leaf_clk));
 sky130_fd_sc_hd__buf_4 clkbuf_3_5__f_clk (.A(clknet_0_clk),
    .X(clknet_3_5__leaf_clk));
 sky130_fd_sc_hd__buf_4 clkbuf_3_6__f_clk (.A(clknet_0_clk),
    .X(clknet_3_6__leaf_clk));
 sky130_fd_sc_hd__buf_4 clkbuf_3_7__f_clk (.A(clknet_0_clk),
    .X(clknet_3_7__leaf_clk));
 sky130_fd_sc_hd__inv_1 clkload0 (.A(clknet_3_1__leaf_clk));
 sky130_fd_sc_hd__inv_1 clkload1 (.A(clknet_3_3__leaf_clk));
 sky130_fd_sc_hd__inv_1 clkload2 (.A(clknet_3_5__leaf_clk));
 sky130_fd_sc_hd__inv_1 clkload3 (.A(clknet_3_6__leaf_clk));
 sky130_fd_sc_hd__inv_1 clkload4 (.A(clknet_3_7__leaf_clk));
 sky130_fd_sc_hd__clkbuf_1 \u_dec/_041_  (.A(din[8]),
    .X(\u_dec/_021_ ));
 sky130_fd_sc_hd__clkbuf_1 \u_dec/_042_  (.A(din[9]),
    .X(\u_dec/_022_ ));
 sky130_fd_sc_hd__nand2_1 \u_dec/_043_  (.A(\u_dec/_021_ ),
    .B(\u_dec/_022_ ),
    .Y(\u_dec/_023_ ));
 sky130_fd_sc_hd__inv_1 \u_dec/_045_  (.A(\u_dec/net11 ),
    .Y(t_d[47]));
 sky130_fd_sc_hd__clkbuf_1 \u_dec/_046_  (.A(din[7]),
    .X(\u_dec/_025_ ));
 sky130_fd_sc_hd__inv_1 \u_dec/_047_  (.A(\u_dec/_025_ ),
    .Y(\u_dec/_026_ ));
 sky130_fd_sc_hd__nor2_1 \u_dec/_048_  (.A(\u_dec/_026_ ),
    .B(\u_dec/net11 ),
    .Y(t_d[55]));
 sky130_fd_sc_hd__clkbuf_1 \u_dec/_049_  (.A(din[7]),
    .X(\u_dec/_027_ ));
 sky130_fd_sc_hd__clkbuf_1 \u_dec/_050_  (.A(din[6]),
    .X(\u_dec/_028_ ));
 sky130_fd_sc_hd__nand2_1 \u_dec/_051_  (.A(\u_dec/_027_ ),
    .B(\u_dec/_028_ ),
    .Y(\u_dec/_029_ ));
 sky130_fd_sc_hd__nor2_1 \u_dec/_052_  (.A(\u_dec/net11 ),
    .B(\u_dec/_029_ ),
    .Y(t_d[59]));
 sky130_fd_sc_hd__clkbuf_1 \u_dec/_053_  (.A(din[5]),
    .X(\u_dec/_030_ ));
 sky130_fd_sc_hd__nand3_1 \u_dec/_054_  (.A(\u_dec/_027_ ),
    .B(\u_dec/_028_ ),
    .C(\u_dec/_030_ ),
    .Y(\u_dec/_031_ ));
 sky130_fd_sc_hd__nor2_1 \u_dec/_055_  (.A(\u_dec/net11 ),
    .B(\u_dec/_031_ ),
    .Y(t_d[61]));
 sky130_fd_sc_hd__clkbuf_1 \u_dec/_057_  (.A(din[4]),
    .X(\u_dec/_033_ ));
 sky130_fd_sc_hd__nand2_1 \u_dec/_058_  (.A(\u_dec/_030_ ),
    .B(\u_dec/_033_ ),
    .Y(\u_dec/_034_ ));
 sky130_fd_sc_hd__nor3_1 \u_dec/_059_  (.A(\u_dec/net11 ),
    .B(\u_dec/_029_ ),
    .C(\u_dec/_034_ ),
    .Y(t_d[62]));
 sky130_fd_sc_hd__o211ai_1 \u_dec/_060_  (.A1(din[5]),
    .A2(\u_dec/_033_ ),
    .B1(\u_dec/_027_ ),
    .C1(\u_dec/_028_ ),
    .Y(\u_dec/_035_ ));
 sky130_fd_sc_hd__nor2_1 \u_dec/_061_  (.A(\u_dec/net11 ),
    .B(\u_dec/_035_ ),
    .Y(t_d[60]));
 sky130_fd_sc_hd__a21oi_1 \u_dec/_062_  (.A1(din[5]),
    .A2(\u_dec/_033_ ),
    .B1(din[6]),
    .Y(\u_dec/_036_ ));
 sky130_fd_sc_hd__nor3_1 \u_dec/_063_  (.A(\u_dec/_026_ ),
    .B(\u_dec/net11 ),
    .C(\u_dec/_036_ ),
    .Y(t_d[58]));
 sky130_fd_sc_hd__o21ai_0 \u_dec/_064_  (.A1(din[6]),
    .A2(din[5]),
    .B1(\u_dec/_025_ ),
    .Y(\u_dec/_037_ ));
 sky130_fd_sc_hd__nor2_1 \u_dec/_065_  (.A(\u_dec/net11 ),
    .B(\u_dec/_037_ ),
    .Y(t_d[57]));
 sky130_fd_sc_hd__o31ai_1 \u_dec/_066_  (.A1(din[6]),
    .A2(din[5]),
    .A3(\u_dec/_033_ ),
    .B1(\u_dec/_027_ ),
    .Y(\u_dec/_038_ ));
 sky130_fd_sc_hd__nor2_1 \u_dec/_067_  (.A(\u_dec/net11 ),
    .B(\u_dec/_038_ ),
    .Y(t_d[56]));
 sky130_fd_sc_hd__nor2_1 \u_dec/_068_  (.A(\u_dec/_025_ ),
    .B(din[6]),
    .Y(\u_dec/_039_ ));
 sky130_fd_sc_hd__nor2_1 \u_dec/_069_  (.A(\u_dec/net11 ),
    .B(\u_dec/_039_ ),
    .Y(t_d[51]));
 sky130_fd_sc_hd__a21oi_1 \u_dec/_070_  (.A1(\u_dec/_030_ ),
    .A2(\u_dec/_033_ ),
    .B1(\u_dec/_025_ ),
    .Y(\u_dec/_040_ ));
 sky130_fd_sc_hd__nor3_1 \u_dec/_071_  (.A(\u_dec/net12 ),
    .B(\u_dec/_039_ ),
    .C(\u_dec/_040_ ),
    .Y(t_d[54]));
 sky130_fd_sc_hd__a21oi_1 \u_dec/_072_  (.A1(\u_dec/_028_ ),
    .A2(\u_dec/_030_ ),
    .B1(\u_dec/_025_ ),
    .Y(\u_dec/_000_ ));
 sky130_fd_sc_hd__nor2_1 \u_dec/_073_  (.A(\u_dec/net12 ),
    .B(\u_dec/_000_ ),
    .Y(t_d[53]));
 sky130_fd_sc_hd__nor3_1 \u_dec/_074_  (.A(\u_dec/_025_ ),
    .B(din[5]),
    .C(\u_dec/_033_ ),
    .Y(\u_dec/_001_ ));
 sky130_fd_sc_hd__nor3_1 \u_dec/_075_  (.A(\u_dec/net12 ),
    .B(\u_dec/_039_ ),
    .C(\u_dec/_001_ ),
    .Y(t_d[52]));
 sky130_fd_sc_hd__a21oi_1 \u_dec/_076_  (.A1(\u_dec/_034_ ),
    .A2(\u_dec/_039_ ),
    .B1(\u_dec/net12 ),
    .Y(t_d[50]));
 sky130_fd_sc_hd__nor3_1 \u_dec/_077_  (.A(\u_dec/_025_ ),
    .B(\u_dec/_028_ ),
    .C(\u_dec/_030_ ),
    .Y(\u_dec/_002_ ));
 sky130_fd_sc_hd__nor2_1 \u_dec/_078_  (.A(\u_dec/net12 ),
    .B(\u_dec/_002_ ),
    .Y(t_d[49]));
 sky130_fd_sc_hd__nor4_1 \u_dec/_079_  (.A(\u_dec/_025_ ),
    .B(din[6]),
    .C(din[5]),
    .D(din[4]),
    .Y(\u_dec/_003_ ));
 sky130_fd_sc_hd__nor2_1 \u_dec/_080_  (.A(\u_dec/_023_ ),
    .B(\u_dec/_003_ ),
    .Y(t_d[48]));
 sky130_fd_sc_hd__inv_1 \u_dec/_081_  (.A(\u_dec/_021_ ),
    .Y(\u_dec/_004_ ));
 sky130_fd_sc_hd__inv_1 \u_dec/_083_  (.A(\u_dec/_022_ ),
    .Y(\u_dec/_006_ ));
 sky130_fd_sc_hd__a21oi_1 \u_dec/_085_  (.A1(\u_dec/net10 ),
    .A2(\u_dec/_029_ ),
    .B1(\u_dec/net9 ),
    .Y(t_d[43]));
 sky130_fd_sc_hd__a41oi_1 \u_dec/_087_  (.A1(\u_dec/_027_ ),
    .A2(\u_dec/_028_ ),
    .A3(\u_dec/_030_ ),
    .A4(\u_dec/_033_ ),
    .B1(\u_dec/_021_ ),
    .Y(\u_dec/_009_ ));
 sky130_fd_sc_hd__nor2_1 \u_dec/_088_  (.A(\u_dec/_006_ ),
    .B(\u_dec/_009_ ),
    .Y(t_d[46]));
 sky130_fd_sc_hd__nor2_1 \u_dec/_089_  (.A(\u_dec/_027_ ),
    .B(\u_dec/_021_ ),
    .Y(\u_dec/_010_ ));
 sky130_fd_sc_hd__nor2_1 \u_dec/_090_  (.A(\u_dec/net9 ),
    .B(\u_dec/_010_ ),
    .Y(t_d[39]));
 sky130_fd_sc_hd__a21oi_1 \u_dec/_091_  (.A1(\u_dec/net10 ),
    .A2(\u_dec/_031_ ),
    .B1(\u_dec/net9 ),
    .Y(t_d[45]));
 sky130_fd_sc_hd__a21oi_1 \u_dec/_092_  (.A1(\u_dec/net10 ),
    .A2(\u_dec/_035_ ),
    .B1(\u_dec/net9 ),
    .Y(t_d[44]));
 sky130_fd_sc_hd__o31ai_1 \u_dec/_093_  (.A1(\u_dec/_026_ ),
    .A2(\u_dec/_006_ ),
    .A3(\u_dec/_036_ ),
    .B1(\u_dec/net12 ),
    .Y(t_d[42]));
 sky130_fd_sc_hd__a21oi_1 \u_dec/_094_  (.A1(\u_dec/net10 ),
    .A2(\u_dec/_037_ ),
    .B1(\u_dec/net9 ),
    .Y(t_d[41]));
 sky130_fd_sc_hd__a21oi_1 \u_dec/_095_  (.A1(\u_dec/net10 ),
    .A2(\u_dec/_038_ ),
    .B1(\u_dec/net9 ),
    .Y(t_d[40]));
 sky130_fd_sc_hd__o21ai_0 \u_dec/_096_  (.A1(\u_dec/_025_ ),
    .A2(din[6]),
    .B1(\u_dec/_022_ ),
    .Y(\u_dec/_011_ ));
 sky130_fd_sc_hd__nand2_1 \u_dec/_097_  (.A(\u_dec/net12 ),
    .B(\u_dec/_011_ ),
    .Y(t_d[35]));
 sky130_fd_sc_hd__o21ai_0 \u_dec/_098_  (.A1(\u_dec/_011_ ),
    .A2(\u_dec/_040_ ),
    .B1(\u_dec/net12 ),
    .Y(t_d[38]));
 sky130_fd_sc_hd__a21oi_1 \u_dec/_099_  (.A1(\u_dec/net10 ),
    .A2(\u_dec/_000_ ),
    .B1(\u_dec/net9 ),
    .Y(t_d[37]));
 sky130_fd_sc_hd__o21ai_0 \u_dec/_100_  (.A1(\u_dec/_011_ ),
    .A2(\u_dec/_001_ ),
    .B1(\u_dec/net12 ),
    .Y(t_d[36]));
 sky130_fd_sc_hd__a21oi_1 \u_dec/_101_  (.A1(\u_dec/_036_ ),
    .A2(\u_dec/_010_ ),
    .B1(\u_dec/net9 ),
    .Y(t_d[34]));
 sky130_fd_sc_hd__a21oi_1 \u_dec/_102_  (.A1(\u_dec/net10 ),
    .A2(\u_dec/_002_ ),
    .B1(\u_dec/net8 ),
    .Y(t_d[33]));
 sky130_fd_sc_hd__a21oi_1 \u_dec/_103_  (.A1(\u_dec/_004_ ),
    .A2(\u_dec/_003_ ),
    .B1(\u_dec/net8 ),
    .Y(t_d[32]));
 sky130_fd_sc_hd__nor2_1 \u_dec/_104_  (.A(\u_dec/_021_ ),
    .B(\u_dec/_022_ ),
    .Y(\u_dec/_012_ ));
 sky130_fd_sc_hd__inv_1 \u_dec/_106_  (.A(\u_dec/net7 ),
    .Y(t_d[15]));
 sky130_fd_sc_hd__a31oi_1 \u_dec/_107_  (.A1(\u_dec/_027_ ),
    .A2(\u_dec/_021_ ),
    .A3(\u_dec/_028_ ),
    .B1(\u_dec/_022_ ),
    .Y(\u_dec/_014_ ));
 sky130_fd_sc_hd__inv_1 \u_dec/_108_  (.A(\u_dec/_014_ ),
    .Y(t_d[27]));
 sky130_fd_sc_hd__a21oi_1 \u_dec/_109_  (.A1(\u_dec/net9 ),
    .A2(\u_dec/_034_ ),
    .B1(\u_dec/_014_ ),
    .Y(t_d[30]));
 sky130_fd_sc_hd__nand2_1 \u_dec/_110_  (.A(\u_dec/_027_ ),
    .B(\u_dec/_021_ ),
    .Y(\u_dec/_015_ ));
 sky130_fd_sc_hd__nand2_1 \u_dec/_111_  (.A(\u_dec/net8 ),
    .B(\u_dec/_015_ ),
    .Y(t_d[23]));
 sky130_fd_sc_hd__o21ai_0 \u_dec/_112_  (.A1(\u_dec/net10 ),
    .A2(\u_dec/_031_ ),
    .B1(\u_dec/net9 ),
    .Y(t_d[29]));
 sky130_fd_sc_hd__nor3_1 \u_dec/_113_  (.A(\u_dec/_030_ ),
    .B(\u_dec/_022_ ),
    .C(\u_dec/_033_ ),
    .Y(\u_dec/_016_ ));
 sky130_fd_sc_hd__nor2_1 \u_dec/_114_  (.A(\u_dec/_014_ ),
    .B(\u_dec/_016_ ),
    .Y(t_d[28]));
 sky130_fd_sc_hd__o21ai_0 \u_dec/_115_  (.A1(\u_dec/_015_ ),
    .A2(\u_dec/_036_ ),
    .B1(\u_dec/_006_ ),
    .Y(t_d[26]));
 sky130_fd_sc_hd__o21ai_0 \u_dec/_116_  (.A1(\u_dec/_004_ ),
    .A2(\u_dec/_037_ ),
    .B1(\u_dec/net8 ),
    .Y(t_d[25]));
 sky130_fd_sc_hd__o21ai_0 \u_dec/_117_  (.A1(\u_dec/_030_ ),
    .A2(\u_dec/_033_ ),
    .B1(\u_dec/_027_ ),
    .Y(\u_dec/_017_ ));
 sky130_fd_sc_hd__a21oi_1 \u_dec/_118_  (.A1(\u_dec/_027_ ),
    .A2(\u_dec/_028_ ),
    .B1(\u_dec/_022_ ),
    .Y(\u_dec/_018_ ));
 sky130_fd_sc_hd__a21oi_1 \u_dec/_119_  (.A1(\u_dec/_017_ ),
    .A2(\u_dec/_018_ ),
    .B1(\u_dec/_012_ ),
    .Y(t_d[24]));
 sky130_fd_sc_hd__nor3_1 \u_dec/_120_  (.A(\u_dec/_025_ ),
    .B(\u_dec/_028_ ),
    .C(\u_dec/_022_ ),
    .Y(\u_dec/_019_ ));
 sky130_fd_sc_hd__nor2_1 \u_dec/_121_  (.A(\u_dec/_012_ ),
    .B(\u_dec/_019_ ),
    .Y(t_d[19]));
 sky130_fd_sc_hd__o31ai_1 \u_dec/_122_  (.A1(\u_dec/_004_ ),
    .A2(\u_dec/_039_ ),
    .A3(\u_dec/_040_ ),
    .B1(\u_dec/net8 ),
    .Y(t_d[22]));
 sky130_fd_sc_hd__o21ai_0 \u_dec/_123_  (.A1(\u_dec/_004_ ),
    .A2(\u_dec/_000_ ),
    .B1(\u_dec/net8 ),
    .Y(t_d[21]));
 sky130_fd_sc_hd__o31ai_1 \u_dec/_124_  (.A1(\u_dec/_004_ ),
    .A2(\u_dec/_039_ ),
    .A3(\u_dec/_001_ ),
    .B1(\u_dec/net8 ),
    .Y(t_d[20]));
 sky130_fd_sc_hd__a21oi_1 \u_dec/_125_  (.A1(\u_dec/_034_ ),
    .A2(\u_dec/_019_ ),
    .B1(\u_dec/_012_ ),
    .Y(t_d[18]));
 sky130_fd_sc_hd__o21ai_0 \u_dec/_126_  (.A1(\u_dec/_004_ ),
    .A2(\u_dec/_002_ ),
    .B1(\u_dec/net8 ),
    .Y(t_d[17]));
 sky130_fd_sc_hd__o21ai_0 \u_dec/_127_  (.A1(\u_dec/_004_ ),
    .A2(\u_dec/_003_ ),
    .B1(\u_dec/net8 ),
    .Y(t_d[16]));
 sky130_fd_sc_hd__nand2_1 \u_dec/_128_  (.A(\u_dec/net8 ),
    .B(\u_dec/_009_ ),
    .Y(t_d[14]));
 sky130_fd_sc_hd__or3_1 \u_dec/_129_  (.A(din[7]),
    .B(\u_dec/_021_ ),
    .C(\u_dec/_022_ ),
    .X(t_d[7]));
 sky130_fd_sc_hd__nand2_1 \u_dec/_130_  (.A(\u_dec/_031_ ),
    .B(\u_dec/net7 ),
    .Y(t_d[13]));
 sky130_fd_sc_hd__nand2_1 \u_dec/_131_  (.A(\u_dec/_035_ ),
    .B(\u_dec/net7 ),
    .Y(t_d[12]));
 sky130_fd_sc_hd__nand2_1 \u_dec/_132_  (.A(\u_dec/_029_ ),
    .B(\u_dec/net7 ),
    .Y(t_d[11]));
 sky130_fd_sc_hd__o21ai_0 \u_dec/_133_  (.A1(\u_dec/_026_ ),
    .A2(\u_dec/_036_ ),
    .B1(\u_dec/_012_ ),
    .Y(t_d[10]));
 sky130_fd_sc_hd__nand2_1 \u_dec/_134_  (.A(\u_dec/_037_ ),
    .B(\u_dec/net7 ),
    .Y(t_d[9]));
 sky130_fd_sc_hd__nand2_1 \u_dec/_135_  (.A(\u_dec/_038_ ),
    .B(\u_dec/net7 ),
    .Y(t_d[8]));
 sky130_fd_sc_hd__nand2_1 \u_dec/_136_  (.A(\u_dec/_039_ ),
    .B(\u_dec/net7 ),
    .Y(t_d[3]));
 sky130_fd_sc_hd__a31o_2 \u_dec/_137_  (.A1(\u_dec/_028_ ),
    .A2(\u_dec/_030_ ),
    .A3(\u_dec/_033_ ),
    .B1(t_d[7]),
    .X(t_d[6]));
 sky130_fd_sc_hd__nand2_1 \u_dec/_138_  (.A(\u_dec/_000_ ),
    .B(\u_dec/net7 ),
    .Y(t_d[5]));
 sky130_fd_sc_hd__o21ai_0 \u_dec/_139_  (.A1(\u_dec/_039_ ),
    .A2(\u_dec/_001_ ),
    .B1(\u_dec/net7 ),
    .Y(t_d[4]));
 sky130_fd_sc_hd__nand3_1 \u_dec/_140_  (.A(\u_dec/_034_ ),
    .B(\u_dec/_039_ ),
    .C(\u_dec/net7 ),
    .Y(t_d[2]));
 sky130_fd_sc_hd__nor2_1 \u_dec/_141_  (.A(\u_dec/_021_ ),
    .B(\u_dec/_030_ ),
    .Y(\u_dec/_020_ ));
 sky130_fd_sc_hd__nand2_1 \u_dec/_142_  (.A(\u_dec/_020_ ),
    .B(\u_dec/_019_ ),
    .Y(t_d[1]));
 sky130_fd_sc_hd__nand2_1 \u_dec/_143_  (.A(\u_dec/_003_ ),
    .B(\u_dec/_012_ ),
    .Y(t_d[0]));
 sky130_fd_sc_hd__buf_4 \u_dec/place10  (.A(\u_dec/_004_ ),
    .X(\u_dec/net10 ));
 sky130_fd_sc_hd__buf_4 \u_dec/place11  (.A(\u_dec/net12 ),
    .X(\u_dec/net11 ));
 sky130_fd_sc_hd__buf_4 \u_dec/place12  (.A(\u_dec/_023_ ),
    .X(\u_dec/net12 ));
 sky130_fd_sc_hd__buf_4 \u_dec/place7  (.A(\u_dec/_012_ ),
    .X(\u_dec/net7 ));
 sky130_fd_sc_hd__buf_4 \u_dec/place8  (.A(\u_dec/_006_ ),
    .X(\u_dec/net8 ));
 sky130_fd_sc_hd__buf_4 \u_dec/place9  (.A(\u_dec/_006_ ),
    .X(\u_dec/net9 ));
endmodule
