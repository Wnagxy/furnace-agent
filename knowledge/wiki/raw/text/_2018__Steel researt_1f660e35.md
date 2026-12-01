# On-Line Estimation of Liquid Levels in the Blast Furnace Hearth  

An on-line model of the liquid level in the blast furnace hearth is developed based on mass balances, estimates of the production rates, and measurements of the outflow rates of iron and slag. To consider differences arising in the hearth when different tapholes are operated, the hearth is divided into m regions, characterized by individual iron and slag levels. The pools communicate with each other by cross-flow of iron and slag. To prevent drift in the liquid level estimates, a correction procedure is developed to make the levels stay within reasonable bounds. The model is applied to measurement data from a three-taphole blast furnace and is demonstrated to provide an on-line view of the in-furnace conditions. The liquid level estimates as well as the required corrections are illustrated and analyzed for cases with different model parameters, and an explanation of the required corrections is provided. The model is also evaluated with respect to its ability to predict the end of the taps. Finally, conclusions concerning the validity of the model are drawn and possible future developments of it are outlined.  

### 1. Introduction  

The blast furnace is the primary production process for iron used for steelmaking in the world. The furnace is a complex reactor with multi-phase mass and heat transfer and chemical reactions, showing considerable spatial and temporal distributions. The lowest zone of the furnace collects the produced liquids, molten iron ("hot metal") and slag, from where they are drained through tapholes drilled in the furnace lining. The operation of the hearth is important for the blast furnace process since the hot metal achieves its final state (composition, temperature) in this region, and an undisturbed drainage of the molten phases is required to be able to run the process smoothly without major disturbances. The hearth state is also crucial since a cost-effective production today requires furnace campaigns extending up to 20–25 years, and full repairs of the hearth refractories cannot be undertaken unless the furnace is stopped and emptied completely. However, very little information can be obtained from the lower part of the furnace.

due to a high throughput (mechanical wear), a hostile environment (corrosive melt, pressures exceeding 4 bar and temperatures in the order of 1500°C), and difficult access (thick refractory-lined walls). Therefore, the internal state of the hearth can only be reconstructed from measurements of the inputs and outputs at the furnace boundary. However, the large dimensions and the special working principle of the hearth with intermittent tappings where liquids flow through a coke bed (the deadman) on their route to the taphole lead to spatial distribution of iron and slag around the same taphole outlet location of liquid phase. The furnace is drained, the outflow varies with time due to wear of the taphole clay. In larger furnaces with several tapholes, the outflow of tapholes may overlap, but the tapholes are often operated consecutively. This gives cyclic motion of the liquid levels in the hearth. An excessive slag-level height should be avoided, for example affecting the smooth descent of the burden. It is important to be able to estimate the liquid volume. The union of the liquid volume is further complicated by the tendency to slow the taphole because the outflow of the viscous slag phase creates a lower static pressure in front of the taphole. The high slag viscosity gas interface toward the end of the tap, finally letting out gas through the taphole which usually is a sign that the tap has to be ended. In addition to these phenomena, the large dimensions of modern blast furnaces may give rise to considerable offset in the liquid levels in different parts of the hearth, and this is further accentuated if the deadman is impermeable.

Several authors have proposed means of tracking the liquid levels in operating blast furnaces.[9–12] The approaches are commonly based on mass balances of iron and slag combined with information about the hearth geometry and assumptions about its contents. In its simplest form, the liquid levels are constructed after each tap by weighing the tapped iron and slag and by stating mass balances, either from the charged quantities or from an oxygen balance. However, if in-situ tracking of liquid levels is impeded, production rates must be based on short-term (gas) balances and the outflow rates must be measured. The former can be realized by an oxygen balance based on blast and top gas variables in combination with information about the oxygen content of the iron-bearing material, assuming a fixed slag ratio. The latter in practice means that the quantities of iron and slag that are collected in the torpedo/ladle and in the granulation unit, respectively, be monitored and differenced to provide estimates of the outflow rates. If this can be done reliably, it is possible to follow the short-term variation of the liquid levels. Several such instantaneous models have been noted in the literature.

It is also possible to determine liquid levels in the hearth by indirect methods. Danloy et al.[13] proposed a method where nitrogen was introduced through a pipe in an idle taphole, and the pressure required to maintain a given gas flow rate was used to estimate the pressure caused by the iron and slag pools, in addition to the in-furnace gas pressure. The technique is, however, not suited for on-line use, but merely to provide complementary information during measurement campaigns. It could also be used for calibration of alternative estimation techniques. Other methods to track the liquid levels include measuring the electromotive force (emf) between two electrodes in the hearth lining or on the shell.[14–17] The mechanisms behind the generation of the voltage are not fully understood, but in many furnaces the emf signals show a time evolution that presumably reflects the iron or the slag level in the hearth. Another similar technique is to monitor the strain of the furnace lining or shell by gauges, which react upon changes of the in-furnace static pressure, which are mostly affected by the varying liquid levels.[17–19]

