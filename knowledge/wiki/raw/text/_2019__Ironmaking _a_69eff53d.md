# Prediction of blast furnace hearth condition: part $1-\mathsf{a}$ steady state simulation of hearth condition during normal operation

## ABSTRACT

A method for analyzing and interpreting the measured refractory temperature distributions in the hearth of a blast furnace is presented. CFD modeling provides the liquid flow distribution and heat transfer in the hearth, allowing various scenarios to be simulated involving coke bed properties, extent of hearth refractory wear, etc. The model was validated through comparison between measured refractory data and corresponding model predictions for the early stages of the current BlueScope's No.5 Blast Furnace campaign. For the current campaign, the actual range in measured pad temperature fluctuation over a short time period is shown to be well within the temperature difference expected for typical coke bed movement, i.e. between sitting and floating bed conditions. Over a longer time span, a consistent evolution of the refractory wear is suggested and this is imposed to elucidate the increase in overall hearth pad temperature.

**KEYWORDS** Blast furnace; hearth; numerical model; heat transfer

## Nomenclature

<table border="1">
<tr>
<td rowspan="3">Nomenclature $\begin{array}{r l}&{\begin{array}{r l}&{c_{p}}\\ &{d_{p}}\\ &{\pmb{g}}\\ &{F_{1}}\\ &{h}\\ &{k}\\ &{p}\\ &{P e=\varepsilon\rho c_{p}d_{p}|\pmb{u}|/\lambda_{I}}\\ &{P e_{m}=P e(1-\varepsilon)^{0.5}}\\ &{P_{k b},P_{\omega b}}\\ &{P_{k}}\\ &{r}\\ &{R}\\ &{S_{M}}\\ &{T}\\ &{\pmb{u}}\\ &{Z}\end{array}}\end{array}$</td>
<td>specific heat particle size (m) gravity (9.81 m s-2) blending function static enthalpy turbulence kinetic pressure (Pa) Peclet number modified Peclet number $(\mathsf{J}\;\mathsf{k g}^{-1}{\cdot}\mathsf{K}^{-1})$</td>
</tr>
<tr>
<td>buoyancy production term (kg shear production of turbulence radial position (m) gas constant $(\mathsf{m}^{2}\mathsf{s}^{-2})$ $\begin{array}{r}{(\mathsf{m}^{-1}\;\mathsf{s}^{-3})\;\;}\\ {\;\;\mathsf{s}\;\mathsf{m}^{-1}\;\mathsf{s}^{-3})}\end{array}$ $(\mathsf{\widehat{U m o l}}^{-1}\;\mathsf{K}^{-1})$ $\overset{\frown}{\mathsf{e n e r g y}}(\mathsf{m}^{2}\mathsf{s}^{-2})$</td>
</tr>
<tr>
<td>momentum source temperature (K) vector of velocity height (m) $(\mathsf{k g}\;\mathsf{m}^{\dot{-}2}\;\mathsf{s}^{-2})$ $(\mathsf{m}\;\mathsf{s}^{-1})$</td>
</tr>
<tr>
<td>Greek $\alpha_{3},\beta_{3},\beta^{\prime}$</td>
<td></td>
</tr>
<tr>
<td>$\overset{\circ}{\underset{\lambda}{\zeta}}$</td>
<td>turbulence coefficient porosity of packed bed coke internal porosity</td>
</tr>
<tr>
<td>$\lambda_{d i s}$</td>
<td>apparent conductivity due to thermal dispersion $(\mathsf{W}\mathsf{m}^{-1}\mathsf{K}^{-1})$</td>
</tr>
</table>

