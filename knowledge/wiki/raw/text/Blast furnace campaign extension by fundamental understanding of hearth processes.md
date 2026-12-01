---
source_pdf: raw/papers/【2017】【Ironmaking & Steelmaking】Blast furnace campaign extension by fundamental understanding of hearth processes.pdf
extracted: 2026-10-25
extractor: read_file (built-in PDF extraction)
page_count: "[未明确识别，原文页码标注为 VOL 44 NO 281 起始]"
---

# 未识别/未提取内容清单

以下内容在 PDF 中存在但当前提取工具未能完整识别，仅保留图注或描述文字：

## 图像（仅保留图注）
- Figure 1: Wear profile and salamander of TSE IJmuiden BF6 in 2006 (a) and Stahlwerke Bremen BF2 (b)
- Figure 2: Relationship between the BF hearth diameter and the furnace working volume (WV)
- Figure 3: Relationship between the BF hearth diameter and the hearth volume
- Figure 4: Sump depth in the hearths. (a) development of sump depth, (b) dead man status of TSE hearths
- Figure 5: Standard CFD model of a TSE hearth – flow lines indicating the flow pattern and velocity distribution
- Figure 6: Cross-section of the 3D CFD model of a TSE hearth – effect of buoyancy on the temperature distribution
- Figure 7: Results of DEM-CFD analysis for a generic hearth with the bath depth of 2 m
- Figure 8: Results of FEM model predicting the dead man position in TSE BF for the bath height of 2 m
- Figure 9: Normalised results of the dead man force balance analysis
- Figure 10: Example of DCI analysis for one of the TSE furnaces
- Figure 11: Visualisation of temperature distribution in the hearth lining

## 表格
- 文中提到多个表格（如 hearth design data、force balance results），但提取文本中未保留表格结构

## 公式
- 文中提到 Ergun 公式、力平衡方程等，但提取文本中未保留完整数学表达式

---

# Blast furnace campaign extension by fundamental understanding of hearth processes

K. Andreev, G. Louwerse, T. Peeters and J. van der Stel

Research and Development, Tata Steel, P.O. BOX 10.000, 1970CA, IJmuiden, The Netherlands
CoE Refractories, Tata Steel, P.O. BOX 10.000, 1970CA, IJmuiden, The Netherlands
Corresponding author, email jan.van-der-stel@tatasteel.com

DOI 10.1080/03019233.2016.1154716 Ironmaking and Steelmaking VOL 44 NO 281

Received 8 January 2016; accepted 9 February 2016

Keywords: Blast furnace hearth, Hearth monitoring, Hearth lining wear, Hearth modelling, DEM, CFD, FEM

## Abstract

In blast furnace ironmaking hearth performance has a critical effect on the efficiency of the operations and the campaign duration. In this paper the relationship between hearth lining design and lining wear is analysed, based on plant data and research activities of Tata Steel Europe that is supported by information published elsewhere. Tools to model, monitor and visualise the hearth processes are discussed.

Current hearth management practices are illustrated. It is noted that the varying process conditions make current campaigns less predictable than previous ones. The hearth lining design rules developed decades ago seem to be in need of revision.

## Introduction

The lower part of the blast furnace evolved the last 40 years. The factors that promoted this evolution were development of carbonaceous blocks to line the shell of the furnaces and the wear observations at the end of campaign. Carbonaceous blocks of high conductivity were designed to create a self insulating skull on the lining hot face. The small furnaces of the past were designed with their taphole just above the bottom of the furnace. During the campaign the wear of refractories eroded the furnace bottom creating the sump of molten metal and slag below the taphole. Modern design with a designed sump depth under the taphole was to introduce stability of the furnace wear line. In the 1970s excavations of chilled furnaces demonstrated the presence of a packed bed of coke particles filling the volume of the hearth. This was called the dead man. Soon it was realised that by varying the dimensions of the hearth including the sump depth one can influence the permeability of the dead man. The hearths with deep sump were predicted to have a floating dead man and more loose coke packing. A deep hearth with carbonaceous lining was expected to have little or no wear. However, until today cases of 'endless' hearth campaigns are quite rare.