A common problem of all the continuous techniques is signal drift: both emf and strain gauges have a tendency to exhibit slowly increasing or decreasing signals, where the trend is occasionally changed in the opposite direction. Likewise, for the mass-balance based approaches there is always drift, as a signal containing noise upon integration shows non-stationary behavior, even though the disturbances would be white noise (i.e., Gaussian uncorrelated noise with zero mean). Therefore, any valid liquid level estimation model based on measurements from the blast furnace hearth must include a method for correcting the levels to make them physically feasible.

The present paper proposes an approach where the liquid levels in a blast furnace are estimated based on on-line information of the outflows of iron and slag. As the studied blast furnace is large, it is motivated to consider level differences between the parts of the hearth, as suggested by others. The three parts, which exchange liquids according to certain simple principles. To provide physically meaningful liquid-level estimates, a method for correcting the levels at certain points of the tap cycles is developed. The assumptions behind the model are presented in Section 2, together with its main equations. Section 3 illustrates the model applied to measurement data from a blast furnace, and an analysis of the effect of its parameters is provided. The corrections that are needed to keep the liquid levels reasonable are analyzed and some specific observations from the taps are reported. The model is also applied without correction for on-line prediction of the end of the taps. Finally, conclusions are drawn and recommendations are presented on how to improve the model and the interpretation it provides.

## 2. The Model

#### 2.1. Basic Assumptions 

The mathematical model is based on a set of simplifying assumptions, which are briefly listed below and explained in more detail at the end of this section and in section 2.2.

1) The hearth cross-section area (A) and deadman voidage (ε) are known and the deadman is sitting on the hearth bottom.
2) The hearth is divided into m pools, each representing a share, $\begin{array}{r}{s^{(j)}=\frac{A^{(j)}}{A},\;j=1,..,m}\end{array}$, of the cross-sectional area.

3) The iron and slag flows between adjacent pools are proportional to the pressure difference between them, and to communication factors, $\varphi_{\mathrm{ir}}$ and $\varphi_{\mathrm{sl}}$, respectively.

4) Estimates of the production rates of iron and slag, $\dot{m}_{\mathrm{ir,in}}$ and $\dot{m}_{\mathrm{sl,in}}$, are available from material balances.

5) Estimates of the tapping rates of iron and slag, $\dot{m}_{\mathrm{ir,out}}$ and $\dot{m}_{\mathrm{sl,out}}$, are available from measurements of the outflows.

6) The moment when both phases occur in the taphole sets a condition for the iron level in the tapping pool.

7) The tap ends when the slag surface in the tapping pool bends down to the taphole.

The first assumption is introduced to simplify matters, as a simple division of the hearth is desirable and the consideration of a floating deadman considerably complicates the expressions of the liquid levels.[23,24] The assumption about multiple pools is also supported by observations of the drainage patterns in the furnace studied. Assumption 3, that is, laminar flow, is justified by a slow flow rate of liquids far from the draining taphole: At a flow rate of about 1 mm/s, assuming a coke particle diameter of 30 mm and iron and slag viscosities of 0.005 and 0.4 Pa·s, respectively, the Reynolds number falls in the range $\mathrm{Re}=0.2$...40. As for the fourth assumption, most steel plants calculate on-line estimates of the hot metal and slag production rates. For the reference BF, outflow rate estimates of hot metal and slag were available from torpedo weighing and by correlation with signals from the slag granulation drum (e.g., torque of the motor, water consumption or temperature). The sixth assumption is introduced to prevent drift in the iron level and is justified by fundamental aspects of fluid mechanics. Three different cases are considered, as discussed in the next subsection. The seventh and final item is a well-established $\mathsf{fact}^{[9]}$ based on fluid mechanics.

#### 2.2. Main Equations

This section presents the main equations that dictate liquid levels and the boundary conditions. It also outlines the procedure developed to prevent drift in the level estimates. Figure 1 schematically depicts the system for a hearth with $m=4$ pools based on the number of tapholes and their locations in the BF studied in this work (here just illustrating one of the liquids for the purpose of clarity): each pool is characterized by its own iron and slag levels. The equation [22]

$$\frac{\mathrm{d}z_{\mathrm{ir}}^{(j)}}{\mathrm{d}t}=\frac{s^{(j)}\dot{m}_{\mathrm{ir,in}}+\sum_{i\neq j}\dot{m}_{\mathrm{ir}}^{(ij)}+\delta_{j,j^*}\dot{m}_{\mathrm{ir,out}}}{\rho_{\mathrm{ir}}A^{(j)}\varepsilon}$$

$$\frac{\mathrm{d}z_{\mathrm{sl}}^{(j)}}{\mathrm{d}t}=\frac{\mathrm{d}z_{\mathrm{ir}}^{(j)}}{\mathrm{d}t}+\frac{s^{(j)}\dot{m}_{\mathrm{sl,in}}+\sum_{i\neq j}\dot{m}_{\mathrm{sl}}^{(ij)}+\delta_{j,j^{*}}\dot{m}_{\mathrm{sl,out}}}{\rho_{\mathrm{sl}}A^{(j)}\varepsilon}$$

