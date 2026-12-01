# Fuzzy grey relational analysis for influencing factors of heat transfer in a blast furnace hearth

## ABSTRACT

For a blast furnace, the hearth erosion profile is mainly determined by the temperature distribution in the refractory. Numerical simulation was conducted to simulate the heat transfer and flow in a blast furnace hearth. Based on the simulation results, a fuzzy grey relation analysis method combining the grey entropy analysis and Euclidean grey relation analysis was put forward for evaluating the effects of various factors on the temperature distribution of sample areas at the bottom and sidewall refractory. Impacts of four typical factors (porosity of dead zone, floating height of deadman, radius of dead zone and temperature of cooling water) were evaluated by grey entropy analysis and Euclidean grey relational analysis, respectively. Lastly, a fuzzy grey relational analysis was employed to make a comprehensive evaluation of the four factors. Results have shown that the floating height of deadman is the dominant factor affecting the temperature distribution both on the bottom and sidewall.

**KEYWORDS**  
Blast furnace hearth; temperature distribution; grey entropy method; Euclidean grey relation method; fuzzy grey relational analysis

## Nomenclature 

$\begin{array}{c}{\rho}\\ {\vec{u}}\\ {\vec{R}}\end{array}$ velocity vector $[\mathsf{m}\;\mathsf{s}^{-1}]$ 

$\mu_{\mathsf{eff}}$ effective viscosity [kg/(m s)]

$\mu$ dynamic viscosity [kg/(m s)]

$\mu_{\mathrm{t}}$ turbulent viscosity [kg/(m s)]

$\gamma$ coke porosity [—]

$g$ acceleration due to gravity, 9.8 [m/s$^{-2}$]

$k$ turbulence kinetic energy $[\mathsf{m}^{2}\mathsf{s}^{-2}]$

$k_{\mathsf{eff}}$ effective thermal conductivity [W/(m K)]

$\varepsilon$ turbulence dissipation rate $[\mathsf{m}^{2}\mathsf{s}^{-3}]$

$c_{\mu}$ shear-induced turbulence coefficient [-]

$p$ pressure [Pa]

$d_{\mathsf{p}}$ mean coke particle diameter [m]

$c_{\mathsf{p}}$ specific heat [J/(kg K)]

$k_{\mathsf{iron}}$ iron thermal conductivity [W/(m K)]

$k_{\mathrm{coke}}$ coke thermal conductivity [W/(m K)]

$\xi_{i}(k)$ grey relation coefficient of i element in a sequence [—]

$\omega$ resolution coefficient, 0.5 [-]

$H(\xi_{i}^{\prime})$ grey entropy of sequence [—]

$r$ fuzzy relational grade [—]

$d_{\rho}$ mean diameter of coke particle [m]

$H_{\max}$ maximal grey entropy [-]

$r_{1}$ grey entropy grade [—]

$r_{2}$ Euclidean grey relational grades [-]

$D_{1}$ diameter of dead zone [m]

$D_{2}$ outer diameter of coke zone [m]

$D_{3}$ diameter of bottom sample area, 0.5 [m]

$\triangle h$ width of the sidewall sample area, 0.1 [m]

$\triangle H$ elevation below the taphole of sidewall sample area [m]

## Introduction

The subject of extending the campaign life of the blast furnaces has been one of the key technical points for the steel industry. Extending the blast furnace campaign life can significantly lower the costs for downtime and repairs, especially the hearth refractory relining, and increase productivity. The life span of a blast furnace mainly depends on hearth erosion, which is determined by the hot metal flow, heat load, lining materials, hearth structure, cooling strategy, etc. [1–4]. Despite the wear caused by shear stress of metal flow, the hearth erosion profile is closely related to the temperature distribution of the hearth refractory and the flow field [2–5]. Owing to existence of the coke packed bed and significant aspect ratio between the hearth and taphole diameters, the liquid iron produces a particular temperature distribution [6–11]. When the temperature of the hot metal goes below the melting point, skull formation on the hearth wall helps prevent hearth erosion [5]. In contrast, the hearth lining is highly likely to be eroded at higher temperature. As a result, detailed information of the liquid flow characteristics and heat transfer process in the hearth is critical for further exploring hearth erosion mechanisms.

Owing to the hazardous and high temperature condition inside the hearth, it is difficult to directly observe or measure the hot metal flow, the remaining hearth lining or temperature distribution inside the hearth. Cold model experiments have therefore been performed to simulate the drainage process of liquid iron and slag [9–11]. In these experiments, water and packing substitutes were used to simulate the liquid and coke particles. They studied the formation behaviour of the coke free zone and the liquid flow pattern during the accumulation and drainage periods. Based on the findings, they also numerically investigated the influence of the coke zone on the hot metal flow and heat transfer process using a coarse mesh. In recent years, computational fluid dynamics has been widely used to visualise the internal hearth conditions. Significant effort has been directed towards developing mathematical models to describe the flow characteristics and heat transfer in the hearth [5–8,12–23]. In the early investigations, the accuracy of mathematical models was limited by the use of coarse mesh, laminar bulk flow, assumptions of constant thermal properties etc. [12–14]. Based on this previous research, Panjkovic et al. considered turbulence in their model calculated by a simplified zero-equation turbulence model [15]. With the employment of the modified k-ε model developed by

