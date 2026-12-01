# Research on deadman state during tapping process  

## ABSTRACT  

The deficient iron amount and salamander depth on deadman state is discussed. Meanwhile, the relationship between deadman state and differential pressure of BF is analysed. The results show that deadman of $5500\;\mathrm{m}^{3}$ BF is floating during regular production and the range of floating height is 0.23–0.30 m. When the mud mushroom cannot be formed or cracks during tapping process, the range of floating height is 0.38-0.45 m. The upward movement of deadman can result in the reduction of coke size and porosity, which is one of the key factors that causes holding hot blast.  

**KEYWORDS** Blast furnace (BF); tapping; deadman; taphole depth; deficient iron amount; salamander

## Introduction

Hearth erosion is the limiting step for blast furnace (BF) campaigns. Circulating flow of hot metal is one of the main reasons leading to hearth erosion [1-11]. Deadman state has much influence on the hot metal flow. Thus, many efforts have been made in the study of deadman state. Li [12] studied the relation between deadman state and hearth erosion, and the results indicated that the BF hearth with sitting deadman has formed elephant-foot-shaped erosion easily and floating deadman can result in sidewall erosion and thermocouple temperature increase. Wang [13] studied the influence of deadman state on the hot metal flow, and the results indicated that floating deadman could reduce circulating flow of hot metal and sidewall erosion. Therefore, controlling deadman state is very important for protecting furnace hearth and prolonging BF campaign.

Zhu et al. [14] conducted force analysis of deadman and determined the smallest salamander depth for deadman floating. Saxen [15] established the mechanical model of deadman which is used to calculate the influence of coke porosity, furnace hearth shape and deadman state on the hot metal level and slag-out delay. However, previous researchers did not consider the influence of tapping parameters, such as taphole depth, angle and deficient iron amount, on deadman state. Meanwhile, there is still no report about the influence of deadman state on the BF operation parameters.

In this paper, a deadman state model during tapping process is established. The influence of taphole depth, deficient iron amount and salamander depth on deadman floating height is considered and the effect of deadman state on the BF operation parameters is analysed during tapping process.

## Deadman State Model

## Tapping Process

At present, most large BFs have four tapping holes. Two of them are generally used for continuous tapping for JingTang 5500 $\mathsf{m}^{3}$ BF. For convenience of calculation, tapping period of taphole a (b) is defined as the interval from taphole b (a) plugging to taphole a (b) plugging, as shown in Figure 1. The line (1) and (2) stand for the tapping time sequence of taphole a and b, respectively. The line (3) is the schematic diagram of tapping process.

## Assumptions

(1) Taphole depth is constant during tapping process.

(2) The total amount of discharging slag is in proportion to the iron.

(3) The space below the taphole is filled with hot metal and the slag is discharged completely when the taphole is plugged.

(4) The influence of iron and slag on stock column gravity is not considered in dripping zone.

## Mathematical model 

The whole deadman is treated as one unit. The forces on the deadman include gravity $G$, gas buoyancy $P$, iron buoyancy $F_{ir}$, slag buoyancy $F_{sr}$, and furnace friction $F_z$. When the vertical resultant force $F_r$ ($F_r = P + F_i + F_s + F_z - G$) is greater than zero, the deadman is floating and the sustaining force is equal to zero; otherwise, the deadman is sitting and the sustaining force is greater than zero.

(1) Computational formula of gas buoyancy is as follows [16]:

$$P = P_b - P_{top} - \Delta P$$

$P_b$ is the blast pressure, Pa; $P_{top}$ is the top pressure, Pa; $\Delta P$ is the pressure loss when blast passes tuyere, $\Delta P = \xi(\rho_g v_b^2/2)$, where $\rho_g$ is the gas density, kg/m³; $v_b$ is the blast velocity, m/s.

(2) Iron buoyancy:

$$F_i = \rho_i h_i g S$$

<div style="text-align: center;"><img src="imgs/img_in_image_box_228_0_989_332.jpg" alt="Image" width="63%" /></div>

<div style="text-align: center;">Figure 1</div>

$\rho_i$ is the iron density, kg/m³; $h_i$ is the iron level, m; $S$ is the hearth cross-section area, m²; $g$ is the gravitational acceleration, m/s²;