where the first term in the numerator of the right-hand-side expresses the liquid inflow (from above) to the pool, the second is the cross-flow, and the third is the outflow if this is the pool that is being tapped $(j^{*})$. The Kronecker delta is defined as $\delta_{j,j^{*}}=1\mathrm{if}j=j^{*}$, else $\delta_{j,j^{*}}=0$, and the cross-flow between the pools is written as 

$$\dot{m}_{k}^{(i j)}=\varphi_{k}L^{(i j)}\Delta p_{k}^{(i j)};\quad k=\mathrm{i r},\mathrm{s l}$$

with 

$$\Delta p_{\mathrm{ir}}^{(\mathrm{ij})}=\mathrm{g}\left[\rho_{\mathrm{sl}}\left(z_{\mathrm{sl}}^{(\mathrm{i})}-z_{\mathrm{sl}}^{(\mathrm{j})}\right)+\rho_{\mathrm{ir}}\left(z_{\mathrm{ir}}^{(\mathrm{i})}-z_{\mathrm{ir}}^{(\mathrm{j})}\right)\right];\quad\Delta p_{\mathrm{sl}}^{(\mathrm{ij})}=\mathrm{g}\rho_{\mathrm{sl}}\left(z_{\mathrm{sl}}^{(\mathrm{i})}-z_{\mathrm{sl}}^{(\mathrm{j})}\right)$$

In these equations, $\rho_{\mathrm{i r}}$ and $\rho_{\mathrm{s l}}$ are the densities, $g$ is the gravitational acceleration and $L^{(i j)}$ is the length of the segment between the pools, which is the hearth radius for neighbor pools and zero for non-neighbors. The factors $\varphi_{\mathrm{i r}}$ and $\varphi_{\mathrm{s l}}$ parameterize the communication rates between the pools, making it possible to consider impermeable zones or free channels between the pools.

The liquid levels in the pools are obtained by integrating Equation (1) and (2) under boundary conditions, but − as pointed out in the Introduction - a main complication is that drift in the levels should be avoided. We therefore correct the iron level of the draining pool for the last tap so it is at the taphole level at the moment when both iron and slag appear as detailed below. For the slag end level in the draining pool, an estimate based on a flow-out coefficient-like expression [25–27] is used. However, it is unlikely that the inner end of the taphole wall/clay remains intact as the drill breaks through the lining, and that the drill would follow the aim angle without deflection in its progress through the lining. We therefore introduce a band around the centerline of the (estimated) inner end of the taphole, $z_{\mathrm{th}}\pm\Delta z_{\mathrm{th}}$ as indicated by the insert in the right part of Figure 2, and assume that the two-phase outflow starts when the iron levels enters this band. A similar band around the estimated slag-end level is also introduced to consider uncertainty of Equation (6).

The tapped quantity of iron is weighed in torpedos so it is – despite occasional errors caused by, for example, torpedo changes — relatively accurate, while the tapped quantities of slag are much more difficult to measure accurately. As for the produced quantities, the online estimates are also somewhat uncertain: the calculated iron production rate is based mainly on an oxygen balance expressing the rate of oxygen removal from the charged iron oxides, while the slag rate is obtained via the estimated iron production rate and the share of slag formers charged and the coke- and coal-ash components released to the slag. Considering these aspects, it was deemed appropriate to rely on the tapped quantities of iron and to correct the estimated production rate. The production rate of slag was changed accordingly, after which the remaining balance error was addressed by correcting the slag outflow rate. The procedure for correcting the liquid levels is indicated schematically in Figure 2: The differential Equation (1) and (2) are solved from the moment when both liquid phases appear in the taphole during

$$z_{\mathrm{ir}}^{(1)}$$

$$z_{\mathrm{ir}}^{(2)}$$

$$z_{\mathrm{ir}}^{(3)}$$

$$z_{\mathrm{ir}}^{(4)}$$

<div style="text-align: center;">F</div>

$$\mathsf{Co}$$

<div style="text-align: center;"><img src="imgs/img_in_image_box_60_110_575_386.jpg" alt="Image" width="43%" /></div>

Figure 2. Principles of corrections in the model. Vertical lines denote important times for the corrections during tap cycles, while horizontal lines denote the bands around the taphole and the estimated slag-end level. The insert in the right part of the figure indicates the idea behind the band of uncertainty around the inner end of the taphole.

The previous tap to the corresponding point for the present tap. The iron production and slag outflow rates are then adjusted gradually until the levels satisfy the criteria listed below.

For iron, three different cases are considered:

1) If iron is the first phase to be tapped (i.e., positive slag delay), the slag in the draining pool is assumed to be located above the taphole band, so the iron level should be at the upper limit of the band at the moment when slag enters the taphole. Thus, the correction of the iron inflow is continued until this condition is met.