In modern day ironmaking the hearth wear is important for furnace productivity and the furnace campaign life. In the past 15 years no less than 10 European research projects and many research papers addressed different aspects of the hearth performance. Different tools, including process measurements, laboratory experiments and analytical modelling have been utilised. Hearth design, lining materials and the thermal and chemical loads of hot metal (HM) are universally accepted factors of influence in the lining wear. The effects of the bath are influenced by the liquid flow fields, dead man permeability and reactivity, production rates, tapping logistics, hearth design, etc. Most of these factors are interrelated however the majority of the research projects addressed only certain aspects of the process and no unified knowledge system exists.

Despite significant advantages in understanding some areas of the hearth bath process, there are still white spots characterised by contradictory evidence. For example some research indicates the presence of a less porous dead man structure underneath the tuyeres. Other work shows the opposite trend of a denser structure in the centre and more loose packing under the tuyeres.

This work presents a discussion on the challenges for the control of the HM in the blast furnace hearth and understanding its role in the hearth lining wear. The discussion is made from the point of view of the furnace operator who is concerned with the whole spectrum of hearth related issues. The paper addresses the following:
- the design of the hearth and correlation with resulting wear;
- models and analytical algorithms to investigate bath conditions;
- available hearth monitoring tools and visualisation techniques, their practical performance and possible future developments;
- existing guidelines for process control

The discussion is based on the evidence from practice and from research activities of Tata Steel Europe (TSE). TSE data are supported by the evidence published elsewhere.

## The hearth design and its wear

The two most fundamental questions of the hearth design are the selection of the hearth bath geometry and the set up of refractory lining. Typically, the lining of a modern hearth is built as a combination of carbonaceous materials of high conductivity and oxide bricks of high erosion resistance. The carbonaceous parts of the lining have high cooling capacity and are expected to 'freeze' the HM on their hot face creating the layer of protective skull. If the skull is absent unsaturated HM may consume the carbon of the blocks causing wear. The layers of oxidic bricks have high degree of resistance to the metal and slag. In their insulating function the oxidic bricks are, in a way, similar to the skull.

The majority of the current hearth designs, including those used by TSE, feature carbonaceous courses in the bottom and wall with one or several oxidic courses in the bottom. The oxidic courses are to compensate for the limited cooling capacity in the bottom. The utilisation of the oxidic bricks on the hot face of the carbonaceous wall bricks (ceramic cup design) is designed to extend the campaign life of the hearth built with carbonaceous walls. As a rule newly designed hearths aim for the campaign life of 15 years. Several Japanese furnaces achieved a campaign life of more than 25 years, e.g. Sumitomo Wakayama BF4 operated for 27 years. Outside Japan, BF4 of TSE Port Talbot had a campaign life of 20 years. BF6 of TSE IJmuiden had a life of 17 years. Queen Victoria of TSE Scunthorpe had the campaign duration of 17 years with some intermediate repairs. These campaign durations must be the result of careful construction and design but also of monitoring and continuous diagnosis. However the current campaigns of the furnaces at the mentioned sites show signs of premature hearth wear.

In practice, neither oxidic nor carbonaceous courses can offer limitless protection. Despite their erosion resistance the oxidic courses may disintegrate due to degradation of joints between the bricks, mechanical failure and loss of structural stability. The main reasons for the wear of carbonaceous courses are related either to the reduced cooling capacity of the lining or to the increased heat supply from the bath. The former occurs due to the loss of thermal contact (cracking) in the path of cooling. Recent investigations at TSE demonstrated that the main mechanisms of the thermal contact loss in the lining include:
- opening of joints in the lining occurring as the result of thermo-mechanical processes; e.g. inhomogeneous expansion of different elements of the structure;
- gas tracking and resulting deposition of the Boudouard carbon;
- material infiltration by the HM and cracking.