$$h_i = \frac{M_k}{\rho_i S} + Hs - L_{t,\min(a,b)}\sin\theta$$

$$M_k = M_{in} - M_{out}$$

$M_k$ is the deficient iron amount during tapping (if $M_k$ is positive, the production is greater than discharge amount; otherwise, the production is less than discharge amount), t; $\theta$ is the taphole angle, °; $L_{t,\min(a,b)}$ is the least depth of two tapholes, m; $M_{in}$ is the theoretical production, t; $M_{out}$ is the actual discharge amount, t; $Hs$ is the salamander depth which means the distance between hearth bottom and the centre line of taphole, m.

Minimum iron level during tapping period is as follows:

$$h_{i,\min} = Hs - L_{t,\min(a,b)}\sin\theta$$

## (3) Slagbuoyancy 

$$F_{s}=\rho_{s}h_{s}g S $$

$\rho_{s}$ is the slag density, kg $\mathsf{m}^{-3};h_s$ is the slag height, m.

(4) Burden gravity 

$$G=\rho_{m}V_{K}g+\rho_{c}V_{C}g $$

$\rho_{m}$ is the mixture burden density, kg $\mathsf{m}^{-3};\rho_{c}$ is the coke density, kg $\mathsf{m}^{-3};\;V_{K}$ is the volume of lump zone,$\mathsf{m}^{3};\;V_{C}$ is the volume of dripping zone,$\mathsf{m}^{3}$ 

(5) Friction between sidewall and burden [14]

$$f=2\rho_{m}V\frac{u^{0.5}d_{P}^{0.25}g^{0.75}}{A^{0.25}}$$

$u$ is the burden velocity, m $s^{-1};\;d_P$ is the mean charging material size, m.

Deadman floating height:

$$H_{d}=\frac{PS+F_{i}+F_{s}+f-G}{\rho_{i}gS}$$

$H_{d}<0$ stands for deadman floating;$H_{d}>0$ stands for deadman sitting.

This paper focuses on deadman state during tapping process. Shao and Saxen[17,18] did some research on the calculation for tapping iron velocity. In this model, the deficient iron amount is given according to the actual manufacturing parameters for simplification.

## Calculation procedure and results 

The mathematical model can calculate the deadman state in cycles. Take period a and b shown in Figure 1 as an example. The calculation procedure is as follows:

(i) When taphole a is plugged, it indicates that period a is over and period b is started. The deficient iron amount is equal to zero and the initial molten iron level can be calculated according to formula (3).

(ii) According to actual production and the discharge amount, the deficient iron amount $M_{k}$ can be calculated in real time.

(iii) Calculate deadman floating height according to formula (9).

(iv) When taphole b is plugged, it indicates that the tapping period b is over. The final molten iron level which is also the initial value in the period a can be calculated according to formula (3).

(v) The maximum and minimum deficient iron amount correspond to the range of deadman floating height during period a. When taphole a is plugged, period b is now started, so we can repeat steps (1)-(4).

Deadman state during tapping process is studied according to the design parameter and operating parameter of 5500$\mathsf{m}^{3}$ BF in Shougang Jingtang. The calculation parameters can be seen in Table 1.

Deadman state during tapping process can be calculated according to formulas (1)-(9) with parameters given in Table 1. The results can be seen in Table 2.

In Table 2, it can be seen that deadman is floating during the whole tapping process. The floating height of deadman is between 0.23 and 0.3 m. The floating height fluctuates with the molten iron level and the stroke is 0.07 m.

## Influence factors on deadman state

## Taphole depth 

Taphole inclined angle for 5500$\mathsf{m}^{3}$ BF in Shougang Jingtang is 0$\mathsf{m}$, as shown in Figure 2. The drilling depth is calculated from external wall of BF.

Figure 3 shows the influence of taphole depth on deadman state. The two curves in Figure 3 stand for the maximum floating height and minimum floating height. It can be seen that deadman floating height decreases with the increase of taphole depth. With increasing unit metre taphole depth, the deadman floating height will increase 4.2 cm. During regular production, the taphole average depth is about 4m.