Nakayama and Kuwahara et al. also included in their hearth model the thermal buoyancy, thermal dispersion enhanced by the tortuous flow path in the pores, turbulent kinetic energy and its dissipation induced by coke particles. Lately, in order to seek better agreement with measured temperatures, Keisuke et al. further improved the model by replacing the k-ε model with the k-ω SST model as well as using the thermal dispersion empirical correlation given by Yang et al., instead of Kuwahara et al.

These models contributed to further research on understanding the relationships between hearth erosion, liquid iron flow and temperature distributions in the hearth. Investigations on the impact of various factors including hearth geometry, inner conditions and cooling strategies on the flow and temperature distributions in the flow domain and refractory have been performed. It was found that physical conditions of deadman and coke free zone affect the flow field, such as coke bed porosity, deadman shape and floating height of deadman, etc. Besides, the effect of shear stress, the taphole position and its geometries structure have also been studied. However, most of these investigations are limited to the physical and geometrical features of the deadman, and many of these studies only provide a simplified analysis of parameters. As is well known, heat transfer through the hot face is mainly by convection. The hot face above is defined as the interface between the hot metal and the hearth lining or the skull if it was formed on the hearth lining. Therefore, for a given blast furnace hearth, the temperature distribution in the refractory is closely related to the velocity field. Based on the discussion above, a new method to evaluate influences of various factors on the temperature distribution was proposed in the present study. Compared with previous parametric studies, the present study uses a quantitative analysis of the influence of various factors on the temperature distribution.

This work aims to determine the primary factor that affects the temperature at sample areas on the hot face. However, there are many factors affecting the temperature distribution. So, only a few are chosen and investigated in the present study. Orthogonal experimental design (OED) is employed to obtain as few representative simulation cases as possible. Grey relational analysis (GRA) is widely used to evaluate the various levels of different influence factors. Therefore, the combination of these two methods can be used to investigate the impact of various factors on the temperature of sample areas, which could provide further understanding of the influence of various factors on the heat transfer.

## Numerical investigation 

## Geometric model 

In this work, a typical blast furnace hearth investigated in the literature is simulated. The physical configuration of the hearth with slight simplification is presented in Figure 1. The inner diameter of the hearth pool is 11.5 m. The sidewall is comprised of carbon brick of 2m length, the outside of which is surrounded by a steel shell and ram layer, each of 0.075 m thickness. Two layers of ceramic refractory lining and one layer of carbon block (1.2 m) beneath them from the bottom. The taphole is 100 mm in diameter inclined at 12° to the horizontal. The inner state is shown in Figure 2, where the deadman is divided into two regions including the deadzone and cokezone. The hearth is treated as symmetric about the plane defined by the hearth centreline and the taphole.Therefore, only half of the hearth needs to be modelled.

## Mathematical model 

Several assumptions as mentioned in other investigations are made to establish the numerical model: (a) the modeling is limited to single-phase iron flow.(b) The top inlet surface remains at a certain level above the taphole. (c) Steady-state flow and heat transfer without chemical reaction. (d) The cone shape of the deadman is considered. Based on the assumptions above and the work of Panjkovic et al., the current model considers turbulent flow and heat transfer in porous media. The macroscopic governing equations for flow in porous media are derived from the volume-averaging of the microscopic equations. The mean flow equations for continuity and momentum balance in an isotropic porous medium are expressed as follows:

For mass conservation 

$$\nabla\cdot\left(\gamma\rho\vec{u}\right)=0$$

where $\rho$ is the iron density and $\vec{u}$ is the velocity vector.

<div style="text-align: center;"><img src="imgs/img_in_image_box_258_1244_947_1632.jpg" alt="Image" width="57%" /></div>


<div style="text-align: center;">Schematic diagram of blast furnace.</div>


<div style="text-align: center;"><img src="imgs/img_in_image_box_157_36_1027_430.jpg" alt="Image" width="73%" /></div>


<div style="text-align: center;">Figure 2. Vertical section of deadman and tested sample areas.</div>


For momentum conservation 

<div style="text-align: center;">Table 1. Thermophysical property.</div>



<div style="text-align: center;"><html><body><table border="1"><thead><tr><td>Table 1. Thermophysical property. Molten iron</td><td></td></tr></thead><tbody><tr><td>Viscosity [kg/(m s)]</td><td>Temperature dependent</td></tr><tr><td>Thermal conductivity [W/(m K)]</td><td>0.0158T(K)</td></tr><tr><td>Specific heat [J/(kg K)]</td><td>832,1042–1183 K</td></tr><tr><td></td><td>433.62+0.148T,1183–165 K</td></tr><tr><td></td><td>503.92+0.119T,1665–1810 K</td></tr>