These mechanisms can develop individually and as a sequence. The productivity and tapping practices are also important for the lining wear. At TSE the hearth wear in the blast furnace campaigns started in the end of 80s and the beginning of 90s of the last century and wear was affecting by either both the walls and the bottom or was concentrated in the bottom. Bottom wear occurred despite the presence of the ceramic course and the designed sump. In current campaigns of furnaces of higher productivity the wear is mainly concentrated in the hearth walls. This is seen as an alarming development as the hearth wall wear can sometimes result in early break-outs, as shown by e.g. Stahlwerke Bremen BF2.

It would be attractive to establish the relationship between the hearth lining wear patterns, the process parameters and the geometry of the hearth bath. Judging the available hearth design data, there seems to be no fixed design rule for the volume of the BF hearth. This may depend on the number of tapholes, productivity, slag volume, etc. If the hearth volume is compared with the working volume (WV), large differences are seen between the designed furnaces in the EU. The hearth volumes below tapholes range between 1 and 15% of WV, most between 5 and 10%. Above the taphole most furnaces are built with a hearth volume of 10–20% of WV.

Increased hearth diameters result in increased hearth volumes, but not geometrical. The hearth volumes are not increased with the third power of the diameter but only with 2.5–2.7. This implies that the sump depth is increased with a power of 0.7 relative to the hearth diameter. The hearth height above the taphole increases with a power 0.5 relative to the hearth diameter.

The relationship between the sump depth, hearth diameter and the dead man position was outlined in 1985 by Vogelpoth et al. Hearths represented by the points below the Vogelpoth line are said to have the sitting dead man. Judging by the data, most of the hearths in 80's had a sitting dead man. The trend since then was for deeper sumps, which should mean more hearths with floating dead man. However, apart from the hearth geometry, the process parameters such as the pressure drop in the cohesive zone and the weight of the burden have an effect on the force balance in the dead man.

In blast furnaces of Tata Steel IJmuiden in the period between 1985 and 2013 the production rates have increased some 50% and coke rates shrunk by some 40%. E.g. for BF6 of TSE IJmuiden in 1985 the respective numbers were 5000 tHM day−1 and 450 kg tHM−1. It is obvious that careful calculation needs to be performed for every individual furnace to determine whether the planned sump depth is sufficient for expected operational regimes.

## Analysis of the hearth bath condition

The major parameters determining the effects of the bath on the wear of the hearth lining are the flow patterns of the slag and HM, their temperature and chemical composition. These parameters are determined by numerous factors that often have interrelated effects. Monitoring of the hearth bath status and anticipating wear incidents is difficult due to the multitude of factors of influence, large size of the hearth and harsh process conditions. Therefore the hearth bath analysis has, so far, been predominantly based on analytical algorithms using indirect monitoring data and computer modelling.

### Computer models

Computer models are able to interrelate numerous parameters and factors of influence. The most common types of hearth computer models are based on computational fluid dynamics (CFD) algorithms. Calculations of flow and temperature fields in the bath and the lining are performed. The fluid flow processes occurring in the hearth are complex. They feature changing bath height, flow of two liquids (liquid melt and slag) through porous medium, gas flow, chemical reactions, solidification, fluid-structure interactions and heat transfer. All CFD models reported in the literature feature some simplifications. In most cases steady state analysis for fixed bath geometry is performed. Constant inflow of HM is defined on the top surface of the modelled bath. The pressure sink defined at the taphole results in constant out flow of the metal. Such models do not predict the transient effects of the flow. They are, in general, sufficient to analyse the processes in the lower hearth, but obviously they are not able to predict the actual bath height and the changing profile of the liquid caused by the suction effects of the taphole.

It is almost standard, that the effects of solid coke particles (i.e. the bed resistance to the flow) are accounted for by implicitly defining the porosity of the dead man. This approach involves certain assumptions regarding the shape, position of the dead man and the porosity distribution within the dead man. Also, one should keep in mind that the mathematical formulation used in the implicit modelling of the bed of solid particles was developed and validated for the fluid flow at isotherm process, water through sand to be precise. To authors' best knowledge no validation of Ergun formulations are available for the flow of HM in the BF hearth.