2) If iron and slag enter the taphole simultaneously, the iron level may fall anywhere within the taphole band at tap start. If the original level satisfies this condition, no correction is undertaken, and if the original level is above (below) the band a correction downwards (upwards) is made until the upper (lower) limit of the band is reached.

3) If slag is the first phase to be tapped (i.e., negative slag delay), the iron in the draining pool is assumed to be located below the taphole band, so the iron level should be at the lower limit of the band at the moment when iron enters the taphole. Thus, the correction of the iron inflow is continued until this condition is met, but to account for the lifting effect of the outflowing slag, the band is extended downward by an assumed distance, $\Delta z_{\mathrm{lift}}$.

For slag, the condition is less complicated: the slag level at the end of the previous tap is required to enter into the uncertainty band around the target level, that is,

$$\left|(z_{\mathrm{sl}}^{(j^{*})}-z_{\mathrm{th}}^{(j^{*})})-z_{\mathrm{sl,end}}\right|\leq\Delta z$$

where the target

$$z_{\mathrm{sl,end}}=\omega^{(j^*)}\frac{\dot{m}_{\mathrm{sl,out}}^{(j^*)}}{\rho_{\mathrm{sl}}A^{(j^*)}\varepsilon}$$

d><td>X</td><td>Period 2: 120-160</td></tr><tr><td>3</td><td>141-880</td><td>X</td><td>X</td><td></td><td>Period 3: 200-240</td></tr><tr><td>4</td><td>-</td><td>-</td><td>-</td><td>-</td><td>Period 4: 300-340</td></tr></tbody></table></body></html></div>

The model was calibrated by adjusting the parameters to minimize the difference between the predicted and measured tap durations. The parameters were then kept constant for all simulations. The results show that the model can predict the tap duration with an accuracy of about 10%, which is sufficient for operational purposes. The model also provides a good estimate of the liquid levels in the hearth, as shown in Figure 3.

### 4. Discussion

The model presented here is a simplified representation of the complex phenomena occurring in the blast furnace hearth. The main simplification is the assumption of a constant slag viscosity and coke diameter, which are known to vary in practice. However, the model still provides a useful tool for operational control, as it can predict the tap duration and liquid levels with reasonable accuracy. The model could be further improved by including more detailed descriptions of the slag viscosity and coke diameter variations, as well as the effects of the moving iron level and cross-pool communication.

### 5. Conclusion

A mathematical model for the prediction of tap duration and liquid levels in a blast furnace hearth has been developed. The model is based on a simplified representation of the hearth, but it still provides useful predictions for operational control. The model was calibrated using data from a reference blast furnace and showed good agreement with the measured tap durations and liquid levels. The model could be further improved by including more detailed descriptions of the slag viscosity and coke diameter variations.

<table>
  <tbody>
    <tr>
      <td>3</td>
      <td>141-381</td>
      <td>X</td>
      <td>X</td>
      <td></td>
      <td>Periods 2&3:180-220,340–380</td>
    </tr>
    <tr>
      <td>4</td>
      <td>382-388</td>
      <td></td>
      <td>X</td>
      <td>X</td>
      <td></td>
    </tr>
    <tr>
      <td>5</td>
      <td>389–659</td>
      <td>X</td>
      <td></td>
      <td>X</td>
      <td></td>
    </tr>
    <tr>
      <td>6</td>
      <td>660-683</td>
      <td>X</td>
      <td>X</td>
      <td>X</td>
      <td>Period 4: 670–710</td>
    </tr>
    <tr>
      <td>7</td>
      <td>684-887</td>
      <td></td>
      <td>X</td>
      <td>X</td>
      <td></td>
    </tr>
  </tbody>
</table>

Conjunction with the longer stoppages some tappings occasionally overlapped. The active tapholes are reported in Table 1, dividing the data into seven sets based on the tapholes in operation, where the four periods listed in the last column will be discussed later. The outer end of the taphole is defined as $z=0\mathrm{m}$, while the level of the inner end is calculated from the measured taphole length considering a downward angle of the drill, so it may vary between the tapholes and also with time. The band around the taphole and nominal slag-end level was chosen as $\Delta z=0.2\mathrm{m}$ 1, that is, including a reasonable uncertainty, and the lifting effect of slag was (rather grossly)estimated to be $\Delta z_{\mathrm{lift}}=0.15\mathrm{n}$ n. The deadman voidage was estimated to be $\varepsilon=0.3$ while $\rho_{\mathrm{ir}}=7.0\frac{\mathrm{t}}{\mathrm{m}^3}$ and $\rho_{\mathrm{sl}}=2.6\frac{\mathrm{t}}{\mathrm{m}^3}$ were used for the hot metal and slag densities, respectively. The value of the parameter of the slag-end level in Equation (5) and (6) was set to $\omega=20$ min for all the pools tapped.

#### 3.1. Liquid Levels and Corrections 