<table>
<tr><td>Density [kg/m³]</td><td>7000</td></tr>
<tr><td>Refractory</td><td></td></tr>
<tr><td>Specific heat [J/(kg K)]</td><td>710</td></tr>
<tr><td>Thermal conductivity of Carbon 7RD-N [W/(m K)]</td><td>18</td></tr>
<tr><td>Thermal conductivity of Graphite 6RG-S [W/(m K)]</td><td>45</td></tr>
<tr><td>Thermal conductivity of ACS Alumina Brick 402 [W/(m K)]</td><td>$9.8,\bar{T}\leq600^{\circ}\mathsf{C}$</td></tr>
<tr><td></td><td>10.9, $T\geq1200^{\circ}\mathsf{C}$</td></tr>
<tr><td>Thermal conductivity of 65% Alumina Brick 401 [W/(m K)]</td><td>2.17, $T\leq200^{\circ}\mathsf{C}$</td></tr>
<tr><td></td><td>2.12, $T=400^{\circ}\mathsf{C}$</td></tr>
<tr><td></td><td>1.95, $T=600^{\circ}\mathsf{C}$</td></tr>
<tr><td></td><td>1.89, $T=800^{\circ}\mathsf{C}$</td></tr>
<tr><td></td><td>1.96, $T\geq1000^{\circ}\mathsf{C}$</td></tr>
<tr><td>Coke bed</td><td></td></tr>
<tr><td>Particle diameter [m]</td><td>0.04</td></tr>
<tr><td>Thermal conductivity [W/(m K)]</td><td>$[0.973+(6.34\times10^{-4}T)](1-\gamma^{2/3})$ [17]</td></tr>
</table>

$$\begin{array}{r l}
{\nabla\cdot\left(\gamma\rho\cdot\vec{u}\vec{u}\right)-\nabla\cdot\left(\gamma\mu_{\mathrm{eff}}[\nabla(\vec{u})+(\nabla\vec{u})^{T}]\right)}&{{}}\\
{=-\gamma\nabla p+\rho\gamma\vec{g}+\gamma\vec{R}}
\end{array}$$

where 

$$\mu_{\mathsf{eff}}=\mu+\mu_{\mathsf{t}}$$

$$\mu_{\mathrm{t}}=\rho c_{\mu}\frac{k^{2}}{\varepsilon}$$

where $\mu$, $\mu_{\tau}$, $k$, $c_{\mu}$, $\varepsilon$, $\gamma$, $\vec{g}$, $p$ are the dynamic viscosity, turbulent viscosity, turbulence kinetic energy, turbulence dissipation rate, turbulent model constant, coke porosity, acceleration of gravity and pressure, respectively. The last term in the right side of Equation (2) is the resistance to the flow in porous media. According to the Ergun's equation, the resistance force for homogeneous porous media in present work is given by:

$$\vec{R}=150\mu\frac{(1-\gamma)^{2}}{\gamma^{3}d_{\mathrm{p}}^{2}}\vec{u}+1.75\rho\frac{(1-\gamma)}{\gamma^{3}d_{\mathrm{p}}}\vec{u}|\vec{u}|$$

where $d_{\mathrm{p}}$ is the mean coke particle diameter. Assuming thermal equilibrium between the fluid and porous media, the energy equations for the fluid and solid phases are expressed as follow:

$$\gamma\rho c_{\mathrm{p}}\nabla\cdot\left(\rho\vec{u}\cdot\vec{T}\right)=\nabla\cdot\left(k_{\mathrm{eff}}\cdot\nabla T\right)$$

$c_{\mathsf{p}}$ is the specific heat of liquid iron, $k_{\mathsf{eff}}$ is the effective thermal conductivity defined by the volume average of the molten iron thermal conductivity and the coke thermal conductivity.

$$k_{\mathrm{eff}}=\gamma k_{\mathrm{iron}}+(1-\gamma)k_{\mathrm{coke}}$$

Based on the geometric model and the above equations, the numerical computations were solved using the CFD package ANSYS-Fluent 15. Standard $k-\varepsilon$ turbulent model and non-slip wall boundary treat are selected to achieve better convergence. The thermophysical properties of materials are displayed in Table 1. With the help of a user-defined function, the shape, location and porosity of the coke bed can be changed easily [23]. The residuals for continuity, momentum and species are set as $1\times10^{-3}$ for convergence, while the residual for energy is set as $1\times10^{-6}$ for the convergence criterion. The boundary conditions in the numerical model are listed as follows:

(a) The slag-iron surface of hot metal is an inlet flow boundary with a given velocity and temperature. The inlet velocity is set to zero over the deadman, while over other areas, it is assumed to be uniform according to the production rate 105 kg $s^{-1}$. The temperature at the inlet is set to be 1773 K.

(b) An outflow boundary condition is assumed at the outlet due to the relatively large length-diameter ratio not less than 20.

(c) The top surface of the refractory is set as adiabatic by reference to most investigations. The sidewall and bottom wall are cooled by water at a certain temperature and the heat coefficients are set to be constant. In this simulation, a thermal resistance is imposed to the ram material and steel to model heat transfer across them, by which there is no need to mesh the wall thickness [23]. In the following case for grid independence study and model verification, the values of porosity of each zone are the same as that set in the literature [24], and they are 0, 0.5, 0.8, respectively, for the deadzone, coke zone and free zone. The diameter of deadzone (D1) and coke zone (D2) are 2.3 and 3.3 m, respectively. The temperature of cooling water is 30°C and the heat convection coefficient are 3000 $\mathsf{W}/(\mathsf{m}^2$ K) both at the sidewall and bottom [24,25].

## Grid independence and model verification

## Grid independence 

A three-dimensional block-structured numerical grid is employed in this model for better and quicker solving of the numerical calculation. Since in some regions the velocity and temperature tend to vary greatly, e.g. the vicinity near taphole, the resolution of the grid is high there. Besides, considering the possible impact of the grid size on the final results of the numerical model, three various meshes (coarse, medium, fine) are generated to investigate the temperature distribution along the hearth centre line.