The intensity of the HM buoyancy depends on the value of the thermal expansion coefficient defined in the model. If the buoyancy is neglected the flow of the metal in the hearth affects almost the whole hearth volume. However the real HM has a thermal expansion coefficient of some 1 × 10−4 per 1°K. Calculations with realistic buoyancy properties predict the segregation of the metal in the hearth due to thermal stratification. The colder metal with longer dwell time is heavier and settles near the bottom. It is due to this settling effect that a skull can form at the bottom. Fresh HM has a lower density and moves towards the taphole in the upper part of the hearth.

The coupling of CFD with the discrete element method (DEM) is capable to overcome the shortcoming of implicit porosity modeling. At Tata Steel the coupled CFD-DEM approach was used to analyse the effects of the distribution of forces acting on top of the dead man on the shape and porosity distribution within the dead man. The analysis demonstrated the development of the low porosity zone in the centre of the hearth. At the wall the packing is looser which results in transport of particles from the centre towards the walls.

A finite element method (FEM) has been used to analyse the shape of the dead man. Using the geometry of a real furnace of TSE the effect of the liquid height on the shape of the dead man bottom is shown. The vertical forces of the burden are higher in the centre than at the wall of the hearth. This results in sitting dead man in the centre and floating dead man at the wall. Increasing of the liquid height increases first the gap between the coke and the bottom. At certain liquid height floating is observed also in the centre.

### Analytical algorithms

A number of analytical algorithms have been developed to follow changes in the hearth bath and the dead man. Contrary to the CFD models these algorithms do not calculate 3D property distribution fields but describe the hearth by one or several macro parameters. These may e.g. be the status of the dead man (sitting/floating), hearth volume due to erosion, overall resistance of the dead man to the metal flow.

**Dead man force balance:** A relatively simple algorithm has been developed at Tata Steel to determine the status of the dead man. The algorithm is based on a linear force balance calculation. The balance is built on the assumption that the cohesive zone acts as a membrane transferring the forces from the upper part of the furnace into the dead man. The following forces are used in the balance: dead man gravity force, the Archimedes force of the hearth liquid (including HM and slag), the gravity force of the descending burden, the friction force between the furnace walls and the burden, the force due to the vertical gas pressure drop. In case when the resulting force is directed downwards the dead man is sitting. An upward resulting force signals a floating dead man.

The most significant factors seem to be the HM level in the hearth and the gas pressure drop. Higher bath height and a higher pressure drop promote a floating dead man. The former factor is related to the sump depth and the tapping logistics. The latter factor is related to the production rate. Also, when the hot blast is switched off the pressure drop falls and the dead man will sit on the bottom. Another factor related to the historical process changes is the coke rate in the burden. Less coke in the burden (higher burden density) causing higher gravity forces which favours a sitting dead man. The historical change of coke rate by some 40% [kg tHM−1], discussed above, corresponds to the change of some 25% [m³ coke/(m³ coke + m³ burden)] of coke rate in the burden. Such a change in a furnace with floating dead man is able to change the resulting force by some 100–130%, thus changing the dead man status from floating to sitting.

No general consensus seems to exist on what dead man condition is preferable to reduce the wear. The increase of the sump depth is expected to bring the dead man to a floating state. This, by redistribution of the flow patterns, will result in lower wall temperatures and higher thermal loads on the bottom. With a floating dead man, a further increase of the sump depth may reduce the flow velocity at the bottom, which may lead to bottom temperature reduction and formation of a solid skull. It is also important to note that a sitting dead man does not guarantee the absence of bottom wear. Old design hearths used to have tapholes just above the bottom level and were expected to have a stable sitting dead man. Nevertheless these designs were prone to extreme bottom wear.

**Deadman Cleanliness Index (DCI):** The DCI is based on comparing the amount of carbon in the tapped HM to the saturated concentrations for the given melt temperature and composition. With a clean dead man the permeability is high and HM takes a relatively short time to get through the dead man and to the taphole. When the dead man is clean the contact time between coke and the HM is short and the HM has no time to become fully saturated with carbon. When the dead man permeability is reduced by the accumulation of fine carbon particles or char, the HM takes a longer time to pass through the dead man and to saturate with carbon.