In the first examples to be illustrated, the pool communication factors were set to $\varphi_{\mathrm{ir}}=2.8\cdot10^{-4}\mathrm{~s}$ and $\varphi_{\mathrm{sl}}=1.4\cdot10^{-4}\mathrm{~s}$, yielding four pools showing some level differences, that is, corresponding to a state where the deadman permeability is somewhat limited. The first example represents a period of 200min comprising about 14 tap cycles from the later part of Data set 3 (cf. Table 1), where two opposite tapholes (TH1 and TH2) operated. Figure 3a illustrates the resulting evolution of the 

<div style="text-align: center;"><img src="imgs/img_in_chart_box_230_496_952_1373.jpg" alt="Image" width="60%" /></div>

<div style="text-align: center;">Figure 3. Estimated liquid levels (a and d), location of bands around the (inner end of) the taphole and the nominal slag-end level (b and e) and c $\mathsf{a}{-}\mathsf{c})$, and for a period where Pool 1: blue solid line, Pool 2: black dash-dotted line, Pool 3: red dashed line, and Pool 4: magenta dash-dotted line. </div>

<div style="text-align: center;"><img src="imgs/img_in_chart_box_72_106_582_549.jpg" alt="Image" width="42%" /></div>

<div style="text-align: center;">Figure. Cumulative variation on Pool 1 (black line) for $n=10$ taps. </div>

liquid levels in Pool 1 (blue solid line), Pool 2 (black dash-dotted line), Pool 3 (red dashed line) and Pool 4 (magenta dash-dotted line). Due to symmetry of this system, the two dash-dotted lines fall on top of each other, so the black line is not seen in this figure. The end levels for both iron and slag are seen to exhibit some drift from one tap to another, but stay within reasonable limits because of the corrections. Naturally, the levels vary most in the pool that is being tapped and any irregularity in the outflows is mainly reflected in these levels. The fact that the slag-end level is higher for some taps (5,7,13) is caused by a stronger outflow. Figure 3b shows how the bands around the taphole and slag-end point vary for the taps. Red solid squares and red circles indicate the places where the iron-slag and slag-gas interfaces of the draining pool are at the end of the period after (possible) correction (cf. Figure 2) for the corresponding operated tapholes. The level of the iron band is seen to be almost constant since the taphole lengths during the period stay practically unchanged, but the shifts in the slag-end level bands are considerable. Closer inspection of these together with the results of Figure 3a reveals that the lower slag-end levels primarily occur in Pool 3 (taps 1,3,5...), where TH2 drains more slag than TH1 in Pool 1. Several of the end points of the slag level fall at the edges of the band, while for iron many points fall within the band, indicating that no iron co

Correction was needed. Figure 3c shows the corrections of the mass of produced iron (black bars) and tapped slag (red bars). It illustrates that the iron balances are satisfied exceptionally well for the period, with only four corrections required. For the slag, corrections of all taps are needed, but they are small to moderate considering that the average tapped mass of slag is 185 tons. However, two slag taps (3 and 13) require corrections exceeding 50 tons, both in the negative direction indicating that the reported outflow rate is too large. It is interesting to note that the two major iron corrections occur simultaneously, but in the opposite direction (since the inflows of iron are corrected). Further scrutiny of the figure reveals that the taps alternately drain more or less slag, yielding corrections of opposite signs (e.g., taps 2–6, 8–11). Still, these patterns are not categorical and exceptions occur.

<div style="text-align: center;"><img src="imgs/img_in_chart_box_69_920_749_1413.jpg" alt="Image" width="57%" /></div>

<div style="text-align: center;">Figure 5. Corrections of the mass of produced iron (black) and tapped slag (red) for four different periods of the data set (cf. Table 1). </div>

The period studied above was characterized by relatively small corrections without consistent errors. During other periods, however, the behavior was different and the liquid level corrections occasionally showed clearly non-stochastic patterns. Figure 3d illustrates a period of 2000 min from the middle of Data set 5, where the neighbor pools, Pool 1 (blue solid lines) and Pool 4 (magenta dash-dotted lines) being tapped behave fundamentally differently. Due to a lower tapping rate of slag, TH1 in Pool 1 is seen to drain slag to lower levels than TH3 in Pool 4. Figure 3e shows some more variation of the inner level of the tapholes, and also the lower slag-end levels for taps 1, 3, 5, and 7 from TH1. Figure 3f, in turn, shows that practically all iron taps in the period are smaller than expected, leading to a correction decreasing the production rate, while the taps of slag, with a few exceptions, show alternating positive and negative corrections. Such non-uniform drainage of slag has been reported by Iida and co-workers, who attribute it to zones of different size separated by a low-permeability region. This behavior may also be caused by different coke-bed permeability in front of the two operating tapholes, as discussed further in the next subsection.

The results of Figure 3d-f indicated systematic errors in the iron balance. As an alternative to analyze the results, the cumulative corrections of iron and slag were