<div style="text-align: center;"><img src="imgs/img_in_chart_box_88_54_562_406.jpg" alt="Image" width="39%" /></div>

<div style="text-align: center;">Figure 3. Grid independency study.</div>

Figure 3 shows the temperature distribution along the hearth centre line at different elevations. It can be seen that results from various meshes are nearly the same in the range between 200 and 1800 K. However, from the enlarged part, differences can be observed clearly between profiles. Obviously, the temperature profile of the medium mesh with 3293661 cells is very close to that of the fine mesh with 5268326 cells, while the coarse mesh profile is always below the others. Comparing with the fine mesh, a difference of more than 40 K appears for the coarse mesh and the maximum difference is less than 20 K for the medium mesh. As a result, the medium mesh with 3293661 cells is adopted for better accuracy and less computational time.

## Model verification 

Efforts have been made to thoroughly verify the CFD model for better accuracy. Refractory temperatures computed by the medium mesh model are presented together with temperatures measured by deep thermocouples (125 mm into sidewall brick) provided in the literature. Figure 4(a) shows the vertical temperature distribution at three angles (7.5°, 16.25° and 27.5°) off the taphole. Figure 4(b) shows circumferential temperature files at two levels $(x=3.37$ m and 2.07 m). Overall, the simulated results agree with measured temperatures very well in terms of the magnitude and the trend. The maximum relative error is less than 10%, which is acceptable. As a result, the numerical model is adopted to investigate the effects of various factors on the temperature distribution at the sample areas on the hot face.

## Evaluation model

## Orthogonal experimental design 

Orthogonal experimental design is popularly used to investigate test cases with multiple factors and levels [26]. This method can help reduce the number of test cases and meanwhile select the reasonable and representative levels of the factors. It has been applied to many fields as it can save a great amount of time for acquiring the optimum level 

<div style="text-align: center;"><img src="imgs/img_in_chart_box_637_30_1145_827.jpg" alt="Image" width="42%" /></div>


<div style="text-align: center;">Figure 4. Numerical and measured results. (a) Deep thermocouples along the vertical direction and (b) deep thermocouples at two levels:$\chi_{1}^{\dot{}}=3.37$ 'm,$\chi_{2}=2.07\ m$ 1. </div>


group of factors [27-29]. In this paper, four factors are investigated, and each of them has three levels. An orthogonal design Table $\mathsf{L}_{9}(3^{4})$ I was constructed to reduce the number of test cases from 81 to 9.



## Fuzzy grey relational analysis 

Grey relational analysis (GRA) is proposed [30] in order to obtain the statistical description of the degree of approximation among the sequences by a grey relational grade.This method has been extensively applied in many other fields [31–37]. In this work, an improved fuzzy grey relational analysis (FGRA) combining the grey entropy evaluation model and the Euclidean grey relational evaluation model is applied to evaluate the impact of various factors on the average temperature of sample areas at the hot face. The steps are expressed as follows:

Step 1: Find a comparative sequence and reference sequence. Suppose that the number of the investigated factors is m and each of them has n various conditions, the reference sequence is described as follows:

$$Y=[y(1)y(2)\cdots y(n)]$$

The comparative sequence is expressed as follows:

$$\boldsymbol{x}=\left[\begin{matrix}{\boldsymbol{x}_{1}}\\ {\boldsymbol{x}_{2}}\\ {\vdots}\\ {\boldsymbol{x}_{m}}\end{matrix}\right]=\left[\begin{matrix}{\boldsymbol{x}_{1}(1)}&{\boldsymbol{x}_{1}(2)}&{\cdots}&{\boldsymbol{x}_{1}(n)}\\ {\boldsymbol{x}_{2}(1)}&{\boldsymbol{x}_{2}(2)}&{\cdots}&{\boldsymbol{x}_{2}(n)}\\ {\vdots}&{\vdots}&{\vdots}&{\vdots}\\ {\boldsymbol{x}_{m}(1)}&{\boldsymbol{x}_{m}(2)}&{\cdots}&{\boldsymbol{x}_{m}(n)}\end{matrix}\right]$$

Step 2: No dimensionalise original sequences. It is necessary to unify the investigated factors and the reference variable as they have dierent units.Equation (8) is used to normalise the factors and reference variable.



$$\begin{aligned}&x_{i}(k)^{\prime}=\frac{x_{i}(k)-\min x_{i}(k)}{\max x_{i}(k)-\min x_{i}(k)}\\ &\quad(i=1,2,3\ldots m;k=1,2,3\ldots\eta)\\ \end{aligned}$$

Step 3: Calculate the grey relation coefficient and the grey average relation grade.The grey relation coefficient is

defined as the difference value between the correspondent elements in the reference sequence and the comparative sequence, which is seen in Equation (9). The grey average relation grade calculated by Equation (10) is defined as the average value of all the grey relation coefficients for the investigated sequence:

$$\xi_{i}(k)=\frac{\min_{i}\min_{k}\left|y(k)^{\prime}-x_{i}(k)^{\prime}\right|+\omega\max_{i}\max_{k}\left|y(k)^{\prime}-x_{i}(k)^{\prime}\right|}{\left|y(k)^{\prime}-x_{i}(k)^{\prime}\right|+\omega\max_{i}\max_{k}\left|y(k)^{\prime}-x_{i}(k)^{\prime}\right|}$$

