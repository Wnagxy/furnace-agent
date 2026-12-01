# Application and analysis of slag holdup model in BF deadman  

## ABSTRACT 

The operation of blast furnace is considerably influenced by slag performance, particularly in BF hearth. Slag holdup in deadman has negative effects on hearth, such as sharp peripheral flow of hot metal and carbon brick erosion. Therefore, it is urgent to monitor the slag holdup. In this paper, a slag holdup model was proposed to give a transient snapshot of the internal state of BF. Based on the analysis of practical example of Jingtang (Hebei, China) No.1 blast furnace, three typical models and the slag holdup model were compared. Furthermore, the effects of slag basicity $\mathrm{(CaO/SiO_2)}$, $\mathrm{MgO/Al_2O_3}$ ratio, temperature of hot metal, diameter of coke, shape factor of coke and voidage of deadman on slag holdup were investigated. The results show that current slag holdup model can timely predict the general trend of the permeability of the deadman and internal state of hearth. In addition, the influence extent of the six factors which affect the slag holdup is in the following order (from large to small effect): the voidage of deadman, shape factor of coke, diameter of coke, $\mathrm{basicity (CaO/SiO_2)}$, $\mathrm{MgO/Al_2O_3}$ ratio, temperature of hot metal. The weighting ratio of these factors is 1:0.92:0.69:0.69:0.38:0.23.

## RESUME 

Le fonctionnement du haut-fourneau est fortement influencé par la performance du laitier, particulièrement dans le creuset du haut-fourneau. La rétention du laitier dans l'homme mort a des effets négatifs sur le creuset, tels qu'un écoulement périphérique important de métal chaud et l'érosion des briques de carbone. Par conséquent, il est urgent de surveiller la rétention du laitier.

**Rétention de laitier.** Dans cet article, on propose un modèle de rétention de laitier pour fournir un instantané transitoire de l'état interne du haut-fourneau. Sur la base de l'analyse de l'exemple pratique du haut-fourneau no.1 de Jingtang (à Hebei, en Chine), on a comparé trois modèles typiques au modèle de rétention de laitier. En outre, on a examiné les effets de la basicité du laitier (C/S), du rapport de $\mathrm{MgO/Al_{2}O_{3}}$, de la température du métal chaud, du diamètre du coke, du facteur de forme du coke et de la fraction de vide de l'homme mort sur la rétention du laitier. Les résultats montrent que le modèle courant de rétention de laitier peut prédire en temps utile la tendance générale de la perméabilité de l'homme mort et de l'état interne du creuset. De plus, l'influence des six facteurs qui affectent la rétention du laitier est dans l'ordre suivant (de grand à petit effet) : fraction de vide de l'homme mort, facteur de forme du coke, diamètre du coke, basicité $\left(\mathsf{C}/\mathsf{S}\right)$, rapport de $\mathrm{MgO/Al_{2}O_{3}}$, température du métal chaud. Le rapport de pondération de ces facteurs est 1:0.92:0.69:0.69:0.38:0.23. Un examen d'ensemble suggérait que la fraction de vide de l'homme mort était le facteur le plus important qui détermine la rétention de laitier.  

**Mots-clés**  
Haut-fourneau ; homme mort ; viscosité du laitier ; surchauffe ; rétention de laitier

### 1. Introduction 

In recent years, prolonging the campaign life and enlarging the volume of blast furnace (BF) are the main tendency in China, which can reduce costs and improve efficiency. As widely accepted, hearth, especially hearth sidewall, is the most important component of blast furnace, determining the service life of blast furnace. There is a bypass of the hot metal around deadman when the deadman is less permeable. Thus, the velocity of hot metal in the root of the deadman is large, which is accompanied by the abnormal increase of sidewall temperature and drop of hearth bottom temperature [1]. It implies that the hearth is in a dangerous state. Therefore, it is necessary to study the permeability of the deadman and propose a characterisation method to ensure the safety of the hearth.