determined for the last n taps to reveal whether several consecutive corrections have the same sign or if the corrections cancel each other. Figure 4 shows the cumulative mass of iron (black) and slag (red) for $n{=}10$ taps, roughly corresponding to one day of operation. For iron, irregular peaks are seen in the cumulative corrections, while the slag shows more drifting patterns. There seem to be periods of accumulation and depletion of iron in the hearth, which may, for example, reflect changes in the floating state of the dead man. Furthermore, the accumulations of iron and slag do not show correlation, which is a sign that the correction procedure has not introduced bias into the balances.

In order to get a better view of the different patterns shown by the iron and slag corrections, Figure 5 depicts the corrections for four different periods of the data set, each spanning 40 consecutive taps, with the iron corrections depicted above the corresponding slag corrections. The periods chosen (cf. Table 1) represent different draining conditions in terms of operating tapholes and their distribution in time: In Period 1 two adjacent tapholes (TH2 and TH3) operate, in Periods 2 and 3 the opposite tapholes TH1 and TH2 operate, while in Period 4 all three tapholes are operated initially followed by a period where TH2 and TH3 are operated, exactly as in Period 1. The figure confirms that the iron and slag corrections are independent. The correction of the iron balance sometimes shows periods of negative corrections followed by periods of positive corrections, or vice versa, while the slag shows more stochastic corrections. However, for Periods 2 and 4 (depicted in the bottom panels) the two operating tapholes alternately drain more and less slag than the average. Even though different taphole pairs operate at these periods, TH2 is the one draining more slag in both cases. This may indicate that the local conditions in front of the tapholes (coke bed voidage, contact with taphole) are different, as discussed in the next subsection. Comparing the results for Periods 2 and 3, it is also interesting to note the different behavior of the hearth in the initial and later parts of Data set 3.

<div style="text-align: center;"><img src="imgs/img_in_chart_box_58_533_582_1425.jpg" alt="Image" width="43%" /></div>

<div style="text-align: center;">Figure 6. Corrections of the mass of produced iron (black) and tapped slag (red) for $\Delta z=0.1$ m (top) and $\Delta z=0.3$ m (bottom).</div>

#### 3.2. Sensitivity to Parameter Values  

The model developed has some key parameters that affect the resulting interpretation of the liquid levels and the corrections required. The sensitivity of the results to some of the main model parameters is briefly analyzed in this subsection.  

To illustrate the effect of the band of uncertainty, $\Delta z$, on the corrections, the first 2000-minute period (from Data set 3) was studied with narrower $\left(\Delta z=0.1\,\mathrm{m}\right)$ and wider $(\Delta z=0.3\,\mathrm{m})$ constraints on the liquid end-levels. Figure 6, which depicts the results, shows that the narrower constraint (top panel) has introduced clearly larger corrections of the mass of produced  

<div style="text-align: center;"><img src="imgs/img_in_chart_box_632_947_1135_1424.jpg" alt="Image" width="42%" /></div>  

<div style="text-align: center;">Figure 7. Estimated liquid levels for a period of 2000 min with strong connections between the iron pools $(\varphi_{\mathrm{ir}}=5.6\cdot10^{-4}\,\mathrm{s}^{-1})$.</div>  

<div style="text-align: center;"><img src="imgs/img_in_image_box_79_93_593_359.jpg" alt="Image" width="43%" /></div>  

<div style="text-align: center;">Figure 8. Schematic of the expected end state of liquid levels for the case where the coke-bed permeability in front of one taphole (here TH2) is higher than in front of the others (TH1 and TH3), yielding smaller bending of the iron and slag surfaces.</div>  

iron, while the wider constraint has practically eliminated the need of corrections for iron. For the slag, the changes are smaller, which is mainly due to the smaller slag density (since the figure expresses mass-based corrections). By comparing the top and bottom panels, one may also note that for the case where the corrections have the same sign, a reduction in the iron correction results in an increase in the slag correction. The reason for this is that for iron the inflow and for slag the outflow are corrected, and a shift of the iron level also shifts the slag level correspondingly as the slag floats on the iron. This illustrates the complexity of the system and the coupling of its state variables.

The connection between the four pools naturally affects the liquid levels in the hearth. Since iron has lower viscosity than slag and the different iron pools may furthermore be connected by coke-free regions at the hearth bottom close to the sidewall, the value of the iron communication factor was doubled to $\varphi_{\mathrm{ir}}=5.6\cdot10^{-4}\mathrm{s}$ keeping the slag communication factor unchanged.

Figure 7 shows that the higher value of the iron communication factor has led to a realization where the iron pools show very small level differences, resembling the case with only one iron pool. The general patterns shown by the slag remain practically unchanged, but the levels are slightly lowered. It should be noted that the correction terms (not shown) are practically identical with those presented in Figure 3c despite the stronger connection of the iron pools.

<div style="text-align: center;"><img src="imgs/img_in_chart_box_64_912_747_1413.jpg" alt="Image" width="57%" /></div>