$$\overline{\gamma_{i}}=\frac{1}{n}\sum_{k=1}^{n}\xi_{i}(k)$$

ω is the resolution coefficient which means the weight of the maximum absolute difference. It is in the range from 0 to 1 and in this paper is set at 0.5. Step 4: Calculate the grey entropy relation grade 

Derived from the grey relation degree analysis, the grey relation entropy analysis is aimed to reduce the partial correlation tendency and the individuality information loss caused by the use of average value[4]. It is conducted by using information entropy theory to describe the similarity and adjacent balance between the reference sequence and the comparative sequence. The greater the value of the grey entropy relation grade, the better the evaluation object. The calculation is based on the grey relation coefficient sequence. First, let sequence $\xi_{i}=\{\xi_{i}|i=1,2,\dots,n\}$, where the unitary sequence can be expressed as:

$$\xi_{i}(k)^{\prime}=\frac{\xi_{i}(k)}{\sum_{k=1}^{n}\xi_{i}(k)}$$

Suppose $\xi_{i}^{\prime}=\{\xi_{i}^{\prime}|i=1,2,\dots,n\}$, the grey entropy of sequence $\xi_{i}^{\prime}$ is defined by 

$$H(\xi_{i}^{\prime})=-\sum_{k=1}^{n}\xi_{i}^{\prime}(k)\ln\xi_{i}^{\prime}(k).$$

$H_{\mathrm{m}}$ is the maximum grey entropy, which is obtained when all elements in sequence $\xi_{i}^{\prime}$ are equal. Thus, the grey entropy grade of sequence $\xi_{i}^{\prime}$ can be obtained 

$$r_{1}=B(\xi_{i}^{\prime})=\frac{H(\xi_{i}^{\prime})}{H_{\mathrm{m}}}.$$

<div style="text-align: center;">Table 2. Factors and levels.</div>

<div style="text-align: center;"><html><body><table border="1"><thead><tr><td>Table 2. Factors and levels.</td><td colspan="4">Factors</td></tr><tr><td>Levels</td><td>Deadzone porosity</td><td>Deadman floating height (m)</td><td>Deadzone radius (m)</td><td>Cooling water temperature (℃)</td></tr></thead><tbody><tr><td>1</td><td>0</td><td>0</td><td>3</td><td>30</td></tr><tr><td>2</td><td>0.2</td><td>0.15</td><td>2.3</td><td>40</td></tr><tr><td>3</td><td>0.4</td><td>0.30</td><td>2.8</td><td>50</td></tr></tbody></table></body></html></div>

Step 5: Calculate the Euclidean grey relation grade. The Euclidean distance in the fuzzy mathematics is employed to mark the difference between the reference sequence and the comparative sequence. Then the Euclidean grey relational grades $r_{2}$ can be expressed by Equation (9):

$$r_{2}=1-\frac{1}{\sqrt{n}}\sqrt{\sum_{k=1}^{n}\left[1-\xi_{i}(k)\right]^{2}}.$$

Step 6: Calculate the fuzzy grey relational grades. Based on the grey entropy grades and the Euclidean grey relational grades, the fuzzy relational grade of the investigated factors are calculated by the following formula:

$$r=\sqrt{\frac{r_{1}^{2}+r_{2}^{2}}{2}}$$

Step 7: Rank. According to the magnitude of the fuzzy grey relational grades, the impact level of the investigated factors is ranked.

## Results and discussion

## Results based on orthogonal experimental design

Based on most recent investigations, four main factors that impact the temperature and velocity distribution are defined: porosity of deadman, floating height of deadman, radius of deadman, and the cooling water temperature. Each of them has three investigated levels presented in Table 2. Therefore, nine test cases are arranged by the orthogonal design Table $\mathsf{L}_{9}(3^{4})$, which is displayed in Table 3.

Area-weighted average temperature over the sample areas of the hot face, namely, the solid/liquid interface, is investigated in this work. The circular area on the bottom hot face with a diameter (D3) of 1.5 m and the central band area on the side wall with a height (H) of 0.1 m below the taphole are taken as the sample areas. Figure 2 illustrates where the sample areas are located in the hearth. The simulation conditions and calculated temperature are shown in Table 3 and Figure 5. It is obvious that results in Figure 5(a) show a clear difference while those in Figure 5(b) are very similar. As shown in Figure 5(a), Case 1 and Case 4 have a temperature

<div style="text-align: center;">Table 3. Simulation conditions and results of test cases.</div>

<div style="text-align: center;"><html><body><table border="1"><thead><tr><td>Case</td><td>Deadzone porosity</td><td>Deadman floating height (m)</td><td>Deadzone radius (m)</td><td>Cooling water temperature (℃)</td><td>Bottom temperature (℃)</td><td>Sidewall temperature (℃)</td></tr></thead><tbody><tr><td>1</td><td>0.2</td><td>0</td><td>1.5</td><td>30</td><td>1042.41</td><td>1251.28</td></tr><tr><td>2</td><td>0.2</td><td>0.15</td><td>2.3</td><td>40</td><td>1343.02</td><td>1249.02</td></tr><tr><td>3</td><td>0.2</td><td>0.3</td><td>2.8</td><td>50</td><td>1353.71</td><td>1290.96</td></tr><tr><td>4</td><td>0.3</td><td>0</td><td>2.3</td><td>50</td><td>993.22</td><td>1247.92</td></tr><tr><td>5</td><td>0.0</td><td>0.15</td><td>2.8</td><td>30</td><td></td><td></td></tr></tbody></table></body></html></div>