$\lambda_{f}$ $\lambda_{r}$ | thermal conductivity of fluid thermal conductivity of refractory $(\mathsf{W}\mathsf{m}^{-1}\mathsf{K}^{-1})$ $(\mathsf{W}\mathsf{m}^{-1}\mathsf{K}^{-1})$
---|---
$\lambda_{s t g}=\varepsilon\lambda_{I}+(1-\varepsilon)\lambda_{s}$ $\lambda_{s}$ | thermal conductivity of solid particle $(\mathsf{W}\mathsf{m}^{-1}\mathsf{K}^{-1})$ effective stagnant thermal conductivity $(\mathsf{W}\mathsf{m}^{-1}\mathsf{K}^{-1})$
$\mu$ | dynamic viscosity (kg $\mathsf{m}^{-1}\mathsf{s}^{-1}$)
$\mu_{t}$ | turbulence viscosity (kg $\mathsf{m}^{-1}\mathsf{s}^{-1}$)
$\rho$ | density $(\mathsf{kg}\;\mathsf{m}^{-3})$
T $\omega$ $\rho_{r e f}$ $\phi$ $\sigma_{k},\sigma_{T},\sigma_{\omega}$ | reference density turbulence model constant shear stress (kg $\mathsf{m}^{-1}\;\mathsf{s}^{-2})$ $(\mathsf{m}^2\mathsf{s}^{-2})$ $(\mathrm{kg}\;\mathrm{m}^{-3})$ shape factor of coke particles turbulence frequency

## Introduction

The hearth occupied by hot metal, slag and coke, is a critical zone of blast furnace. During normal operations, the inner state of the hearth, for example, fluid flow and coke bed condition, directly influences the casting performance and hot metal quality. More critically, the blast furnace campaign life is often dictated by the hearth refractory condition/wear. During BF shutdowns, particularly for an extended time ($\sim100$ h or more), the hearth cooling could significantly affect the hearth condition if the remaining liquid iron in the hearth cooled sufficiently to solidify during the shutdown period. Hence, it is important to develop a better understanding of hearth condition and corresponding wear control strategies.

Internally, it is impossible to directly measure the liquid flow, coke bed structure and the hot face refractory profile because of the high-temperature conditions in the hearth. In practice, the refractory temperature distribution is extremely valuable in indicating the coke bed state and refractory erosion – for example, the cyclic variation in refractory pad temperature can be understood in light of the coke bed vertical movement. However, these temperature variations cannot sufficiently illustrate the internal liquid flow distribution and relevant bed structure. In this respect, Part I and II [1] in this two-part series will apply numerical modelling to help understand the internal state of the hearth during normal furnace operation and long maintenance shutdown.

For normal operations, mathematical modelling, often coupled with physical modelling, has played an important role to interpret the refractory temperature distribution in terms of liquid flow distribution, coke bed properties, hearth wear condition, and so forth [2-15]. Turbulence flow was ignored in earlier research [2-8]. Later, the inclusion of the buoyancy force and k-ε turbulence model in the simulation provided more reliable tools [14]. These have been applied to further enhance the simulation of near-wall flow in the hearth [15].

CFRM was developed by BlueScope Steel Research to describe the flow of liquid iron coupled with liquid-refractory heat transfer in the blast furnace hearth [10,11,13]. CFRM was used throughout the last campaign of BlueScope's No.5 Blast Furnace (BF5) to evaluate the condition of the hearth coke bed, refractories, etc. For the current campaign, the CFRM model has been reformulated and validated using ANSYS-CFX 14.5. In addition, the design changes in BF5's (4th campaign) hearth geometry including liquid bath depth and refractory arrangements have been incorporated.

This paper details the upgrade and subsequent application of CFRM, a typical steady-state numerical model used to interpret hearth refractory temperatures and understand in-furnace phenomena during normal operations in the current campaign of BF5.

## Mathematical modelling and boundary conditions  

### Governing equations  

The simulation of fluid flow and heat transfer in the hearth involves the solution of a fluid flow and conjugate heat transfer problem, i.e. in both fluid domain (liquid bath) and solid domain (refractory). The solution fields in fluid and solid domains are fully coupled through the energy conservation at the interface between the different domains. The general governing equations for mass, momentum and energy transfer are given in Table 1.

As shown in Table 1, the following assumptions have been made in the mathematical modelling:

- The fluid flow and heat transfer in the hearth are at a steady state  
- Only liquid iron is considered as the fluid phase  
- The liquid iron and the coke particle in the fluid domain are at the thermal equilibrium  

<div style="text-align: center;">Table 1. Governing equations.</div>