<div style="text-align: center;">Figure 9. Corrections of the mass of produced iron (black) and tapped slag (red) for four different periods of the data set with $\dot{\omega}^{(1)}=\omega^{(4)}=20$ min and $\omega^{(3)}=5$ min in Equation (6).</div>

In an attempt to evaluate if different slag drainage of the tapholes during certain periods could be ascribed to the local conditions in the hearth, the observations made in conjunction with Figure 5 inspired a test where Pool 3 (with TH2) was given a lower value, $\omega^{(3)}=5$ min, in the expression, Equation (6), of the slag end level, while the corresponding parameter values for the two other draining pools were kept unchanged (i.e., $\omega^{(1)}=\omega^{(4)}=20$ min). This hypothesis is also supported by observations that TH2 usually drained slag first while for TH1 or TH3 iron and slag started draining simultaneously and some taps showed positive slag delay, as illustrated schematically in Figure 8: After draining through TH1 or TH3, the iron level at TH2 is low, and it is still below the entrance of TH2 after the short inter-tap period, so slag drains first. By contrast, after draining through TH2, where the surfaces bend less, the iron end level is high leading to simultaneous outflow of iron and slag, or even iron-first flow, as TH1 or TH3 is opened.

Figure 9 illustrates the resulting corrections for the four periods studied earlier. It is interesting to see that this change has practically eliminated the alternating corrections in the slag balance for the second and fourth periods, but now the first and third periods show alternating slag corrections. Considering the operation of the tapholes as condensed in Table 1, the first period studied (taps 60–100) corresponds to data when TH2 and TH3...

#### 3.3. Tap-End Detection  

One potential application of the present model is to predict the end of the tap on-line. In order to study the predictive capacity of the model, we apply it to express the vertical distance between the slag level in the draining pool and the estimated slag end level, that is, $\Delta z_{\mathrm{pred}}(t)$ of Equation (7), using the nominal set of parameters first used in Section 3.1.  

The left panels of Figure 10 show the evolution of this distance for the same two time periods as depicted in Figure 3, where the time when the tap is predicted to end corresponds to $\Delta z_{\mathrm{pred}}(t)=0\,\mathrm{m}$. The results for the former period (Figure 10a) indicate that the model has been quite successful in predicting the end of the tapping, particularly for TH1 (dashed lines), even though the model alternately slightly over- and underestimates the duration of the tapping. For the second period (Figure 10b), the results are clearly worse and the differences between the performance of the two tapholes are greater.  

To indicate a way to improve the performance, the results for a period in Data set 3, starting at tap 190, are illustrated in the right panels, both for the nominal parameter set (Figure 10c) and for the case with $\omega^{(3)}=5\,\mathrm{min}$ (Figure 10d). These panels clearly show that the modified parameter set has led to substantially improved prediction accuracy and has practically eliminated the alternating errors.

### 4. Conclusions and Future Work  

An on-line model of the liquid levels in a multi-taphole blast furnace hearth has been presented. The model is based on mass balance equations for iron and slag, calculated production rates and measured outflow rates of the two liquids and a division of the hearth into distinct pools. Iron and slag flow between the pools is driven by pressure differences and the communication is controlled by parameterized expressions. For the sake of simplicity, the deadman is taken to sit on the furnace bottom and its voidage is assumed to be known. To prevent drift of the signals, corrections of the inflow or outflow rates are required and a procedure for this was therefore developed, where the levels of iron and slag at two moments of the tap cycle are required to fall within certain bands. The model has been illustrated on a data period from a three-taphole furnace, dividing the hearth into four pools – three tapping and one non-tapping. The estimated liquid levels and corrections needed have been presented and the effect of some model parameters on the resulting interpretation has been analyzed. The model has finally been applied to estimate the end of the taps by predicting the liquid levels without corrections, and it has been demonstrated that the different drainage behavior shown by the tapholes of the furnace can be explained by assuming different coke-bed permeability in front of the tapholes.  

<div style="text-align: center;"><img src="imgs/img_in_chart_box_67_110_744_495.jpg" alt="Image" width="56%" /></div>  

<div style="text-align: center;">Figure 10. Predicted vertical distance between the estimated slag level in the draining pool and the slag-end level, $\Delta z_{\mathsf{pred}}$ (Equation (7)). Left panels (a and b): Results for the periods studied in Figure 3 using nominal parameter values. Right panels: Results for another period of Data set 3, using nominal parameter values (panel c) and $a\omega^{(3)}=5$ min (panel d).</div>

There are several ways in which the model could be extended and the analysis deepened. An obvious extension would be to consider a (possible) floating of the deadman, which is known to affect the liquid levels. This could lead to a better description, and thus smaller corrections, of the iron balance, particularly in conjunction with stoppages, where the changes of the drag from the gas may lead to transitions between a floating and a sitting deadman state. Since the results of the model clearly improved as the parameter controlling the declivity of the slag surface was changed, another development would be to recursively estimate the parameter by minimizing the (slag) corrections with respect to it. The options to consider pools of varying $\mathrm{size}^{[22]}$ are also worth exploring, as well as the possibility of incorporating indirect level information, such as emf signals, to improve the prediction accuracy of the model.