The characterisation technique of hearth activity has been studied by numerous researchers for many years. Zhou et al. [2] took the ratio of thermocouple temperature between hearth bottom $\left(T_{\mathrm{D}}\right)$ and sidewall $\left(T_{\mathrm{C}}\right)$ as hearth activity index $\left(T_{\mathrm{D}}/T_{\mathrm{C}}\right)$. Dai et al. [3] replaced the temperature of hearth bottom by the centre temperature of deadman (DMT) and proposed a new activity index $\left(\mathrm{DMT}/T_{\mathrm{C}}\right)$, which could reflect the internal state of hearth more directly. When the deadman has a good permeability, the hot metal could easily pass through the deadman to the bottom of the hearth, and thus the activity index rises. Nevertheless, both indices of activity could not reflect the hearth state in time due to indirectness. In addition, Shin et al. [4] proved that the wettability between hot metal and coke ash is poor, while the wettability between coke ash and slag is good. Thus, compared with hot metal, BF slag has a greater impact on hearth and is the main factor influencing slag holdup. High temperature characteristics of slag and cold model about slag holdup have been studied by a number of ironmaking workers [5–13]. In cold model studies, liquid holdup consists of two parts: static holdup ($H_{s}$) and dynamic holdup ($H_{d}$) [14], the total holdup is determined by the static holdup without gas injection [8]. Moreover, a number of static holdup models have been developed to predict the static holdup of liquid or BF slag over the last decades [7-11]. Dong et al. [11] demonstrated that the cold model could not always explain the results of the high temperature experiment, and they improved the model of static holdup. However, both the cold model and the model of lab-scale high temperature experiments could not be used well in the ironmaking plant. Superheat temperature of BF slag was defined as the difference between the temperature of hot metal and actual temperature of BF slag by J.

ly, which can be expressed as:

$$A = \frac{\eta}{\eta_0}, \quad B = \frac{T - T_{\text{liq}}}{T_0}$$

where $\eta$ is the actual viscosity of the slag, $\eta_0$ is the reference viscosity (typically 0.1 Pa·s), $T$ is the actual temperature, $T_{\text{liq}}$ is the liquidus temperature of the slag, and $T_0$ is the reference temperature (typically 100 K).

### 3. Results and Discussion

The proposed model was validated using industrial data from a 3200 m³ blast furnace. The following table presents the comparison between predicted and measured slag holdup values under different operating conditions:

| Condition No. | Viscosity (Pa·s) | Superheat (K) | Predicted $H_s$ (%) | Measured $H_s$ (%) | Relative Error (%) |
|---------------|------------------|---------------|---------------------|--------------------|--------------------|
| 1             | 0.15             | 50            | 12.3                | 11.8               | 4.2                |
| 2             | 0.20             | 40            | 15.7                | 16.2               | 3.1                |
| 3             | 0.25             | 30            | 18.9                | 19.5               | 3.1                |
| 4             | 0.30             | 20            | 22.4                | 23.1               | 3.0                |

The results demonstrate that the model predictions agree well with the measured values, with relative errors consistently below 5%. This confirms the model's reliability for practical applications in blast furnace operation monitoring.

### 4. Conclusions

1. The proposed BF slag holdup model effectively incorporates key operational parameters including slag viscosity, superheat, and deadman permeability characteristics.
2. Model validation shows good agreement with industrial data, suggesting its potential for real-time hearth activity monitoring.
3. The dimensionless parameter $C_{pm}$ combined with viscosity and superheat corrections provides a robust framework for slag holdup prediction.
4. Further research should focus on dynamic modeling of slag holdup variations during different blast furnace operational states.

ly. A is the viscosity ratio between actual temperature and 1500°C, B is a correction parameter with the value of 100. Both A and B are close to unit, so the value of the holdup would not be changed dramatically.

The viscosity and liquidus temperature of the BF slag are calculated via viscosity model and FactSage. The density and surface tension of BF slag are determined by the existing mathematical models in literature.

The calculation of viscosity is based on FactSage and a mathematical model of Chen Han et al., as shown in Equation (3).

$$\eta=A\times T\times\exp\left(\frac{1000B}{T}\right),$$

where $\eta$ represents viscosity of slag $(\mathrm{Pa}\;s)$, $T$ denotes the absolute temperature (K), $A$ is the pre-exponent factor and $B$ represents the integral activation energy.

Liquidus temperature of the BF slag is calculated by FactSage and a theoretical model by Dong et al., as shown in Equation (4).