- As the liquid iron flows through the porous media, the thermal dispersion caused by tortuous path is isotropic  

Apart from the above assumptions, special treatments have also been applied in the governing equations to consider the effects of porous media, natural convection and turbulence on the fluid flow and heat transfer in the hearth. These are listed as follows.

## Porous media

Torus metal flow in coke hot metal is a typical fluid flow in porous media. The volume-averaged continuity, momentum and energy equations have been developed. The interaction between liquid and coke particle is modelled through Ergun's equation[16]. The empirical correlation given by Kuwahara and Nakayama [17] in the transverse direction was applied to account for thermal dispersion as the liquid iron flows through the porous media.

## Natural convection

Because the fluid flow in the hearth is determined by both forced and natural convection [5,18], the buoyancy force, i.e. $\varepsilon(\rho-\rho_{ref})\mathbf{g}$, caused by the density variation due to the thermal expansion, has been considered in the momentum equation. $\rho_{ref}$, a constant reference density, is set to be the density of liquid iron at 1550℃. For this study, $\rho_{ref}=6825\mathrm{kg}~\mathrm{m}^{-3}$.

## Turbulence flow

The K-omega based SST model [19,20] is applied to predict the effect of flow variation in time and space on flow characteristics. The SST model works by solving a k-omega model near the wall and k-epsilon model in the free stream. It is expected to more accurately predict the near-wall flow and heat transfer. The eddy viscosity, $\mu_{t}$, calculated by SST model, is used to account for the turbulence effect, which has been implemented in momentum and thermal energy equations.

## Computational domain and material properties  

For the casting through one taphole of furnace, the liquid flow and heat transfer in the hearth is symmetric. The symmetry plane can be defined by the hearth centreline and the taphole. So, in order to improve the computational  

### Equations Descriptions  

#### For liquid flow and heat transfer in the liquid domain  

**Continuity equation**  
$\nabla\cdot(\varepsilon\rho\pmb{u})=0$  

**Momentum equation**  
$\begin{array}{r l}&{\nabla\cdot(\varepsilon\rho\pmb{u}\cdot\pmb{u})=-\varepsilon\nabla p+\nabla\cdot\pmb{\tau}+\varepsilon(\rho-\rho_{r e f})\pmb{g}+\pmb{S}_{M}\pmb{\tau}=\varepsilon\mu_{e f f}[\nabla\pmb{u}+(\nabla\pmb{u})^{T}]\mu_{e f f}=\mu+\mu_{t}}\\ &{\quad\pmb{S}_{M}=-\varepsilon\Bigg[150\mu\frac{(1-\varepsilon)^{2}}{\varepsilon^{2}(\phi d_{p})^{2}}+1.75\rho\frac{1-\varepsilon}{\varepsilon\phi d_{p}}|\pmb{u}|\Bigg]\pmb{u}}\end{array}$  

**Thermal energy equation**  
$\begin{array}{r l}&{\nabla\cdot(\varepsilon\rho\pmb{\mathscr{u}}h)=\nabla\cdot(\pmb{\lambda}_{e\bar{\mathscr{u}}}\nabla\bar{T})\;\pmb{\lambda}_{e\bar{\mathscr{u}}}=\left(\lambda_{s t g}+\varepsilon\frac{c_{p}\mu_{t}}{\sigma_{\bar{t}}}\right)\delta+\pmb{\lambda}_{d s}\;\lambda_{s t g}=\varepsilon\lambda_{l}+(1-\varepsilon)\lambda_{s}\;\lambda_{d s}=0.022P e_{m}^{1.7}(1-\varepsilon)^{-0.25}\lambda_{l}\mathsf{f o r}\;P e_{m}<10}\\ &{\quad\lambda_{d s}=0.052P e_{m}(1-\varepsilon)^{0.5}\lambda_{l}\mathsf{f o r}\;P e_{m}\geq10}\end{array}$  