<div style="text-align: center;"><html><body><table border="1"><tr><td colspan="2">Table 1. Calculation parameter list.</td><td colspan="2">Molten iron density/(kg m−3)</td></tr><tr><td>BF volume/m3</td><td>5500</td><td></td><td>7000 3000</td></tr><tr><td>Hearth diameter/m</td><td>15.5</td><td>Slag density/(kg m−3)</td><td>4</td></tr><tr><td>Salamander depth/m</td><td>3</td><td>Taphole depth/m</td><td>10</td></tr><tr><td>Blast pressure/(kg cm−-2) Top pressure/(kg cm−2)</td><td>4.8</td><td>Taphole inclination angle Tapping mode</td><td>Continuous tapping with two tapholes</td></tr><tr><td></td><td>2.7</td><td></td><td>2.8</td></tr><tr><td>Blast volume/(m³3min1)</td><td>8400</td><td>Brick thickness in taphole/m</td><td>60</td></tr><tr><td>Blast temperature/℃</td><td>1250</td><td>Tapping interval/min</td><td>289</td></tr><tr><td>Coke average diameter/mm Coke bulk density/(kg m−3)</td><td>52</td><td>Slag ratio/(kg/tFe) Average porosity of deadman</td><td>0.3</td></tr><tr><td></td><td>530</td><td>Utilisation coefficient/(t/d/m³)</td><td>2.3</td></tr><tr><td>Ore bulk density/(kg m−3)</td><td>1814</td><td>Maximum deficient iron amount during</td><td>100</td></tr><tr><td>Lumpish zone volume/m</td><td>3158</td><td>normal tapping process/t</td><td></td></tr></table></body></html></div>

<div style="text-align: center;">Table 2. Deadman state during tapping process.</div>

<div style="text-align: center;"><html><body><table border="1"><thead><tr><td>Tapping early stage</td><td>Maximum molten iron level/m</td><td>3.076</td></tr></thead><tbody><tr><td rowspan="3"></td><td>Slag level/m</td><td>3.13</td></tr><tr><td>Maximum floating height of deadman/m</td><td>0.3</td></tr><tr><td>Minimum molten iron level/m</td><td>2.79</td></tr><tr><td>Tapping late stage</td><td>Minimum floating height of deadman/m</td><td>0.23</td></tr></tbody></table></body></html></div>

Note: the distance from hearth bottom to taphole centre line, which is m.

## Deficient iron amount 

The influence of deficient iron amount on the maximum floating height is as shown in Figure 4. It can be seen that the 

<div style="text-align: center;"><img src="imgs/img_in_image_box_211_820_968_1661.jpg" alt="Image" width="63%" /></div>

<div style="text-align: center;">Figure 2 Hearth brick arrangement of S1</div>

<div style="text-align: center;"><img src="imgs/img_in_chart_box_110_26_544_359.jpg" alt="Image" width="36%" /></div>

<div style="text-align: center;">Figure 3. The influence of taphole depth on deadman state.</div>

maximum deadman floating height during tapping period increases about 7 cm when the deficient iron amount increases 100 tons. The deficient iron amount is affected by smelting intensity and tapping parameters.

The deficient iron amount is defined as the difference value between the production iron amount and tapping iron amount during tapping period of taphole a or b. During tapping period, the molten iron level is fluctuating. In the beginning of tapping period, the deficient iron amount is zero. If the actual molten iron mass flow rate is larger than the theoretical production amount, the deficient iron amount decreases, otherwise the deficient amount will increase. Generally, during actual normal process there are two tapholes for tapping in the early stage of tapping period, as shown in Figure 1, and the molten iron mass flow rate is larger than the theoretical production amount. So the deficient iron amount decreases. When one of two tapholes is plugged, the actual molten iron mass flow rate shall decrease and the deficient iron amount shall increase gradually. As the tapping process prolongs, the taphole diameter becomes larger because of the slag erosion, which causes the increase of molten iron mass flow rate, and the deficient iron amount shall decrease when the molten iron

mass flow rate is larger than the theoretical production amount. After tapping interval, the taphole which is plugged will be drilled. Since two tapholes are tapping simultaneously, the molten iron mass flow rate will increase rapidly, and the deficient iron amount shall continue to decrease. When the molten iron lever is lower than the taphole, the gas will be sprayed from BF and the taphole must be plugged, which means that the tapping period is over. As the reduction of taphole depth is not considered, the deficient iron amount is zero in the beginning of tapping period. Therefore, the deficient iron amount can reach the largest value in the middle of tapping period and deadman floating height is the largest.