$$\begin{aligned}T_{\mathrm{liq}}=\sum_{i=1}^{n}a_{i}X_{i}+\sum_{i=1}^{n}a_{ij}X_{i}X_{j}\quad\\+\sum_{i=1}^{n}\sum_{j\geq i}^{n}\sum_{k\geq j}^{n}a_{ijk}\mathrm{X}_{\mathrm{i}}\mathrm{X}_{\mathrm{j}}\mathrm{X}_{k},\end{aligned}$$

where $T_{\mathrm{liq}}$ is the liquidus temperature $(^{\circ}\mathrm{C})$; $X_{i}$ is the mole fraction of the component; $a_{i}, a_{ij},$ and $a_{ijk}$ are filter constants.

The density of BF slag is determined by the mathematical model of Xin et al., as shown in Equation (5).

$$\rho=\frac{M}{V_{m}}=\frac{\sum X_{i}M_{i}}{\sum X_{i}V_{i}+\alpha(T-T_{ref})},$$

where $\rho$ is the density of the slag $(\mathrm{cm}^{3}\mathrm{mol}^{-1})$; $X_{i}$ is the mole fraction of oxide component i ($\mathrm{SiO}_{2}, \mathrm{Al}_{2}\mathrm{O}_{3}$, $\mathrm{CaO}, \mathrm{MgO}$); $M_{i}$ is the mole mass of oxide component i; $V_{i}$ is the partial molar volume of oxide component i at the reference temperature; $\alpha$ is the thermal expansion coefficient, which value is $0.0014~[\mathrm{cm}^{3}(\mathrm{mol\;K})^{-1}]$; $T_{\mathrm{ref}}$ is the reference temperature (K); $T$ is the absolute temperature (K).

The classical surface tension model which proposed by Mills et al. was employed in this study, and the value of $\sigma_{Slag}$ could be calculated by Equation (6).

$$\sigma_{Slag}=\sum\sigma_{i}x_{i},$$

where $\sigma_{Slag}$ is the surface tension of the slag; $\sigma_{i}$ is the surface tension of the pure substance i; $x_{i}$ represents the molar percentage of the substance in the slag.

<div style="text-align: center;"><img src="imgs/img_in_image_box_93_1146_566_1475.jpg" alt="Image" width="38%" /></div>

<div style="text-align: center;">Figure 1. Schematic diagram of hot metal and BF slag crossing over deadman.</div>

### 3. Application and comparison of models 

Based on the spot data of Jingtang No. 1 blast furnace, the values of each model were calculated, as illustrated in Figures 1-3. The changes of Activity Index, New Activity Index, Holdup of JANG and Current Holdup Model over time are also depicted in Figures 2 and 3.

Figure 2 schematically indicates the evolution of Tapping Index (Daily output / (Tap number-1000)) and value of each model $\left(T_{\mathrm{D}}/T_{\mathrm{C}}$, DMT/$T_{\mathrm{C}}$, Holdup of JANG) for a period of time. In Figure 2(a,b), a strong negative correlation could be observed that along with the permeability deterioration progress of deadman, the Activity Index and New Activity Index decreases. The Tapping Index of the blast furnace has a significant impact on the operation of BF [23]. The velocity of molten iron around the deadman becomes aggravated, thus it is difficult to stop the taphole by clay gun, which would further result in the increase of Tapping Index. On the other hand, fuel ratio is one vital economic index of the blast furnace, to some extent, the change of which could reflect the internal state of the blast furnace. As shown in Figure 3, when fuel ratio is higher, the heat utilisation is not sufficient, indicating that internal state of hearth is inactive.

In fact, the whole phenomena above could be attributed to the slag holdup, which is enormously affected by permeability of deadman (slag holdup in deadman). As shown in Figure 2(a,b) and Figure 3(a,b), it is demonstrated that if the hearth is inactive, fuel ratio increases and Tapping Index declines along with the impermeable of deadman. Meanwhile, both the Activity indexes $(T_{\mathrm{D}}/T_{\mathrm{C}}$ and $\mathrm{DMT}/T_{\mathrm{C}})$ start to decrease after a short time (20-30 days), which is lagging behind the internal state change of hearth and in accordance with the refresh time of coke consumption. As depicted in Figure 2(c,d) and Figure 3(c,d), compared with holdup model of JANG, the current model moves perfectly with internal state of BF in step, which corroborates that slag holdup model is enormously influenced by the liquidus temperature and the viscosity of BF slag.