**Stress transport**  
$\begin{array}{l}{\displaystyle\nabla\cdot\left(\varepsilon\rho\pmb{u}k\right)=\nabla\cdot\left[\varepsilon\bigg(\mu+\frac{\mu_{t}}{\sigma_{k3}}\bigg)\nabla k\right]+\varepsilon P_{k}-\beta^{\prime}\varepsilon\rho k\omega+\varepsilon P_{k b}}\\ {\displaystyle\quad\nabla\cdot\left(\varepsilon\rho\pmb{u}\omega\right)=\nabla\cdot\left[\varepsilon\bigg(\mu+\frac{\mu_{t}}{\sigma_{\omega3}}\bigg)\nabla\omega\right]+(1-F_{1})2\varepsilon\rho\frac{1}{\sigma_{\omega2}\omega}\nabla k\cdot\nabla\omega+\alpha_{3}\varepsilon\frac{\omega}{k}P_{k}-\beta_{3}\varepsilon\rho\omega^{2}+\varepsilon P_{\omega b}}\end{array}$  

#### For heat transfer in the refractory solid domain  

**Thermal energy equation**  
$\nabla\cdot\left(\pmb{\lambda}_{r}\nabla\bar{I}\right)=0$  

The geometry of BF5 and the thermocouple locations are shown in Figure 1. The hearth of furnace is ${\sim}10.6$ m in the inner diameter.  

All the thermocouples are within the carbon blocks (Figure 1), the general arrangement of which is shown (by the dots) in the pad and along the sidewall. There are three horizontal layers of thermocouples in the hearth pad and two vertical layers in the hearth sidewalls at different levels. Note that only the outer layer of thermocouples in the sidewall is shown in Figure 1.

The computational domain is composed of a liquid (molten iron) domain and a solid (refractory) domain. Because there is a complex coupling between liquid flow and heat transfer in the liquid iron bath, a fully structured hexahedral mesh in the liquid bath was generated as shown in Figure 2(a), which attempts to improve the solution accuracy and also reduces the number of elements, faces and edges in the simulation. For the refractory part of hearth, as shown in Figure 2(b), only a tetrahedral unstructured mesh was applied as there are no convergence issues in terms of heat conduction in the solid domain (refractory).

Typical material properties used in the simulation for liquid iron, hearth refractory and coke bed are listed in Table 2. Most properties are temperature (T)-dependent. Coke particles with a 0.03 m diameter are uniformly distributed in the bed. A coke bed porosity of 0.35 was used. In the simulation, carbon content of iron is assumed to be 3.75 wt-%. The temperature dependent property of refractory conductivity is obtained based on the provided discrete temperature values. Below the solidus temperature of 1150℃, the solidification of iron is modelled using a high viscosity [15]. The following expression for viscosity of iron was applied:

$$\begin{aligned}\mu=3.669\times10^{-4}&e^{41400/RT}\\\cdot\min(1\times10^5,e^{\max(0,0.5(1423.15-T)}))\end{aligned}$$

## Boundary conditions 

In the current campaign of BF5, there is a clear cyclic variation of temperatures in the hearth pad as shown in Figure 3. With 

<div style="text-align: center;"><img src="imgs/img_in_image_box_65_1175_565_1512.jpg" alt="Image" width="41%" /></div>

<div style="text-align: center;">① BlockAA; ② Block BB; ③ Block CC; ④ Ramming; ⑤ Upper Ceramic Cup; ⑥ Lower Ceramic Cup; ⑦ Brick U7.</div>

<div style="text-align: center;">Figure 1. Geometric dimensions of the hearth of BF5 and the locations of thermocouples (unit: mm). Note that the vertical coordinates are from the ground level (GL).</div>

<div style="text-align: center;">Table 2. Material properties.</div>

<div style="text-align: center;"><html><body><table border="1"><thead><tr><td colspan="2">Iron</td></tr></thead><tbody><tr><td>Density [21] (kg m−3)</td><td>6825.5-0.50×(T-1823)</td></tr><tr><td>Laminar viscosity [22] (Pa s) $\widetilde{\mathsf{T}}[13]\;(\mathsf{W}\;\mathsf{m}^{-1}\;\mathsf{K}^{-1})$</td><td>$3.7\times10^{-4}e^{41400/R T}$</td></tr><tr><td>Thermal conductivity</td><td>0.0158T</td></tr><tr><td>Heat capacity [10] $\mathsf{k}\mathsf{q}^{-1}\;\mathsf{K}^{-1})$</td><td>850</td></tr><tr><td>Refractories (Biasutti M. Personal communication. BlueScope Ltd. Port Kembla, Australia, 2003)</td><td></td></tr><tr><td colspan="2">$\overline{{(\mathsf{J}{\cdot}\mathsf{k}\mathsf{q}^{-1}\mathsf{K}^{-1})}}$</td></tr></tbody></table></body></html></div>