A DCI analysis has been performed for about 2 years for one of the Tata Steel BF's in IJmuiden. Several interesting periods have been discovered:
- Starting the analysis in August 2010, the delta C trend is decreasing with increasing bottom and decreasing wall temperatures. In this period the dead man is expected to be gradually getting dirty and lifting.
- In September–December 2011, there is a period of relatively constant delta C values with constant bottom and wall temperatures as well. This can mean that the dead man is dirty and floating.
- In February 2012 there is a steep increase of the delta C values with both decreasing bottom and wall temperatures. The hypothesis is that the dead man is cleaning and sinking.
- The last remarkable period started half of March 2012 with decreasing delta C values with constant bottom temperatures and increasing wall temperatures. The dead man is most likely dirtying and still sitting, with more hot metal flow in the wall area.

## Hearth monitoring

In an ideal case the monitoring data for the hearth lining and liquid should include the height of the metal and slag, their chemical composition, temperature and flow patterns. To monitor the dead man, its position and porosity distribution is necessary. For the refractory lining one needs to know the wear profile, the temperature distribution and the data on the cooling capacity of the lining.

The classical approach to monitor the temperature distribution in the hearth lining is by using a grid of thermocouples. However, thermocouples register temperatures at a limited amount of fixed points. This presents challenges of two sorts. First, judging the state of the lining is more efficient when temperatures are visualised on the 3D hearth geometry. Second, the grid of the thermocouples may not be fine enough for timely detection of localised events of the lining deterioration.

In recent years several techniques have been developed to obtain information over the hearth lining that is not bound to the fixed points of thermocouple locations:
- **Glass fibre** has been tried to monitor the temperature. The fibre network installed in the lining measures the temperature over its whole length. The robustness of this system still needs to be proved.
- **Muon tomography** has been successfully tried to measure the hot face wear profile. The technology is based on the registration of the flux of muon particles passing through the blast furnace. The muons are naturally present in the atmosphere and are non-radioactive.
- **Impact Echo technique** aims at monitoring of the wear and condition of the lining. Its principle is based on the creation of a broad spectrum of pressure waves that travel through the shell and refractories and are reflected (echoed) at interfaces.
- **EMF (electromotive force)** measurement on the furnace shell for determination of liquid levels. Tata Steel in Europe has operational EMF sensors at almost all their blast furnaces.
- **Gas flow resistance** measurement through a special lance inserted through the taphole.

The visualisation of the hearth thermocouple data can be realised by using mathematical interpolation algorithms. At TSE the visualisation has been done using the algorithm proposed by Voronoi. The interpolation is based on a triangulation scheme suitable to handle an irregular mesh of thermocouples. The analysis produces hourly and minute-based images of the hearth temperature distribution.

Another approach to visualisation is to use an on-line FEM wear model. A FEM model is able to produce a full 3D picture including the wear line. In contrast to purely mathematical algorithms the approach utilising FEM models accounts for physical properties of the lining, including changing heat conductivity and possible increased fluxes in the corners.

## Hearth management philosophies

With or without visualisation the thermocouple readings remain the main indicator of the hearth condition and are extensively used for the hearth management. In TSE every site has a set of alarm temperature values that is used to judge the hearth status. For the wall the alarm values are dependant on the depth of the specific thermocouple and are related to whether the extrapolated hot face temperature approaches 1150°C. The critical temperature on the hot face indicates the loss of skull.

The control measures include the coke and production rates and closure of critical tuyeres. The intensity of the measure is correlated with the values of the critical temperature.

There are also a set of measures that concern re-distribution of the liquid flow fields. Such measures include e.g. increasing the taphole length or changing the taphole logistics. As direct measurement of the flow patterns is impossible and as these measures are undertaken in combination with other measures, their efficiency has not been quantified yet. The same concerns the injection of TiO2 containing minerals to promote the skull formation.