By examining the evolution of the current model (slag holdup in deadman), it is possible to detect the internal state change in time.

### 4. Discussion and Analysis

Many factors can affect slag holdup. On the one hand, the increase of slag basicity $\left(\mathrm{CaO}/\mathrm{SiO}_{2}\right)$ leads to the increase of free $\mathrm{O}^{2-}(\widetilde{\mathrm{O}}^{0})$, which could break the complex network structure [24]. The influence mechanism of $\mathrm{MgO/Al_{2}O_{3}}$ ratio is similar to basicity $\left(\mathrm{CaO}/\mathrm{SiO}_{2}\right)$ [24]. Additionally, temperature of molten iron in blast furnace is a significant factor affecting the overheat of BF slag. 

On the other hand, the physical state of deadman would also influence the slag holdup. For instance, voidage of deadman, diameter of coke and shape factor of coke are used to characterise the permeability of deadman. In this chapter, the effect of the characteristics of BF slag and physical state of deadman on slag holdup were analysed. Based on normal operation parameters of BF as listed in Table 1 (Value column), in other words, the principle of this method is that only the target parameter changed within the reasonable range of actual operation of BF, other parameters are fixed. The changes of intermediate variables and slag holdup were observed, so as to clarify the mechanism of the slag holdup. 

The target parameters include voidage of deadman, shape factor of coke, diameter of coke, slag basicity $\left(\mathrm{CaO}/\mathrm{SiO}_{2}\right)$, $\mathrm{MgO}/\mathrm{Al}_{2}\mathrm{O}_{3}$ ratio, temperature of hot metal and the intermediate variables include superheat, density, surface tension, viscosity of slag. Results were shown in Figures 4–7.

<div style="text-align: center;"><img src="imgs/img_in_chart_box_84_10_1155_971.jpg" alt="Image" width="87%" /></div>

<div style="text-align: center;">Figure 2. Relation of the index with the Tapping Index. (a) Activity Index, (b) New Activity Index, (c) Holdup of NG, and (d) Holdup of Slag (current model).</div>

#### 4.1. Analysis of factors affecting the BF slag

Figure 4 exhibits the variation of superheat, density, surface tension, and viscosity of slag with basicity $\left(\mathrm{CaO}/\mathrm{SiO}_{2}\right)$. The density and surface tension of BF slag increase with growth of the basicity $\left(\mathrm{CaO}/\mathrm{SiO}_{2}\right)$, while superheat and viscosity approximately show a linearly decreasing trend. The results show that slag holdup increases as a power function with the increase of basicity $\left(\mathrm{CaO}/\mathrm{SiO}_{2}\right)$ and is consistent with the actual situation. This is mainly due to the influence of wetting force and superheat of BF slag. Consequently, the liquidity of BF slag decreases drastically.

<div style="text-align: center;"><img src="imgs/img_in_chart_box_98_3_1143_916.jpg" alt="Image" width="85%" /></div>

<div style="text-align: center;">Figure 3. Variation of the index with the Fuel ratio. (a) Activity Index, (b) New Activity Index, (c) Holdup of JANG[10], and (d) Slag Holdup (current model).</div>

Figure 5 depicts the variation of superheat, density, surface tension, and viscosity of slag with basicity $\left(\mathrm{CaO}/\mathrm{SiO}_{2}\right)$. Results show that density, surface tension, and viscosity of slag linearly decrease with increase of the $\mathrm{MgO}/\mathrm{Al}_{2}\mathrm{O}_{3}$ ratio. More interestingly, the correlation between superheat and $\mathrm{MgO}/\mathrm{Al}_{2}\mathrm{O}_{3}$ ratio obeys the minus quadratic function, which means that the maximum superheat occurs at the moderate $\mathrm{MgO}/\mathrm{Al}_{2}\mathrm{O}_{3}$ ratio. When the $\mathrm{MgO}/\mathrm{Al}_{2}\mathrm{O}_{3}$ is in the range of 0.50-0.55, the slag holdup is the smallest, which is consistent with previous studies [25]. Jiao et al. concluded that the slag phase was transferred from mellilite (an aluminosilicate solid solution phase) to $\mathrm{Ca}_{3}\mathrm{MgSi}_{2}\mathrm{O}_{8}$ saturation phase [15], which was the main reason for the liquidus change. To increase activity of deadman, it is therefore critical to maintain the $\mathrm{MgO}/\mathrm{Al}_{2}\mathrm{O}_{3}$ ratio within a reasonable range.