<table>
<tbody>
<tr><td>Heat capacity Thermal conductivity $(\mathsf{W}\mathsf{m}^{-1}\mathsf{K}^{-1})$</td><td>1260</td></tr>
<tr><td>Ceramic $\mathsf{Cupper}$</td><td>$2.2526-7.5\times10^{-4}T+3\times10^{-7}T^{2}$</td></tr>
<tr><td>Ceramic $\mathsf{Cu-lower}$</td><td>11</td></tr>
<tr><td>Brick F Block AA</td><td>21 $1.1219+2.4\times10^{-4}T$</td></tr>
<tr><td>Block BB</td><td>$12.691\pm4.4\times10^{-3}T$</td></tr>
<tr><td>Block CC</td><td>$19.976+0.0018T$</td></tr>
<tr><td>Ramming</td><td>5</td></tr>
<tr><td>Coke bed</td><td></td></tr>
<tr><td>Particle diameter [10] (m)</td><td>0.03</td></tr>
<tr><td></td><td></td></tr>
<tr><td>Coke bed porosity [10] (-)</td><td>0.35</td></tr>
<tr><td>Coke internal porosity (-)</td><td>0.45</td></tr>
<tr><td>Thermal conductivity [23] $(\mathsf{W}\mathsf{m}^{-1}\mathsf{K}^{-1})$</td><td>$(0.973+0.00634T_{coke})(1-\epsilon)^{2/3}$</td></tr>
</tbody>
</table>

Regarding the local minimum and maximum temperatures, five typical scenarios have been selected for analysis, denoted by arrows in Figure 3 and listed as follows:

**Scenario 1** - First local minimum plug temperature post blow-in (10 September 2009)  
**Scenario 2** - Occurrence of the first quasi-steady state peak temperature (25 September 2009)  
**Scenario 3** - First long period with a small temperature fluctuation (22 May 2010)  
**Scenario 4** - Second long period with relatively stable plug temperature (2 May 2011)  
**Scenario 5** - Peak plug temperature representing hearth status in 2013 (9 February 2013)  

Daily averaged temperatures from the thermocouples at the side wall and hearth bottom have been applied in each scenario as the boundary condition of numerical simulation. The implementation of boundary conditions is as follows:

### Inlet
At the inlet boundary, the liquid iron temperature is set to a constant temperature, typically 1550℃. The inlet flowrate is uniformly distributed and adjusted to match the daily production.

### Outlet
Pressure outlet boundary condition is set at the taphole outlet.

### Wall
The outer face of the side-wall is aligned with the wall thermocouples and the bottom wall aligned with pad thermocouples at GL + 2906, the lowest row of thermocouples, which guarantees the temperature reading from these thermocouples can directly give the boundary condition for the side and bottom walls.

### Interface
Heat transfer through the interface is set to conservative interface flux, guaranteeing a seamless transfer through the boundaries of different domains.

## Coke bed 

The liquid domain includes the coke bed, coke free layer (CFL) and taphole. The CFL depends on the coke bed 

<div style="text-align: center;"><img src="imgs/img_in_image_box_217_8_1078_440.jpg" alt="Image" width="72%" /></div>

<div style="text-align: center;">F </div>

<div style="text-align: center;"><img src="imgs/img_in_chart_box_75_596_1141_939.jpg" alt="Image" width="89%" /></div>

<div style="text-align: center;">Figure 3. Central pad temperatures at the levels of $\mathsf{GL}+3406$ and $\mathsf{GL}+3907$ from the start of 4th campaign to the end of year 2014.</div>