Special field of the hearth management is the maintenance of the hearth lining. The most common of the maintenance operations is the grouting of the joint between the shell and the lining. There can be numerous mechanism of the joint opening. These can include inhomogeneous expansion fields of the refractory lining or the plastic deformations sustained by the shell due e.g. to the frozen bath expansion during a re-blow. Any split between the shell and the lining can significantly reduce the cooling capacity of the wall and result in wear. The open joints also provide the routes for gas tracking that promotes the reaction of CO-disintegration and distraction of the lining.

The success of the grouting campaign is known to be determined by several parameters:
1. The knowledge of the location of the de-coupled area is essential.
2. The time of grouting. The on-blast grouting should be seen as preferred over the off-blast grouting. However the former is definitely a more hazardous operation.
3. The selection of the grouting material and the grouting pressure. Too high pressure can cause the lining movement and further joint opening. Too low pressure may not be enough to fill the thin and tortuous space of the open joint.

## Conclusions

In the paper it has been noted that the BF hearth processes and its wear is a relatively young field of research. Its importance grows with ever intensifying demands on blast furnace efficiency and productivity. The BF hearth research is a multi-scale (microscopy to global force balance) and multi-disciplinary activity. Its main challenges are the limited capability to monitor the hearth processes and variability of the process conditions.

The process settings varies in time at one site, e.g. changing coke rate in the burden, and between different blast furnaces, e.g. hearth designs at different sites. The variability of the process should be held responsible for the fact that in recent time one observes the changing pattern of the hearth wear. The wear patterns become less predictable. The hearth lining design rules developed decades ago need to be revised.

Such revision could be conducted using computer models, as they allow analysing combined effects of different factors of influence. To maximise the potential of computer analysis one should expect CFD models to represent accurately the processes of buoyancy, skull formation, carbon pick-up and the dead man effects on the flow. The latter should be achieved by wider utilisation of the DEM-CFD approach.

The widely accepted theory that sitting dead man of low porosity results in the elephant foot wear may be put under question regarding strong bottom erosion in the hearths of small sump depth.

Many new techniques and analytical algorithms have been developed for monitoring the hearth processes. However, in most of the cases the development of such algorithms has been done using the data of one site. An effort should be made to validate the universality of the methods.

## References