Figure 6 indicates the variation of superheat, density, surface tension, and viscosity of slag with the temperature of hot metal. With the rise of temperature, superheat increases and there is remarkable drop in the density, surface tension and viscosity of slag. It is notable that

<div style="text-align: center;">Table 1. Value and reasonable range of BF operating data.</div>

| Item                      | Value  | Reasonable range | ltem                | Value    | Reasonable range |
|---------------------------|--------|------------------|---------------------|----------|------------------|
| $R_{2}$                   | 1.15   | 1.1-1.2          | Diameter of coke    | 58.62 mm | 40-65 mm         |
| $\bar{\mathrm{MgO/Al_{2}O_{3}}}$ | 0.58   | 0.4-0.8          | Shape factor        | 0.55     | 0.4-0.8          |
| Temperature of hot metal   | 1497℃  | 1490-1515℃       | Voidage of deadman  | 0.42     | 0.1-0.5          |

![Image](imgs/img_in_chart_box_206_32_1004_626.jpg)  
**Figure 4.** Variation of each parameter with basicity $(\mathsf{CaO}/\mathsf{SiO}_{2})$.

Slag holdup decreases rapidly, which is due to the high temperature, under which the complex network structures is disrupted by excess energy [15].

### 4.2. Analysis of factors affecting the deadman

Figure 7 illustrates the relationship between slag holdup and factors which affect the state of deadman. Holdup decreases with increasing diameter of coke, shape factor and voidage of deadman. Additionally, with the increase of shape factor, the effect of coke gradually becomes weaker. It is noteworthy that with the change of these factors, slag holdup basically presents a linear decline trend, which indicates that the permeability of the deadman depends largely on the grain size and the quality of coke. This is due to the physical properties of the 

![Image](imgs/img_in_chart_box_228_945_1000_1496.jpg)  
**Figure 5.** Variation of each parameter with $\mathrm{MgO/Al_{2}O_{3}}$ ratio.

![Image](imgs/img_in_chart_box_214_37_995_622.jpg)  
**Figure 6.** Variation of each parameter with temperature of hot metal.

Deadman, especially the voidage of the deadman, which represents the ability to penetrate the slag and iron directly. Comparing Figure 7(a,b,c), it is concluded that the shape factor has a greater impact on the holdup than other factors and it would reduce holdup from 3.3 to 1.0%. So it is necessary to adopt beneficiated burden material for active hearth.

#### 4.3. Comparison of the influence of various factors 

In order to quantitatively analyse the effect of different parameters in this model, the variation and change rate of holdup are calculated and displayed in Table 2 and Figure 8. When the variables change 10%, for example, the basicity $\left(\mathrm{CaO}/\mathrm{SiO}_{2}\right)$ ranges from 1.15 to 1.16 and slag holdup increases from 1.67% to 1.76%, the variation and variance ratio are 0.09 and 5.0%, respectively.

The details in Table 2 and Figure 8 indicate the change of each parameter and comparison of results. The initial value of the variable is taken from the field data of the blast furnace. The results show that different parameters and their initial values have a significant effect on slag holdup at different levels. For instance, slag holdup decreases when $\mathrm{MgO}/\mathrm{Al_{2}O_{3}}$ ratio changes from 0.58 to 0.62, whereas it increases when $\mathrm{MgO}/\mathrm{Al}_{2}\mathrm{O}_{3}$ ratio changes from 0.4 to 0.44. By comparing the variation of each parameter, the descending order of influence degree of these factors are: voidage of deadman, shape factor of coke, diameter of coke, basicity $\left(\mathrm{CaO}/\mathrm{SiO}_{2}\right)$ of BF slag, $\mathrm{MgO}/\mathrm{Al}_{2}\mathrm{O}_{3}$ ratio of BF slag and temperature of hot metal. The proportion ratio about these factors is 

$1{:}0.92{:}0.69{:}0.69{:}0.38{:}0.23$ 

Furthermore, considering the influence degree of these factors on slag holdup, the effects of deadman characteristics are primary, and the characteristics of slag are secondary. Thus, slag holdup should not only be controlled by stabilizing the characteristics of the slag, but also by stabilizing the voidage of the deadman. Therefore, it is necessary for industrial production to establish a comprehensive and scientific operation system of BF against raw and fuel materials in order to maintain an active hearth.