<div style="text-align: center;"><img src="imgs/img_in_image_box_115_1096_1079_1631.jpg" alt="Image" width="80%" /></div>

$$\Delta\mathrm{H}=0.6\mathrm{~m}$$

<div style="text-align: center;"><img src="imgs/img_in_image_box_99_22_1102_531.jpg" alt="Image" width="84%" /></div>

<div style="text-align: center;">Fiueltldlublliklk $\Delta\mathrm{H}=0.6\mathrm{~m}$ 1.</div>

position. In the simulation, for each scenario, the different coke bed positions (floating, sitting or coke bed with gutter) have been assumed and tested.

## Convergence criteria 

The numerical computations were performed with the general purpose computational package ANSYS-CFX 14.5, a finite volume based CFD software. The convergence is set via the following criteria:

- As a first indication for the convergence of the solution towards steady state, the root mean square normalized values of H-Energy and K-TurbKE residuals are less than an acceptable value $(4\times10^{-5})$

- The global imbalances of mass, momentum and energy in the computational domains are less than 1%.

At the monitoring point, the absolute temperature change of the central pad temperature (GL+97) every 100 iterations is less than 0.5℃.

## Results and discussion

## Typical simulation results and validation 

The transfer in BF5's hearth was carried out for the operational 

<div style="text-align: center;"><img src="imgs/img_in_chart_box_225_958_1004_1645.jpg" alt="Image" width="65%" /></div>

$$\Delta\mathrm{H}=0.6\mathrm{m}$$

conditions on 10 September 2009 (Scenario 1) when the central plug temperature decreased to a local minimum for the first time in the campaign (Figure 3, point 1). Two different coke bed states have been assessed: (a) a fully sitting coke bed, and (b) a floating coke bed with $\Delta\mathrm{H}=0.6$ m. Note that $\Delta\mathrm{H}$ refers to the minimum height of CFL above the pad and the underside of the coke bed is hemi-spherically shaped. The calculated temperature distributions corresponding to these coke bed states are shown in Figure 4. Within the solid (refractory) domain, the overall temperature distribution patterns are comparable despite different absolute values. A large temperature gradient exists within the upper ceramic cup and near the taphole, and the temperature then propagates to the external hearth wall. The influence of the taphole on the temperature distribution in the lower part of hearth refractory is limited.

However, in the liquid (iron) domain, the temperature distributions are quite different for the above two coke bed states. For the fully sitting coke bed case, the temperatures in the lower part of hearth change significantly. Over a vertical height of 1.5 m, the temperature difference is approximately 40°C. In the floating coke bed case, the temperature in the liquid iron bath is relatively uniform. These temperature distributions highlight the significant effect of coke bed states on the heat transfer in the hearth.

<div style="text-align: center;"><img src="imgs/img_in_image_box_103_1184_356_1605.jpg" alt="Image" width="21%" /></div>

<div style="text-align: center;">(a)</div>

In order to better understand the temperature distribution in the liquid iron bath, the velocity field and streaklines are shown in Figure 5. All the results show a fast-moving region near the upper part of hearth. In the near-taphole region, most of the liquid iron flows directly towards the taphole (from the inlet boundary) reflecting the strong forced convection; on the opposite side of taphole, the liquid flows preferentially towards the wall, mainly driven by the strong thermally-driven buoyancy force near the wall. Owing to the hearth cooling, the liquid near the wall continuously loses enthalpy through the wall, resulting in both liquid iron temperature and density changes, which drives the fast liquid flow near the wall.

In the lower part of hearth, the flow behaviour is quite different for the various coke bed positions. For the sitting coke bed, a stagnant region is formed in the lower part of hearth. Heat transfer in this region is dominated by heat conduction and thermal dispersion, which explains the higher temperature gradients present. For the floating coke bed, the low flow resistance in the CFL results in much higher iron flow near the hearth pad. Hence, more liquid can flow directly from the top inlet to the CFL. The enthalpy (heat) transport in the hearth is dominated by convection and hence, the temperature distribution is relatively uniform and much higher than with a sitting coke bed (Figure 4).