<div style="text-align: center;"><img src="imgs/img_in_chart_box_111_1261_551_1586.jpg" alt="Image" width="36%" /></div>

<div style="text-align: center;">Figure 4. The influence of deficient iron amount on the maximum floating height.</div>

<div style="text-align: center;"><img src="imgs/img_in_chart_box_646_47_1091_356.jpg" alt="Image" width="37%" /></div>

<div style="text-align: center;">Figure 5. Influence of salamander on deadman state.</div>

## Salamander depth

The influence of salamander depth on the floating height is shown in Figure 5. During computational process, the taphole depth is 4m and the maximum deficient iron amount is 100 tons. The two curves denote the maximum and minimum floating height for different salamander depths. The floating height with positive value means deadman is in floating state, otherwise deadman is in sitting state. It can be seen that deadman floating height is negative when the salamander depth is less than 2.45 m, which means that deadman is always in sitting state during tapping period. When the salamander is between 2.45 and 2.65 m, deadman shall be up and down during tapping period. When the salamander is beyond 2.65 m, deadman is always in floating state during tapping period.

## Influence of deadman state on BF operation

On 11 December 2015, an iron leakage took place in the trough mouth at Shougang Jingtang 5500 m³ BF. The taphole was forced to be plugged. The slag and iron could not be discharged in time and the deficient iron amount increased rapidly, which led to holding hot blast and seriously affected the performance of BF. The whole process could be divided into four stages and the deadman floating height during this period is shown in Figure 6. The relative blast volume and lower differential pressure are shown in Figure 7.

<div style="text-align: center;"><img src="imgs/img_in_chart_box_653_1304_1104_1606.jpg" alt="Image" width="37%" /></div>

<div style="text-align: center;">Figure 6. Deadman floating height during the treating process.</div>

<div style="text-align: center;"><img src="imgs/img_in_chart_box_75_78_560_385.jpg" alt="Image" width="40%" /></div>

<div style="text-align: center;">Figure 7. Treating process during holding hot blast.</div>

In the first stage, iron leakage took place in trough mouth of No.1 taphole. No.1 taphole was plugged and No.3 taphole was plugged before ten minutes and drilled at the same time. The trough mouth reparation was finished at 21:06. In the meantime, as the mass flow rate in No.1 taphole was small, the deficient iron amount reached 250 tons. The deadman floating height was 0.41 m. The lower differential pressure increased 0.07 kPa and the blast volume decreased to 7900 Nm³/min⁻¹.

In the second stage, after No.1 taphole was tapping successfully, deadman floating height was 0.23 m. The lower differential pressure decreased gradually and blast volume recovered to 8000 Nm³/min⁻¹.

In the third stage, after No.1 taphole was tapping for 300 tons, the iron leakage took place again and No.1 taphole was forced to be plugged. During this period, the deficient iron amount was 300 tons and deadman floating height was 0.45 m. The lower differential pressure increased to 1.17 kPa and the blast volume decreased to 7900 Nm³/min⁻¹.

In the fourth stage, the trough mouth could not be repaired in short time and the BF operators decreased pulverised coal injection amount and stopped oxygen enrichment. The deadman floating height was then 0.51 m and blast volume decreased to 7700 Nm³/min⁻¹.

When deadman is floating, the coke close to the lower part of furnace hearth shall ascend upward. The closer to the lower part of furnace hearth, the more serious the coke deterioration degree. Therefore, deadman floating can result in coke size reduction and reduced permeability, which causes high bottom differential pressure and reduced blast volume. When deadman is sitting, upper coke can fill the bird's nest in raceway, which can improve the coke diameter and porosity, reduce the differential pressure and force the gas to BF centre. The deadman of 5500 m³ BF in Shougang Jingtang is in floating state and the floating height is between 0.23 and 0.3 m. The fluctuation range is less which will not have significant influence on the blast operation. However, when deadman floating height fluctuates remarkably, there will be disadvantage on BF operation.

Through the above analysis, it can be seen that deadman state has much influence on BF operation. The upward movement of deadman can result in the reduction of coke size and porosity, which is one of the key factors that causes decreasing blast volume. Therefore, during production process, slag and hot iron must be discharged in time in order to avoid the disturbance of BF due to the up and down motion of deadman.