<table>
<tbody>
<tr><td>6</td><td>0.3</td><td>0.3</td><td>1.5</td><td>40</td><td>1366.15</td><td>1246.91</td></tr>
<tr><td>7 8</td><td>0.4 0.4</td><td>0</td><td>2.8</td><td>40</td><td>1179.43</td><td>1248.23</td></tr>
<tr><td></td><td>0.4</td><td>0.15</td><td>1.5</td><td>50</td><td>1181.46</td><td>1249.87</td></tr>
<tr><td>9</td><td></td><td>0.3</td><td>2.3</td><td>30</td><td>1360.01</td><td>1247.71</td></tr>
</tbody>
</table>

<div style="text-align: center;"><img src="imgs/img_in_chart_box_42_70_552_771.jpg" alt="Image" width="42%" /></div>

<div style="text-align: center;">Figure 5. Temperatures of various cases. (a) Sample area on the bottom wall and (b) sample area on the sidewall.</div>

<div style="text-align: center;"><img src="imgs/img_in_chart_box_48_864_547_1585.jpg" alt="Image" width="41%" /></div>

<div style="text-align: center;">Figure 6. Grades of temperature on bottom sample area. (a) Grey average relation grades, grey entropy grades and Euclidean grey relational grades and (b) fuzzy grey relational grades.</div>

Below Case 5, Case 6, Case 9 the temperature is much higher. From Table 2, it can be seen that the floating height of deadman determines the temperature distribution near the bottom interface inside the pool. Although with the same floating height, there is an obvious difference between Case 5 and Case 8. This is mainly as a result of a lower heat flux through the bottom area induced by a higher cooling water temperature for Case 8. From Figure 5(b), Case 3 has the highest average temperature on the sidewall, with the highest floating height and deadman diameter. Overall, each factor has its own impact on the area-weighted average temperatures and this impact cannot be observed directly from the simulated results.

## Results based on FGRA 

For evaluating the effects of various factors on the area-weighted average temperatures, an improved FGRA method is employed in this work, which combines the grey entropy and Euclidean grey relational grades.

(1) Pretreatment of matrixes by the dimensionless method  
The average temperature of the two sample areas under various conditions are considered as reference matrices $y_{1}(k)$ and $y_{2}(k)$, respectively. Porosity of deadzone, floating height of deadman, radius of deadzone, and the cooling water temperature are taken to be the elements $x_{1}(k)$, $x_{2}(k)$, $x_{3}(k)$ and $x_{4}(k)$ in the comparison matrix, respectively. The reference and comparison matrices are non-dimensionalised by Equation (8) as follows:

<div style="text-align: center;"><img src="imgs/img_in_chart_box_620_852_1121_1587.jpg" alt="Image" width="42%" /></div>

<div style="text-align: center;">Figure 7. Grades of temperature on sidewall sample area. (a) Grey average relation grades, grey entropy grades and Euclidean grey relational grades and (b) fuzzy grey relational grades.</div>

<table border="1">
<tbody>
<tr>
<td>$x_{1}(k)$</td>
<td colspan="3">[x₁1(k)-x₁(1)]/[x₁(9)-x₁(1)]</td>
<td>0.0000</td>
<td>0.0000</td>
<td>0.0000</td>
<td>0.5000</td>
<td>0.5000</td>
<td>0.5000</td>
<td>1.0000</td>
<td>1.0000</td>
<td>1.0000</td>
</tr>
<tr>
<td rowspan="3">$x_{2}(k)$</td>
<td rowspan="3">$x_{3}(k)$ $x_{4}(k)$</td>
<td>[x2(k)−x2(1)]/[x2(9)-x2(1)]</td>
<td rowspan="6">=</td>
<td>0.0000</td>
<td>0.2857</td>
<td>1.0000</td>
<td>0.0000</td>
<td>0.2857</td>
<td>1.0000</td>
<td>0.0000</td>
<td>0.2857</td>
<td>1.0000</td>
</tr>
<tr>
<td>[x3(k)-x3(1)]/[x3(9)-x3(1)]</td>
<td>0.0000</td>
<td>0.6153</td>
<td>1.0000</td>
<td>0.6153</td>
<td>1.0000</td>
<td>0.0000</td>
<td>1.0000</td>
<td>0.0000</td>
<td>0.6153</td>
</tr>
<tr>
<td rowspan="2">[x4(k)−x4(1)]/[x4(9)−x4(1)]</td>
<td rowspan="2">0.0000</td>
<td rowspan="2">0.3333</td>
<td rowspan="2">1.0000</td>
<td rowspan="2"></td>
<td rowspan="2">1.0000</td>
<td rowspan="2">0.0000</td>
<td rowspan="2">0.3333</td>
<td rowspan="2">0.3333</td>
<td rowspan="2">1.0000</td>
<td rowspan="2">0.0000</td>
</tr>
<tr>
<td></td>
</tr>
<tr>
<td>$y_{1}(k)$</td>
<td></td>
<td>[y1(k)-y₁(4)]/[y₁(6)-y₁(4)]</td>
<td></td>
<td>0.1319</td>
<td>0.9379</td>
<td>0.9666</td>
<td>0.0000</td>
<td>0.9289</td>
<td>1.0000</td>
<td>0.4993</td>
<td>0.5047</td>
<td>0.9835</td>
</tr>
<tr>
<td rowspan="2">$y_{2}$</td>
<td rowspan="2">[y2(k)-y2(6)]/[y2(3)-y2(6)]</td>
<td rowspan="2"></td>
<td rowspan="2">0.0992</td>
<td rowspan="2">0.0479</td>
<td rowspan="2"></td>
<td rowspan="2">1.0000</td>
<td rowspan="2">0.0229</td>
<td rowspan="2">0.1144</td>
<td rowspan="2">0.0000</td>
<td rowspan="2">0.0299</td>
<td rowspan="2">0.0671</td>
<td rowspan="2">0.0181</td>
</tr>
<tr>
<td></td>
</tr>
</tbody>
</table>