<div style="text-align: center;"><img src="imgs/img_in_image_box_222_766_687_1087.jpg" alt="Image" width="39%" /></div>

<div style="text-align: center;">Figure 4. Flow behavior comparison.</div>

<div style="text-align: center;"><img src="imgs/img_in_image_box_466_1194_778_1605.jpg" alt="Image" width="26%" /></div>

<div style="text-align: center;">(b)</div>

In BF5, a total of 67 thermocouples are distributed across three levels in the hearth pad, i.e. $\mathsf{GL}+2906$, $\mathsf{GL}+3406$ and $\mathsf{GL}+3907$. As mentioned in Section 2.3, the temperatures at $\mathsf{GL}+2906$ are applied and used as the bottom wall boundary condition. Temperatures at the other levels, i.e. $\mathsf{GL}+3406$ and $\mathsf{GL}+3907$, are used for model validation. The comparison between model results and measured temperatures for 10 September 2009 are shown in Figure 6. For the sitting coke bed, Figure 6(a), very good agreement with day-averaged measured data is shown. The measured temperatures are slightly asymmetric, likely to be a result of slight differences in refractory arrangement and/or thermocouple position. For the floating coke bed case, the predicted temperatures are higher than measured, particularly at the highest level ($\mathsf{GL}+3907$).

In summary, the above comparison demonstrates that the sitting coke bed is the most likely hearth condition for this early period in BF5's campaign. Although the effect of other factors such as coke particle size and bed porosity distribution cannot be fully excluded, the good agreement between measured and predicted data for a sitting bed does support this set-up of the hearth geometry/meshing and the feasibility of proposed numerical model.

Interestingly, if we examine more closely the flow in the upper part of hearth using a three-dimensional streakline 

<div style="text-align: center;"><img src="imgs/img_in_chart_box_101_408_1082_1630.jpg" alt="Image" width="82%" /></div>

<div style="text-align: center;">Figure 7. Three-dimensional streakline analysis.</div>

## Analysis of plug temperature trend in a long term campaign

In Section 2.3, the hearth pad temperature trend over the first five years of the current BF5 campaign was introduced (Figure 3). Over a shorter time span, the pad temperature fluctuations observed are mainly due to the change in flow distribution related to different coke bed conditions. Over a longer time span, the temperature variation is also influenced by the hearth pad wear. Hence, the campaign life of BF5 hearth is closely linked to peak pad temperatures. Since the start of the current campaign, a number of typical scenarios have been selected for analysis and understanding of peak temperatures. For each scenario, with essentially intact hearth geometry, various coke bed conditions, sitting or floating, have been assumed and tested using CFRM.

Among the numerous case studies, the best comparisons are shown in Figure 9, together with the schematic of corresponding coke bed positions. Early in the campaign, the assumption of a sitting coke bed with large gutter and a floating coke bed with a CFL 0.3 m high results in a very good comparison between predicted and measured refractory temperatures (Figure 13 – Scenario 2&3). With a hearth geometry assumed to be intact, the peak temperatures observed are clearly caused by the intensive liquid flow distribution generated as the coke bed floats upward.

For Scenario 4 (2 May 2011), the slight increase in the maximum pad temperature suggests a coke bed with a higher CFL (0.6 m is assumed) or some minor wear of the hearth pad. Considering there is a long period with small temperature fluctuation (2 May 2011 - 12 April 2012), the higher position of the floating bed appears to be a reasonable assumption. However, for Scenario 5 (9 February...

2013), the measured pad temperature is higher compared with model predictions with a CFL of 0.6 m and it indicates that the hearth pad has experienced some wear.

Hence, in a longer term, hearth refractory wear and coke bed condition cannot be completely differentiated; however, it is essential that a consistent evolution of the refractory wear, in particular, must be imposed on such an analysis.

## Conclusion

CFRM has been upgraded based on a new and improved CFX platform, the new hearth geometry of BlueScope's No. 5 Blast furnace and the SST turbulence model. In this paper, the role of the thermally-induced buoyancy flow is highlighted since this causes a more complex iron flow distribution in the hearth. The model is validated through a comparison between measured refractory data and model predictions. The actual range in measured pad temperature fluctuation is well within the temperature difference related to the coke bed movement from a sitting to a floating bed condition.