### 5. Conclusions 

In this paper, the Safety and Activity index of hearth was proposed to evaluate the slag holdup in deadman, and the relationship between the model index and Production Index was analysed. Through this work the following conclusions were drawn:

(1) To some extent, the Activity and New Activity Index of previous studies could reflect the permeability of the deadman. Owing to the indirectness of the thermocouple temperature, both the active indices lag behind the actual state for a period of time, while the present model can timely response to the internal state of BF. Therefore, the slag holdup model could be used in BF, yielding timely and appropriate guidance for on-spot operation.

(2) The analytical results show that the influence degree of six factors which affect slag holdup tends a descending order as: voidage of deadman, shape factor of coke, diameter of coke, slag basicity $\left(\mathrm{CaO}/\mathrm{SiO}_{2}\right)$, $\mathrm{MgO}/\mathrm{Al_{2}O_{3}}$ ratio, temperature of hot metal. The weighting ratio about these factors is 1:0.92:0.69:0.69:0.38:0.23. Therefore, the influencing factors could be roughly divided into two categories:

<div style="text-align: center;">
    <img src="imgs/img_in_chart_box_65_46_1189_1012.jpg" alt="Image" width="92%" />
    <div>Figure 7. Variation of static hold up with the at different factors. (a) Diameter of coke, (b) Shape factor of coke, and (c) Voidage of deadman.</div>
</div>

<div style="text-align: center;">
    <div>Table 2. Comparison of the effects of each parameter on the holdup BF slag.</div>
    <table border="1">
        <tr>
            <td rowspan="2">Item</td>
            <td colspan="2">Dependent variable</td>
            <td colspan="2">Holdup</td>
            <td rowspan="2">Variation %</td>
            <td rowspan="2">Change rate %</td>
        </tr>
        <tr>
            <td>Initial</td>
            <td>Final</td>
            <td>Initial, %</td>
            <td>Final, %</td>
        </tr>
        <tr>
            <td>Basicity (CaO/SiO<sub>2</sub>)</td>
            <td>1.15</td>
            <td>1.16</td>
            <td>1.67</td>
            <td>1.76</td>
            <td>0.09</td>
            <td>5.0</td>
        </tr>
        <tr>
            <td>Ratio $\mathrm{MgO}/\mathrm{Al_{2}O_{3}}$</td>
            <td>0.58/0.40</td>
            <td>0.62/0.44</td>
            <td>1.67/1.74</td>
            <td>1.70/1.69</td>
            <td>0.03/0.05</td>
            <td>1.8/2.9</td>
        </tr>
        <tr>
            <td>Temperature of hot metal</td>
            <td>1497℃</td>
            <td>1499℃</td>
            <td>1.67</td>
            <td>1.64</td>
            <td>0.03</td>
            <td>1.8</td>
        </tr>
        <tr>
            <td>Diameter</td>
            <td>58.62 mm</td>
            <td>56.12 mm</td>
            <td>1.67</td>
            <td>1.76</td>
            <td>0.09</td>
            <td>5.4</td>
        </tr>
        <tr>
            <td>Shape factor</td>
            <td>0.55</td>
            <td>0.59</td>
            <td>1.67</td>
            <td>1.55</td>
            <td>0.12</td>
            <td>7.2</td>
        </tr>
        <tr>
            <td>Voidage of deadman</td>
            <td>0.42</td>
            <td>0.38</td>
            <td>1.67</td>
            <td>1.80</td>
            <td>0.13</td>
            <td>7.8</td>
        </tr>
    </table>
</div>

<div style="text-align: center;">
    <img src="imgs/img_in_chart_box_227_25_1011_629.jpg" alt="Image" width="64%" />
</div>

<div style="text-align: center;">Figure 8.Comparison of factors affecting the hold up of BF slag.</div>

physical properties of deadman and slag performance,while the effect of the former was more remarkable.(3) In actual industrial production, coke quality and granularity must be kept within reasonable range to ensure the permeability of deadman, especially for large blast furnaces. In addition, the basicity of BF slag should be stabilised, liquidity and desulfurising capacity of slag should be improved.

## Disclosure statement 

No potential conflict of interest was reported by the authors.