(2) Calculation of the grey relation coefficient and the average relation grade

The grey relation coefficient of each element in the comparison matrix is calculated by Equation (9) and the average relation grade of each sequence is calculated by Equation (10). Figure 6(a) and Figure 7(a) illustrate the grey average relation grade of the four factors to the temperature. As shown in Figure 6(a), a major difference can be observed among four factors, which displays that the floating height of deadman has the highest, while the porosity has the lowest. However, much smaller differences exist in Figure 7(a), which indicates that the four factors have a similar impact on the temperature of the sidewall sample area.

(3) Calculation of the grey entropy relation grade and the Euclidean grey relation grade

Based on the grey relation coefficient and the average relation grade above, the grey entropy relation grade and the Euclidean grey relation grade can be calculated by Equations (11)-(14). Figure 6(a) and Figure 7(a) illustrate all three grades of four factors to the temperature together. It can be found that the average relation grade and the Euclidean grey relation grade have the same variation tendency, while the grey entropy relation grade has a small difference. As shown in Figure 6(a), the three grades of the floating height are the maximum among all factors. Comparing with the average relation grade, the Euclidean grey relation grade of the porosity and cooling temperature are closer. From Figure 7(a), the grey entropy grade of the cooling temperature has the highest, while the grey entropy grade for the diameter of the deadzone has the lowest. Actually, all grades of the four factors are nearly the same to the sidewall temperature.

## (4) Calculation of the fuzzy grey relational grades

The fuzzy grey relational grades of the four factors are calculated by Equation (15), the results of which are shown in Figure 6(b) and Figure 7(b). As discussed previously, the fuzzy grey relational grades provide a comprehensive analysis of the average value and its fluctuation, using information entropy theory and Euclidean grey relation analysis. As a result, the fuzzy grey relational grade of the four factors is 0.7898, 0.8693, 0.8108 and 0.7833, respectively, for the bottom area. The values are 0.7826, 0.8187, 0.8061 and 0.8152, respectively, for the sidewall area. Therefore, the rank of their impact on the temperature will be obtained as follow:

For the temperature of the bottom wall sample area: $x2 > x3 > x1 > x4$;

For the temperature of the side wall sample area: $x2 > x4 > x3 > x1$

This indicates that the floating height of the deadzone has the most noticeable effect on the temperature, both the bottom wall and the sidewall sample areas. According to the results, the floating height is a key factor to be considered in the management of hearth erosion.

## Conclusions

In this paper, an investigation of liquid iron flow and coupled refractory-liquid heat transfer problem is conducted in the blast furnace hearth using three-dimensional computational fluid dynamics. OED and FGRA are employed to evaluate the impacts of various factors on temperature at sample areas of the refractory wall. As a result, the conclusions are summarised as follows:

(i) A higher floating height of deadman leads to higher temperature both on the bottom and sidewall. Besides, a higher cooling temperature will reduce the heat flux through the hot face and therefore lower its temperature.

(ii) The average grey relational grade and the Euclidean grey relational grades both indicate that the floating height of deadman has the most noticeable effect on the temperature at the bottom and the sidewall, while the porosity of deadzone has the lowest effect on the temperature both at the bottom and sidewall.

(iii) The impacts of the four factors are ranked from the most important to the least important as floating height of deadman, radius of deadzone, porosity of deadzone and temperature of cooling water to the bottom wall; floating height of deadman, temperature of cooling water, radius of deadzone, porosity of deadzone to the side wall.

## References 