[1] Y. Shinohara: 'Refractories handbook', Vol. 142; 1998, Tokyo, Japanese Association of Refractories.
[2] K. Muelheims, R. Fusenig and W. D. N. Pritchard: 'Wear of blast furnace hearth', RFCS Report EUR 20109, Publications Office of the European Union, Luxemburg, 2002.
[3] K. Kanbara, T. Hagiwara, A. Shigemi, S. Kondo, Y. Kanayama, K. Wakabayashi and N. Hiramoto: 'Dissection of blast furnaces and their inside state (Report on the dissection of blast furnaces-1)', Tetsu-to-Hagané, 1976, 62, (5), 535–546 (in Japanese).
[4] K. Kojima, H. Nakama, S. Ida, T. Nisi and T. Yamaguchi: 'Change of coke properties in blast furnace (Report on the dissection of blast furnaces-4)', Tetsu-to-Hagane, 1976, 62, (5), 570–579 (in Japanese).
[5] H. B. Vogelpoth, G. Still and M. Peters: 'Estimations concerning the flow behaviour of hot metal in the blast furnace', Stahl und Eisen, 1985, 105, (8), 451–547.
[6] S.N.Silva,F.Vernilli,S.M.Justus,O.R.Marques,A.Mazine,J.B. Baldo, E. Longo and J. A. Varela: 'Wear mechanism for blast furnace hearth refractory lining', Ironmak. Steelmak., 2005, 32, (6), 459–467.
[7] H. B. Luengen, M. Schulte and M. Voss: 'Investigations on blast furnace wear phenomena especially in the hearth', RFCS Report EUR 19347, Publications Office of the European Union, Luxemburg, 2000.
[8] G. Louwerse and J. van der Stel: 'Blast furnace sustained tapping practice', RFCS Report RFSR-CT-2012-00001, Publications Office of the European Union, Luxemburg, 2015.
[9] M. O. Hattink, J. van der Stel and B. Lecacheux: 'Determination of factors influencing the deadman position and evaluation of its impact on blast furnace lifetime', RFCS Report EUR24976 EN, Publications Office of the European Union, Luxemburg, 2011.
[10] S. A. Zaïmi, J. B. Guillot and H. Biausser: 'A solid flow model for blast furnace based on hypo-plasticity theory', Ironmak. Steelmak., 2003, 30, (6), 475–482.
[11] O. Havelange, G. Danloy and M. J. Venturini: 'Determination of the coke bed voidage in the blast furnace hearth', RFCS Report EUR 20942 EN, Publications Office of the European Union, Luxemburg, 2004.
[12] R. McNally, F. Roulet, D. Kuster, J. Schoennahl and D. Lucke: 'Advances and advantages with ceramic cup technology', Proc. ALAFAR, Mexico, 2000.
[13] J. Brulin, A. Rekik, E. Blond, A. Gasser, R. McNally, F. Roulet and M. Micollier: 'Latest evolution in blast furnace hearth thermo-mechanical stress modelling', Proc. METEC 2011, ECIC 2011, Duesseldorf, Germany, 2011, CD-Rom.
[14] K. Kawaoka, K. Anan, A. Tsuda, K. Kakiuchi, Y. Matsuoka, H. Takeshita, K. Nishioka and H. Takasaki: 'Latest BF relining technology at nippon steel', Nippon Steel Tech. Rep., 2006, 94, 127–132.
[15] T. M. Janssen, L. C. G. M. Bol, J. V. Ikelen and D. Veel: 'Intermediate hearth repair IJmuiden No. 7 blast furnace', Proc. METEC 2011, ECIC 2011, Duesseldorf, Germany, 2011, CD-Rom.
[16] Data Bank on European Blast Furnaces of Verein Deutscher Eisenhüttenleute (VDEH), Duesseldorf, Germany.
[17] B. Y. Guo, D. Maldonado, P. Zulli and A. B. Yu: 'CFD modelling of liquid metal flow and heat transfer in blast furnace hearth', ISIJ Int., 2008, 48, (12), 1676–1685.
[18] Y. Kaymak, J. Adam and T. Hauck: 'Improvement of hearth drainage efficiency and refractory life for high BF productivity and a well-adjusted reductant injection rate at varying coke quality (hearth efficiency)', RFCS Report EUR25121 EN, Publications Office of the European Union, Luxemburg, 2012.
[19] A. Shinotake, H. Ootsuka, M. Ichida and Y. Kurita: 'Floating/sinking of deadman and liquid flow behaviour in blast furnace hearth', Nippon Steel Tech. Rep., 2006, 94, 115.
[20] S. Ergun: 'Fluid flow through packed columns', Chem. Eng. Prog., 1952, 48, (2), 89–94.
[21] Y. Zhao, D. Fu, L. W. Lherbier, Y. Chen, C. Q. Zhou and J. G. Gridney: 'Investigation of skull formation in a blast furnace hearth', Steel Res. Int.(5), 891, 2013, 85, –901.
[22] J. R. Post, T. Peeters, Y. Yang and M. Reuter: 'Hot metal flow in the blast furnace hearth: thermal and carbon dissolution effects on buoyancy, flow and refractory wear', Proc. International conference on CFD in the Minerals and Process Industriies., Melbourne, Australia, 2003, CSIRO, CD-ROM.
[23] J. R. Post, D. Togarelli, J. van der Stel, Y. Yang and M. A. Reuter: 'Hot metal flow in the hearth of a blast furnace: influence of dynamic changes dead man porosity due to coke dissolution and coke size changes', Proc. 5th European coke and ironmaking congress – 5th ECIC, Stockholm, Sweden, 2005, Swedish Steel Producer's Association, 1–16.
[24] P. A. Cundall and O. D. L. Strack: 'A discrete numerical model for granular assemblies', Geotechnique, 1979, 29, (1), 47–65.
[25] T. Nouchi, M. Sato and K. Takeda: 'Process analysis for blast furnaces by the discrete element method', JFE Tech. Rep., 2009, 13, 28–33.
[26] D. Gruber, K. Andreev and H. Harmuth: 'FEM simulation of the thermo-mechanical behaviour of refractory lining of the blast furnace', J. Mater. Process. Technol., 2004, 155–156, 1539–1543.
[27] M. Bentes, A. de Mello, F. Franklin, R. J. V. Laar, R. G. V. Oudenallen, V. W. B. V. Straaten and K. Andreev: 'Expansion phenomena in blast furnace hearths after blow-in – study on creep behaviour of carbonaceous materials', Revue de Métallurgie, 2008, 105, (03), 109–114.
[28] R. J. Nightingale and F. W. B. U. Tanzil: 'A novel approach in the estimation of blast furnace hearth voidage', Iron Steelmaker, 1997, 2,35–37.
[29] R. J. Nightingale, F. W. B. U. Tanzil, A. J. G. Beck and K. Price: 'Blast furnace hearth condition monitoring and taphole managing techniques', Proc. 4th European Coke and Ironmaking Congr., Paris, France, 2000, 604–609.
[30] J. Brännbacka, J. Torrkulla and H. Saxén: 'Simple simulation model of blast furnace hearth', Ironmak. Steelmak., 2005, 32, (6), 479–486.
[31] J. Torrkulla, J. Brännbacka, H. Saxén and M. Waller: 'Indicators of the internal state of the blast furnace hearth', ISIJ Int., 2002, 42, (5), 504–511.
[32] K. Nagamine, H. Tanaka, S. Nagamura, H. Ishida, M. Hoshimoto, A. Shinotake, M. Naito and A. Hatanaka: 'Probing the inner structure of the blast furnace by cosmic ray muon radiography', Proc. Jpn. Acad. Ser. B, 2005, 81, 257–260.
[33] J. Sauerwald, A. Franzen, A. Fischer, T. Buhles and J. Janz: 'Investigation of the coke network and cohesive zone by muon tomography', Stahl und Eisen, 2014, 134, (3), 29–38.
[34] M. J. Sansalone and W. B. Streett: 'Impact-Echo: nondestructive evaluation of concrete and masonry'; 1997, Ithaca, NY, Cayuga Press.
[35] A. Sadri: 'Non-destructive determination of refractory and build-up thickness in operating furnaces using an acousto ultrasonic reflection technique', Proc. 44th Annual Conference of Metallurgists of CIM, Calgary, Canada, 2005.
[36] F. Aurenhammer: 'Voronoi diagrams – a survey of a fundamental geometric data structure', ACM Comput. Surv., 1991, 23, (3), 345–405.
[37] A. Poos: 'Measurement techniques in blast furnace ironmaking and their benefits for industrial practice', ECSC Report, Publications Office of the European Union, Luxemburg, 1998.
[38] K. Spaleck, M. Schoeman, W. Seegers, J. Bobek, W. Carter and P. Chaubal: 'Practices and design for extending the hearth life in the Mittal Steel company blast furnaces', Proc. Southern African Pyrometallurgy, Johannesburg, South Africa, 2006, CD-ROM.
[39] W. Hartig, D. Amirzadeh-Asl and D. Fünders: 'Campaign life extension at Rogesa blast furnaces by coinjection of PCI and titanium dioxide', Proc. 6th International Congress on the Science and Technology of Ironmaking, Rio de Janeiro, Brazil, 2012, CD-ROM.
[40] J. C. Dierich, W. Bauer, D. Amirzadeh-Asl and D. Fünders: 'Eigenschaften synthetischer titanhaltiger Materialien zur Verschleißminderung in Hochöfen', Stahl und Eisen, 1999, 119, 85–90 (in German).
[41] F. Zhang: 'Design and operation control for long campaign life of blast furnaces', Int. J. Iron Steel Res., 2013, 20, (9), 53–60.