## References

[1] Dong XF, Zulli P, Biasutti M. Prediction of blast furnace hearth condition: Part II - a transient state simulation of hearth condition during blast furnace shutdown. Ironmak Steelmak. 2018. doi:10.1080/03019233.2018.1561386.  
[2] Yoshikawa F, Szekely J. Mechanism of blast furnace hearth erosion. Ironmak Steelmak. 1981;8(4):159–168.  
[3] Ohno J, Nakamura M, Hara Y, et al. Flow of iron in blast furnace hearth. Symposia Ser Aus Inst Min Metall. 1981():10.1-10.12.  
[4] Shibata K, Kimura Y, Shimizu M, et al. Dynamics of dead-man coke and hot metal flow in a blast furnace hearth. ISI Int. 1990;30(3):208-215.  
[5] Preuer A, Winter J, Hiebler H. Computation of the iron flow in the hearth of a blast furnace. Steel Res. 1992;63(4):139–146.  
[6] Preuer A, Winter J, Hiebler H. Computation of the erosion in the hearth of a blast furnace. Steel Res. 1992;63(4):147–151.  
[7] Kowalski W, Bachhofen HJ, Ruther HP, et al. Investigation on tapping strategies at blast furnace with special regard to the state of hearth. Ironmak Conf Iron Steel Soc. 1998;57:595–606.  
[8] Takatani K, Inada T, Takata K. Mathematical modeling of iron and steel making processes. Mathematical model for transient erosion process of blast furnace hearth. ISI Int. 2001;41(10):113–1145.  
[9] Luomala MJ, Mattila OJ, Härkki JJ. Physical modelling of hot metal flow in a blast furnace hearth. Scand J Metall. 2001;30(4)

[10] Panjkovic V, Truelove JS, Zulli P. Numerical modelling of ion flow and heat transfer in blast furnace hearth. Ironmak Steelmak. 2002;29(5):390-400.

[11] Wright B, Zulli P, Bierbrauer F, et al. Assessment of refractory condition in a blast furnace hearth using computational fluid dynamics. Third International Conference on CFD in the Process Industries; 2003 December 10-12; Melbourne, Australia.

[12] Cheng WT, Huang CN, Du SW. Three dimensional iron flow and heat transfer in the hearth of a blast furnace during tapping process. Chem Eng Sci. 2005;60(16):4485–4492.

[13] Maldonado D, Zulli P, Guo BY, et al. Mathematical modelling of flows and temperature distributions in the blast furnace hearth. Fifth International Conference on CFD in the Process industries; 2006 December 13-15; Melbourne, Australia.

[14] Guo BY, Maldonado D, Zulli P, et al. CFD modelling of liquid metal flow and heat transfer in blast furnace hearth. ISI Int. 2008;48(12):1676–1685.

[15] Komiyama KM, Guo BY, Zughbi H, et al. Improved CFD model to predict flow and temperature distributions in a blast furnace hearth. Metall Mater Trans B. 2014;45(5):1895-1914.

[16] Ergun S. Fluid flow through packed columns. Chem Eng Prog. 1952;48:89-94.

[17] Kuwahara F, Nakayama A. Numerical determination of thermal dispersion coefficients using a periodic porous structure. J Heat Transfer. 1999;121(1):160–163.

[18] Zulli P. Blast furnace hearth drainage, with and without a coke-free layer [Ph.D.]. University of New South Wales; 1992.

[19] ANSYS Inc. ANSYS CFX-14.5-User Online Manual, 2013.

[21] Jimbo I, Cramb AW. The density of liquid iron-carbon alloys. Metall Mater Trans B. 1993;24(1):5–10.

[22] Gale WF, Totemeier TC. Smithells metals reference book. Oxford (UK): Elsevier Butterworth-Heinemann; 2004.

[23] Desai B, Ramna RV, Dash SK. Optimum coke-free space volume in blast furnace hearth by wall Shear Stress analysis. ISI Int. 2006;46(10):1396-1402.