[1] Shinotake A, Nakamura H, Yadoumaru N, et al. Investigation of blast furnace hearth sidewall erosion by core sample analysis and consideration of campaign operation. ISIJ Int. 2003;43:31–330.  
[2] Silva SN, Vernilli F, Justus SM, et al. Wear mechanism for blast furnace hearth refractory lining. Ironmak Steelmak. 2005;32:459–467.  
[3] Wan-Ren XU, Zhu RL, Zhang LL, et al. Reason and control practice of hearth sidewall erosion of No.2 BF at Baosteel. Ironmak Steelmak. 2007;42:8-12.  
[4] Andreev K, Louwerse G, Peeters T, et al. Blast furnace campaign extension by fundamental understanding of hearth processes. Ironmak Steelmak. 2017;44(2):81-91.  
[5] Steel Res Int. 2014;85:891-901.  
[6] ISIJ Int. 2013;53:988–994.  
[7] Shao H. Analysis of blast furnace hearth using a two-phase flow model of the taphole. ISIJ Int. 2011;51:28–235.  
[8] Guo BY, Yu AB, Zulli P, et al. CFD modeling and analysis of the flow heat transfer and mass transfer in a blast furnace hearth. Steel Res Int. 2011;82:579–586.  
[9] Shibata K, Kimura Y, Shimizu M, et al. Dynamics of dead-man coke and hot metal flow in a blast furnace hearth. ISIJ Int. 1990;30:208–215.  
[10] Shinotake A, Ichida M, Ootsuka H, et al. Bottom shape of blast furnace deadman and its floating/sinking behavior by 3-dimensional model experiment. Tetsu-to-Hagane. 2009;89:573-580.  
[11] Agwu Nnanna AG, Uludogan A, Roldan D, et al. Water model of a blast furnace hearth for flow pattern investigation. AISTech 2004 Proceedings, Charlotte, North Carolina. 2005;1:35–46.  
[12] Preuer A, Winter J, Hiebler H. Computation of the erosion in the hearth of a blast furnace. Steel Res. 1992;63:139–147.  
[13] Yoshikawa F, Szekely J. Mechanism of blast furnace hearth erosion. Ironmak Steelmak. 1981;8:159–168.  
[14] Takatani K, Inada T, Takata K. Mathematical model for transient erosion process of blast furnace hearth. ISIJ Int. 2001;41:11–15.  
[15] Panjkovic V, Truelove JS, Zulli P. Numerical modeling of flow and heat transfer in blast furnace hearth. Ironmak Steelmak. 2002;29:390–400.  
[16] ISIJ Int. 2008;48:1.  
[17] Nakayama A, Kuwahara F. A macroscopic turbulence model for flow in a porous medium. J Fluids Eng. 1999;121:427–433.  
[18] Komiyama KM, Guo B, Zughbi H, et al. Improved CFD model to predict flow and temperature distributions in a blast furnace hearth. Metall Mater Trans B - Process Metall Mater Process Sci. 2014;45:1895-1914.  
[19] Yang C, Nakayama A. A synthesis of tortuosity and dispersion in effective thermal conductivity of porous media. Int J Heat Mass Transf. 2010;53:3222-3230.  
[20] Shao L, Saxén H. Numerical prediction of iron flow and thermal erosion in the blast furnace hearth. Steel Res Int. 2012;83:7.  
[21] Dash SK, Jha DN, Ajmani SK, et al. Optimization of taphole angle to minimize flow induced wall shear stress on the hearth. Ironmak Steelmak. 2004;31:207–215.  
[22] Zhan R, Dead R, Fk Hua D, et al.

Numal alyo blast furnace hearth inner profile by using CFD and heat transfer 

model for different time periods.  
[23] ANSYS Inc. ANSYS FLUENT UDF manual; 2010.  
[24] Yan F, Hou CQ, Huang D, et al. 3-D computational modeling of a blast furnace hearth. In AISTech 2004 Conference, Nashville; 2004.  
[25] Zhou CQ, Huang D, Zhao Y, et al. Computational fluid dynamics analysis of 3d hot metal flow characteristics in a blast furnace hearth. J Therm Sci Eng Appl. 2010;2:011006.  
[26] Taguchi G. Introduction to quality engineering: design into products and processes. In ARRB Group Limited; 196.  
[27] Ji L, Si, Liu H, et al. Application of orthogonal experimental design in synthesis of mesoporous bioactive glass. Microporous Mesoporous Mater. 2014;184:122–126.  
[28] Shan W, Wu L, Tao N, et al. Optimization method for green SrAl2O4:EuDy by microwave irradiation using orthogonal experimental design. Ceram Int. 2015;41:15034–15040.  
[29] Yang P, Tan, Un H, et al. Fire accident reconstruction based on LES field model by using orthogonal experimental design method. Adv Eng Softw. 2011;42:954–962.  
[30] Deng JL. Introduction to Grey system theory. J Grey Syst.;:124.  
[31] Jiaqiang E, Li Y, Gong J. Function chain neural network prediction on heat transfer performance of oscillating heat pipe based on grey relational analysis. J Cent South Univ Technol. 2011;8(5):1733-1737.  
[32] Kadier A, Abdehaian P, Imai, et al. Grey relational analysis for comparative assessment of different cathode materials in microbial electrolysis cells. Energy. 2015;90:1556–1562.  
[33] Zuo Q, Zhang D, Jiaqiang E, et al. Comprehensive analysis on influencing factors of composite regeneration performance of a diesel particulate filter. Environ Prog Sustain Energy. 2016;:8-.  
[34] Yang, Wu L. Grey method for renewable selection. International conference on wireless communications, networking and mobile computing; 2007. p. 4682–4685.  
[35] Zuo W, Jiaqiang E, Li X, et al. Orthogonal experimental design and fuzzy grey relational analysis for emitter efficiency of the microcylindrical combustor with a step. Appl Therm Eng. 2016;103:945–951.  
[36] Zhou S, Zhou L, Yu L, et al. Monitoring chip fatigue in an IGBT module based on grey relational analysis. Microelectron Reliab. 2015;56:49–52.  
[37] Wang ZW, Lei TZ, Xia C, et al. Optimization of a biomass briquette fuel system based on grey relational analysis and analytic hierarchy process: a study using cornstalks in China. Appl Energy. 2015;157:523-532.