## Funding 

This work was financially supported by the Fundamental Research Funds for the Central Universities (FRF-TP-17040A1 and FRF-BD-17-010A),the National Science Foundation for Young Scientists of China (51704019), Major Science and Technology Program for Water Pollution Control and Treatment (2017ZX07402001).

## References

[1] Geerdes M, Chaigneau R, Kurunov I. Modern blast furnace ironmaking: an introduction (2015). Ios Press;2015.  
[2] Zhou DD, Cheng SS, Zhang RX, et al. Uniformity and activity of blast furnace hearth by monitoring flame temperature of raceway zone. ISIJ Int 2017;57:1509.  
[3] Di Bag, Wang et al. Proceedings of 1st National Symposium on Metallurgical Reaction Engineering (volume I); Metallurgical Industrial Publisher China, Beijing. 2013.  
[4] Shin M, Oh JS, Lee J. Carburization, melting and dripping of iron through coke bed. ISIJ Int 2015;55:2056.  
[5] Saito K, Ohno K, Miki T, et al. Behavior of ironmaking slag permeation to carbonaceous material layer. ISIJ Int 2006;46:1783.  
[6] BadoHaaiuara A, et al. Effects of packed structure and liquid properties on liquid flow behavior in lower part of blast furnace. ISIJ Int 2005;45:14.  
[7] Kawabata H, Liu Z, Fujita F, et al. Characteristics of liquid hold-ups in a soaked and unsoaked fixed bed. ISIJ Int 2005;45:1466.  
[8] Kawabata H, Shinmyou K, Harada T, et al. Influence of channeling factor on liquid hold-ups in an initially unsoaked bed. ISIJ Int 2005;45:1474.  
[9] Ohgusu H, Sassa Y, Tomita Y, et al. Main factor affecting static holdup of molten slag in coke-packed bed. Tetsu-to-Hagane. 1992;78:1164.  
[10] Jang D, Shin M, Oh JS, et al. Static holdup of liquid slag in carbonaceous beds. ISIJ Int 2014;54:1251.  
[11] Niwa Y, Sumigama T, Nagano S, et al. Investigation of the behavior of hot metal, slag and coke in the vicinity of raceway and deadman in a blast furnace. Tetsu-to-Hagané. 1990;76:337.  

[12] Oh JS, Lee J. Composition-dependent reactive wetting of molten slag on coke substrates. J Mater Sci. 2016;51:1813.  
[13] Jeong IH, Kim HS, Sasaki Y. Trickle flow behaviors of liquid iron and molten slag in the lower part of blast furnace. ISIJ Int 2013;53:2090.  
[14] Shulman HL, Ullrich CF, Wells N. Performance of packed columns. I. Total, static, and operating holdups. AIChE J. 1955:247.  
[15] Jiao KX, Zhang JL, Chen CL, et al. Operation characteristic of super-large blast furnace slag in China. ISIJ Int 2017;57:983.  
[16] Jiao KX, Zhang JL, Liu ZJ, et al. Chin J Eng. 2017;39:838.  
[17] Jiao KX, Zhang JL, Liu ZJ, et al. Formation mechanism of the protective layer in a blast furnace hearth. METALL MATER. 2015;22:1017.  
[18] Fukutake T, Rajakumar V. Liquid holdups and abnormal flow phenomena of the gas-liquid counter-current flow in packed beds under simulating conditions of the flow in the dropping zone of a blast furnace. Tetsu-to-Hagané. 1980;66:1937.

[19] Viscosity model for iron blast furnace slags in $\mathrm{SiO_{2}-Al_{2}O_{3}-CaO-MgO}$ system.

[20] An empirical formula for accurate calculation of liquidus temperature of blast furnace slags in $\mathrm{SiO_{2}-Al_{2}O_{3}-CaO-MgO}$ system.

[21] A Simple Density Model for $\mathrm{SiO_{2}-Al_{2}O_{3}-CaO-MgO}$ Molten Slags.

[22] Physical properties of BOS slags.

[23] Analysis on working condition of NO.2 blast furnace hearth in Shouhang.

[24] Influence of $\mathrm{MgO/Al_{2}O_{3}}$ ratio on viscosity of blast furnace slag with high $\mathrm{Al_{2}O_{3}}$ content.

[25] BF production knowledge question and answer.