## Conclusion

Based on the mathematical model of deadman state, the influence of taphole depth, deficient iron amount and salamander depth on deadman state has been investigated. The relationship between deadman state and differential pressure of BF has been analysed. The main conclusions are as follows:

(i) During regular production, the range of floating height is 0.23-0.30 m. When the mud mushroom cannot be formed or crack during tapping process, the range of floating height is 0.38–0.45 m.

(ii) Deadman floating height decreases with the increase of taphole depth. With increasing unit metre taphole depth, the deadman floating height will increase 4.2 cm.

(iii) The maximum deadman floating height during tapping period increases about 7 cm when the deficient iron amount increases 100 tons.

(iv) The upward movement of deadman can result in the reduction of coke size and porosity, which is one of the key factors that causes holding hot blast. Therefore, during production process, slag and hot iron must be discharged in time in order to avoid the disturbance of BF as the up and down motion of deadman.

## References

[1] Zhang HS, Ma HB. Analysis on working conditions of No. 2 Blast furnace hearth in Shougang Iron and Steel Co., Ltd. Ironmaking. 2009;28(4):10-11.

[2] Sun JD, Huang XY, Du E. Reason and control of blast furnace hearth corrosion. Iron Steel. 2015;50(6):1-4.

[3] Shibata K, Kimura Y, Shimizu M, et al. Dynamics of dead-man coke and hot metal flow in a blast furnace hearth. ISIJ Int. 1990;30(3):208-215.

[4] Liu ZJ, Zhang JL, Zuo HB, et al. Recent progress on long service life design of Chinese blast furnace hearth. ISIJ Int. 2012;52(10):1713-1723.

[5] Cheng S, Yang TJ, Xue QG. Elementary research into the design indices and the evaluation system of design for long campaign blast furnace. Iron Steel. 2000;35(5):10-12.

[6] Cheng SS, Yang TJ, Zuo HB. Mathematical model and numerical simulation of temperature field for hearth and hearth bottom of long campaign blast furnace. J Iron Steel Res. 2004;16(1):6-8.

[7] Yang ZR, Cheng SS, Zhao HB. Discussion on long campaign of blast furnace bottom in TISCO. Ironmaking. 2005;24(6):16-17.

[8] Cheng SS, Yang TJ, Xue QG, et al. Numerical simulation for the lower shaft and hearth bottom of blast furnace. J Univ Sci Technol Beijing. 2003;10(3):16-17.

[9] Zhao HB, Cheng SS, Zhao MG. Analysis of "heat transfer method" hearth and "heat isolation method" ceramic cup synthetic hearth bottom. J Univ Sci Technol Beijing. 2007;29(6):607-608.

[10] Xu WR, Zhu RL, Zhang LL, et al. Reason and control practice of hearth sidewall erosion of No.2 BF at Baosteel. Iron Steel. 2007;42(1):8-10.

[11] Zhou YD. Mechanism of garlic-head wear formed in blast furnace hearth and counter measures. Iron Steel. 1998;33(2):4-6.

[12] Ling S, Wang P, et al. Influence of floating of blast furnace deadman on molten iron flow and hearth erosion. ISIJ Int. 2015;55(11):2332-2341.

[13] Wang P, Bie W, Long HM. Influence of different deadman at flow field of hot metal in hearth. J Anhui Univ Technol. 2011;28(2):104-106.

[14] Zhu JF, Zhao HB, Cheng SS, et al. Force analysis and calculation of deadman in a blast furnace hearth. J Univ Sci Technol Beijing. 2009;31(7):907-910.

[15] Brannbacka J, Saxen H. Model analysis of operation of the blast furnace hearth with a sitting and floating dead man. ISIJ Int. 2003;43(10):1519-1527.

[16] Zhang XZ. Metallurgical transport phenomenon theory. Beijing: Metallurgical Industry Press; 1998.

[17] Shao L, Saxen H. A simulation study of blast furnace hearth drainage using a two-phase flow model of the taphole. ISIJ Int. 2011;51(2):228-235.

[18] Shao L, Saxen H. A simulation study of two-liquid flow in taphole of the blast furnace. ISIJ Int. 2013;53(6):988-994.