## Acknowledgements

## Conflict of Interest

## Keywords
blast furnace hearth, drainage, liquid levels, on-line model

[1] M. Geerdes, H. Toxopeus, C. van der Vliet, Modern Blast Furnace Ironmaking: An Introduction, 2nd ed., IOS Press BV, Amsterdam 2009.
[2] J. Torrkulla, J. Brännbacka, H. Saxén, M. Waller, ISIJ Int. 2002, 42, 504.
[3] Y. Omori (ed.) Blast Furnace Phenomena and Modelling, Elsevier, London 1987.
[4] K. Andreev, G. Louwerse, T. Peeters, J. van der Stel, Ironmaking Steelmaking 2017, 44, 81.
[5] A. Agrawal, S. C. Kor, U. Nandy, A. R. Choudhary, V. R. Tripathi, Ironmaking Steelmaking 2016, 43, 550.
[6] T. Nouchi, M. Sato, K. Takeda, T. Ariyama, ISIJ Int. 2005, 45, 1.
[7] L. Shao, H. Saxén, ISIJ Int. 2011, 51, 228.
[8] K. Nishioka, T. Maeda, M. Shimizu, ISIJ Int. 2005, 45, 669.
[9] W. B. U. Tanzi, P. Zulli, J. M. Burgess, W. V. Pinczewski, Trans. Iron Steel Inst. Jpn. 1984, 24, 197.
[10] J.-K. Chung, S.-M. Kim, J.-S. Chung, K.-W. Han, J.-S. Choi, T.-S. Kim, Proc. 57th Ironmaking Conference, ISS, Warrendale, PA 1998, pp. 58–593.
[11] J. Brännbacka, H. Saxén, ISIJ Int. 2001, 41, 1131.
[12] R. J. Nightingale, F. W. B. U. Tanzi, J. G. Beck, K. Price, Rev. Met. 2001, 98, 533.
[13] G. Danloy, C. Stolz, J. Crahay, P. Dubois, Proc. 5th Ironmaking Conference, ISS, Warrendale, PA 1999, pp. 89–98.
[14] V. Dorofeev, A. Novokhatskii, Steel USSR 1984, 14, 10.
[15] T. Ito, J. Yotsuji, A. Nagamune, ISIJ Int. 2014, 54, 2618.
[16] F. S. V. Gomes, K. F. Côco, J. L. F. Salles, IEEE Trans. Autom. Sci. Eng. 2017, 14, 1286.
[17] N.-S. Cho, M.-H. Han, W.-H. Kwon, Y.-H. Choi, J. Sens. Sci. Technol.

[18] M. O. Hattink, J. van der Stel, B. Lecacheux, S. A. Zaimi, O. Mielenz, H.-P. Rhee, M. Bler, H. Er, C. Ojeda, E. Cota, E. Aru, D. Y. Sheng, L. Sundqvist, J. O. Wikström, RFCS, Report EUR 297, The European Commission, 2008.

[19] M. Iida, K. Ogura, T. Hakone, ISI Int. 2008, 48, 412.  
[20] M. Iida, K. Ogura, T. Hakone, ISI Int. 2009, 4, 2.  
[21] H. Saxén, Met. Mater. Trans. B 2015, 46B, 421.  
[22] M. Roche, M. Helle, J. van der Stel, G. Louwerse, L. Shao, H. Saxén, ISIJ Int. 2018, 12, 1.3/ijioal.II-218-417  
[23] J. Brännbacka, H. Saxén, ISIJ Int. 2003, 43, 1519.  
[24] J. Brännbacka, H. Saxén, Chem. Eng. Sci. 2004, 59, 3423.  
[25] T. Fukutake, K. Okabe, Trans. ISIJ 1976, 16, 309.  
[26] T. Fukutake, K. Okabe, Trans. ISIJ 1976, 16, 317.  
[27] P. Zulli, Ph.D Thesis, University of New South Wales, Sydney, Australia, 1991.  

[28] T. Nouchi, M. Yasui, K. Takeda, ISIJ Int. 2003, 43, 175.  
[29] K. Nishioka, T. Maeda, M. Shimizu, ISIJ Int. 2005, 45, 1496.  
[30] A. Shinotake, M. Ichida, H. Ootsuka, Y. Kurita, Tetsu-to-Hagané 2003, 89, 77.  

[31] J. Brännbacka, H. Saxén, Scand. J. Metall. 2005, 34, 16.  
[32] M. A. Alter, J. M. Brunner, D. J. Holmes, Iron Steel Technol. 2013, 10, 43.  

[33] Y. Li, L. A, Y. Ge, H. Wi, Z. Zng, C. B, K. Lu, Y. Yu, Metall. 8, 665.