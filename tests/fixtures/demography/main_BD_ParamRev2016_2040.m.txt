%% Parametros Fijos - 2016 a 2040
% SBS: 10/09/2026
% Para simplificar la simulación

% pf = 21 param → Paramentros de mujeres
% pm =  6 param → Paramentros de hombres
% pV =  1 param → Paramentros de la vacuna
% p  =  1 param → Paramentros generales 

% ¿Normalizar? - No.
%      Tipo                      → Parametros        → Unidades
% tasa (parametro de transision) → gamma_z, rL, rH,  → año^{-1} 
%                                → omega_z,O_z       → 
% ↑ Al multiplicar una tasa por el comatimento correpondiente se escala

% Proporciones                   → eV                → Adimencional  

                                                                                                             
% ¿Normalizar? - Si.
%      Tipo      → Parametros → Unidades
% Flujo directo  → A_z        → Personas/año^{-1} 
%                → N0_z       → Escala (1e5, 1 u otro)


%          


% Matlab R2024b

close all
clear
clc

%% ========================== FIJOS ========================== %

% === Escalas poblacionales === %

escala100milH = 1e5;  % 100,000 habitantes.
escalaSim     = 1;    % Población normalizada para la simulación.

% === Población inicial ===  %
% → ¿Normalizar? - Si.
% → Presentación:
%   N0z_100mil = 100,000 habitantes.
% → Simulación:
%   N0z = 1 (población normalizada).

% Mujeres
pf.N0F_100mil = escala100milH;                 % 100,000 mujeres.
pf.N0F        = pf.N0F_100mil / escala100milH; % Normalizado.

% Hombres
pm.N0M_100mil = escala100milH;                 % 100,000 hombres.
pm.N0M        = pm.N0M_100mil / escala100milH; % Normalizado.

% === Sobre la vacuna 2vHPV === %
pV.eV  = 0.93;  % Eficacia de la vacuna [Adimensional]
                % → Proporción entre 0 y 1
                % → ¿Normalizar? - No.
                % → Simulación (0.93) & Presentación (93%).

                
% === Periodo de estudio/simulación === %
tempo.anios = (2016:2040)'; % Años a simular [años calendario]
                            % → Años de los cuales tengo los datos a simular
                            % → ¿Normalizar? - No.
                            % → Simulación & Presentación.

% === Recuperación de infecciòn por HPV 2016 ===  %
% → ¿Normalizar? - No.
% → Simulación = Presentación.
% Tasa anual de recuperación femenina de HPV [año^(-1)].
pf.gammaf = 0.72; 
% Tasa anual de recuperación masculina de HPV [año^(-1)]:
pm.gammam  = 1.36; % Valor nominal
pm.gammamR = 1.63; % Aclaramiento Rapido
pm.gammamL = 1.17; % Aclaramiento Lento

% === Tasas anuales de regresiòn de lesiones por HPV 2016. -> R451 ===  %
% → ¿Normalizar? - No.
% → Simulación = Presentación.
pf.rL = 0.32; % Regresiòn de LSIL a I    [año^(-1)]
pf.rH = 0.22; % Regresiòn de HSIL a LSIL [año^(-1)]

% === Tasas de perdida de inmunidad efectiva ===  %
% Matris 4x3 - Estimada con 4) Decaimiento_D_Anticuerpos.m
% Grupo   CIL   omega  CIH  alpha
%   A     0.9    w1    1.1    1   
%   A     0.9    w2    1.1    2  
%   B     0.9    w3    1.1    1   
%   B     0.9    w4    1.1    2 

load('BD_omegas.mat') % mensuales (mes{-1})

pf.omegas_anuales = omegas*12; % omegas anuales(año{-1})
                               % → ¿Normalizar? - No.
                               % → Simulación & Presentación.


%% ========================== Anuales - Poblacionales: 2016 - 2040 ========================== %

%% ==========================           Demograficos               ========================== %
% Se normalizan:
% A_z → Ingreso a la población por edad (15 años).

% NO se normalizan:
% O_Z → Egreso a la población por edad (50 años).
% d

%% ==========================       Ingreso a la población         ========================== %
% Población masculina de 15 a 19 años
pob.P15_19_m = [
    5856871  % 2016
    5847759  % 2017
    5841073  % 2018
    5830645  % 2019
    5800500  % 2020
    5763717  % 2021
    5763955  % 2022
    5768790  % 2023
    5793558  % 2024
    5800343  % 2025
    5813325  % 2026
    5776564  % 2027
    5755849  % 2028
    5692954  % 2029
    5629599  % 2030
    5572848  % 2031
    5505660  % 2032
    5428826  % 2033
    5387709  % 2034
    5336976  % 2035
    5304703  % 2036
    5271861  % 2037
    5216848  % 2038
    5185157  % 2039
    5137797  % 2040
];

% Población masculina total de 15 a 49 años
pob.Nm_datos = [
    32395433  % 2016
    32661942  % 2017
    32963013  % 2018
    33292562  % 2019
    33521831  % 2020
    33697514  % 2021
    33988771  % 20222648
    34246138  % 2023
    34560865  % 2024
    34807155  % 2025
    35096359  % 2026
    35266309  % 2027
    35564806  % 2028
    35735993  % 2029
    35894127  % 2030
    36071541  % 2031
    36178277  % 2032
    36206491  % 2033
    36338590  % 2034
    36364730  % 2035
    36427378  % 2036
    36384058  % 2037
    36269244  % 2038
    36230398  % 2039
    36160048  % 2040
];

% Ingreso masculino al cumplir 15 años
% → ¿Normalizar? - Si.
% → Simulación:
%    Am = Flujo normalizado para población masculina = 1.
%    Unidades: fracción de población/año.

pm.Am = (pob.P15_19_m ./ 5) ./ pob.Nm_datos;

% → Presentación:
%    Am_100mil = Am * 100,000.
%    Unidades: hombres/año por cada 100,000 hombres.

pm.Am_100mil = pm.Am .* escala100milH;

% === Población femenina de 15 a 19 años. === %
pob.P15_19_f = [
    5666681 % 2016
    5670370 % 2017
    5665627 % 2018
    5647119 % 2019
    5618427 % 2020
    5589928 % 2021
    5571193 % 2022
    5564568 % 2023
    5564987 % 2024
    5563771 % 2025
    5552393 % 2026
    5525315 % 2027
    5483373 % 2028
    5431776 % 2029
    5374631 % 2030
    5312014 % 2031
    5246424 % 2032
    5186298 % 2033
    5133152 % 2034
    5085738 % 2035
    5049834 % 2036
    5021076 % 2037
    4987097 % 2038
    4945825 % 2039
    4898899 % 2040
];

% === Población femenina de 15 a 49 años. === %
pob.Nf_datos = [
    33866746 % 2016
    34153811 % 2017
    34429935 % 2018
    34689270 % 2019
    34920702 % 2020
    35124131 % 2021
    35326534 % 2022
    35530472 % 2023
    35720978 % 2024
    35896579 % 2025
    36056351 % 2026
    36199898 % 2027
    36327781 % 2028
    36440649 % 2029
    36535010 % 2030
    36602958 % 2031
    36641190 % 2032
    36658003 % 2033
    36657719 % 2034
    36639103 % 2035
    36604349 % 2036
    36548740 % 2037
    36468812 % 2038
    36365690 % 2039
    36236511 % 2040
];

% Ingreso femenino al cumplir 15 años
% → ¿Normalizar? - Si.
% → Simulación:
%    Af = Flujo normalizado para población femenino = 1.
%    Unidades: fracción de población/año.

pf.Af = (pob.P15_19_f ./ 5) ./ pob.Nf_datos;

% → Presentación:
%    Af_100mil = Af * 100,000.
%    Unidades: mujeres/año por cada 100,000 mujeres.

pf.Af_100mil = pf.Af .* escala100milH;

%% === Verificación para Excel y tesis de A_z === %%

% Disp.Am_tesis = round(pm.Am_100mil, 0);
% Disp.Af_tesis = round(pf.Af_100mil, 0);
% 
% Tabla_A = table( ...
%     tempo.anios, ...
%     Disp.Af_tesis, ...
%     Disp.Am_tesis, ...
%     'VariableNames', {'Anio','Af_100mil','Am_100mil'});
% 
% disp(Tabla_A)

%% ========================== Egreso de la población ========================== %
% Egreso masculino al cumplir 50 años
% → ¿Normalizar? - No.
% → Simulación = Presentación:

pob.P45_49_m = [
    3455758  % 2016
    3520792  % 2017
    3578399  % 2018
    3631232  % 2019
    3654698  % 2020
    3660792  % 2021
    3660927  % 2022
    3652673  % 2023
    3650102  % 2024
    3649406  % 2025
    3663616  % 2026
    3699570  % 2027
    3772873  % 2028
    3865470  % 2029
    3971533  % 2030
    4094965  % 2031
    4215714  % 2032
    4327959  % 2033
    4444074  % 2034
    4545625  % 2035
    4653829  % 2036
    4746558  % 2037
    4825778  % 2038
    4894107  % 2039
    4943240  % 2040
];

% Tasa anual de egreso por cumplir 50 años [año^-1]
pm.Om = (pob.P45_49_m ./ 5) ./ pob.Nm_datos;

% === Población femenina de 45 a 49 años. === %
pob.P45_49_f = [
    3757511 % 2016
    3854661 % 2017
    3951283 % 2018
    4042905 % 2019
    4120099 % 2020
    4176773 % 2021
    4219707 % 2022
    4252152 % 2023
    4275120 % 2024
    4296374 % 2025
    4324084 % 2026
    4364120 % 2027
    4417170 % 2028
    4480686 % 2029
    4550676 % 2030
    4622365 % 2031
    4692434 % 2032
    4759970 % 2033
    4825998 % 2034
    4893901 % 2035
    4966238 % 2036
    5038932 % 2037
    5104592 % 2038
    5156962 % 2039
    5190193 % 2040
];

% Tasa anual de egreso femenino por cumplir 50 años [año^-1]
pf.Of = (pob.P45_49_f ./ 5) ./ pob.Nf_datos;

%% === Verificación para Excel y tesis de O_z === %%

% Disp.Om_tesis = round(pm.Om .* 100,2);
% Disp.Of_tesis = round(pf.Of .* 100,2);
% 
% Tabla_O = table( ...
%     tempo.anios, ...
%     Disp.Om_tesis, ...
%     Disp.Of_tesis, ...
%     'VariableNames', {'Anio','Of_%','Om_%'});
% 
% disp(Tabla_O)


%% ============================== Mortalidad ============================== %
% Ninguna se normaliza, todas son tasas con unidades año^(-1).
% Sin embargo, algunos se ponen a escala de Defunciones por cada 100,000 hombres/año. 
% Para facilitar la presentaciòn de los mismos.

% Importante: multiplicar una tasa por 100,000 para presentarla no significa que la estemos 
% normalizando. Es una conversión para su interpretación epidemiológica. La simulación sigue 
% utilizando las tasas originales en año^(-1).

%% === Mortalidad general de 15 a 49 años (m_z). ===  % 
    
pob.Def_m_15_49 = [ 
% === Defunciones masculinas de 15 a 49 años. === %
    111070 % 2016
    126058 % 2017
    130489 % 2018
    132996 % 2019
    188111 % 2020
    197503 % 2021
    135101 % 2022
    136205 % 2023
    137064 % 2024
    137922 % 2025
    138615 % 2026
    139259 % 2027
    139728 % 2028
    140083 % 2029
    140250 % 2030
    140239 % 2031
    140018 % 2032
    139613 % 2033
    139014 % 2034
    138267 % 2035
    137404 % 2036
    136425 % 2037
    135342 % 2038
    134145 % 2039
    132807 % 2040
]; 
  
pob.Def_f_15_49 = [
% === Defunciones femeninas de 15 a 49 años. === %
    43570 % 2016
    45145 % 2017
    46414 % 2018
    47538 % 2019
    67475 % 2020
    72727 % 2021
    45212 % 2022
    44702 % 2023
    44013 % 2024
    43416 % 2025
    42749 % 2026
    42160 % 2027
    41538 % 2028
    40961 % 2029
    40356 % 2030
    39762 % 2031
    39139 % 2032
    38512 % 2033
    37861 % 2034
    37205 % 2035
    36542 % 2036
    35861 % 2037
    35165 % 2038
    34449 % 2039
    33711 % 2040
];

% → ¿Normalizar? - No.

% → Simulación:
pm.mm = pob.Def_m_15_49 ./ pob.Nm_datos; % m_m [año^-1].
pf.mf = pob.Def_f_15_49 ./ pob.Nf_datos; % m_f [año^-1].


% → Presentación:
Disp.mm_100mil = round(pm.mm .* escala100milH, 2);
Disp.mf_100mil = round(pf.mf .* escala100milH, 2);


pob.Nf_15mas = [
% === Población femenina de 15 años o más. === %
    46370379 % 2016
    47094119 % 2017
    47825286 % 2018
    48553789 % 2019
    49200056 % 2020
    49759495 % 2021
    50399857 % 2022
    51126951 % 2023
    51846191 % 2024
    52551277 % 2025
    53235734 % 2026
    53896016 % 2027
    54533667 % 2028
    55152279 % 2029
    55751349 % 2030
    56325579 % 2031
    56874087 % 2032
    57406534 % 2033
    57927302 % 2034
    58433929 % 2035
    58926244 % 2036
    59398595 % 2037
    59847955 % 2038
    60276631 % 2039
    60683980 % 2040
];


pob.Def_f_15mas = [
% === Defunciones femeninas de 15 años o más. === %
    293210 % 2016
    298101 % 2017
    305019 % 2018
    316033 % 2019
    478267 % 2020
    500999 % 2021
    326843 % 2022
    334676 % 2023
    341858 % 2024
    349656 % 2025
    357192 % 2026
    365195 % 2027
    373146 % 2028
    381483 % 2029
    389887 % 2030
    398619 % 2031
    407493 % 2032
    416668 % 2033
    426014 % 2034
    435636 % 2035
    445468 % 2036
    455525 % 2037
    465789 % 2038
    476275 % 2039
    486950 % 2040
];

% === Mortalidad general femenina de 15 años o más . === %
% → ¿Normalizar? - No.
% → Simulación = Presentación:
pf.mfAs = pob.Def_f_15mas ./ pob.Nf_15mas; % m_f^* [año^-1]

% → Presentación:
Disp.mfAs_100mil = round(pf.mfAs .* escala100milH, 2);

%% === Tabla de mortalidad variable (2016-2040) === %%

% Tabla_Mortalidad_Variable = table( ...
%     tempo.anios, ...
%     Disp.mm_100mil, ...
%     Disp.mf_100mil, ...
%     Disp.mfAs_100mil, ...
%     'VariableNames', ...
%     {'Anio','m_m','m_f','m_f^*'});
% 
% disp(Tabla_Mortalidad_Variable)


%% ===================== muerte por CC =================== %
% Ninguna se normaliza, todas son tasas con unidades año^-1.
% Sin embargo, algunos se ponen a escala de Defunciones por cada 100,000 hombres/año. 
% Para facilitar la presentaciòn de los mismos.

pob.Def_CC_15_49 = [
% === Defunciones por CC en mujeres de 15-49 años === %
    1278 % 2017
    1279 % 2018
    1299 % 2019
    1349 % 2020
    1420 % 2021
    1425 % 2022
    1526 % 2023
];

pob.Def_CC_15mas = [
% === Defunciones por CC en mujeres de 15 años o más. === %
    4061 % 2017
    4137 % 2018
    4022 % 2019
    4211 % 2020
    4275 % 2021
    4241 % 2022
    4500 % 2023
];

pob.Nf_15_49_CC = pob.Nf_datos(2:8); % Población femenina de 15-49 años correspondiente a 2017-2023
pob.Nf_15mas_CC = pob.Nf_15mas(2:8); % Población femenina de 15 años o más para 2017-2023


% Mortalidad promedio por CC en mujeres de 15-49 años (m_C)
% → ¿Normalizar? - No.

% → Simulación:
pf.mC = sum(pob.Def_CC_15_49) / sum(pob.Nf_15_49_CC); % m_C [año^(-1)]

% → Presentación:
Disp.mC_100mil = round(pf.mC * escala100milH, 2); % Defunciones por CC por 100,000 mujeres/año.

% Mortalidad promedio por CC en mujeres de 15+ (m_C^*)
% → ¿Normalizar? - No.

% → Simulación:
pf.mCAs = sum(pob.Def_CC_15mas) / sum(pob.Nf_15mas_CC); % m_C^* [año^(-1)]

% → Presentación:
Disp.mCAs_100mil = round(pf.mCAs * escala100milH, 2); % Defunciones por CC por 100,000 mujeres/año.

%% === Mortalidad específica entre mujeres con CC === %%
% → → → Revisar referencia y año de la misma ← ← ←
% === Datos GLOBOCAN === %
pob.muertes_CC_GLOBOCAN = 4967;     % muertes durante el año
pob.prevalencia5_CC = 40434;        % mujeres vivas diagnosticadas en 5 años

% Aproximación de la tasa anual de mortalidad entre mujeres diagnosticadas con CC (\mu_C).
% → ¿Normalizar? - No.

% → Simulación:
pf.muC = pob.muertes_CC_GLOBOCAN / pob.prevalencia5_CC; % \mu_C [año^(-1)]

% → Presentación:
Disp.muC_porcentaje = round(pf.muC * 100, 2);

%% === Tabla de mortalidad constante === %%

% Parametro = ["mC"; "mCAs"; "muC"];
% 
% Valor = [
%     Disp.mC_100mil
%     Disp.mCAs_100mil
%     Disp.muC_porcentaje
% ];
% 
% Unidades = [
%     "defunciones/100,000 mujeres/año" % Número estimado de defunciones por CC al año por cada 100,000 mujeres de 15 a 49 años.
%     "defunciones/100,000 mujeres/año" % Número estimado de defunciones por CC al año por cada 100,000 mujeres de 15 años o más.
%     "%/año" % Tasa anual aproximada de mortalidad entre las mujeres diagnosticadas con CC, expresada como porcentaje.
% ];
% 
% Tabla_Mortalidad_Constante = table( ...
%     Parametro, Valor, Unidades);
% 
% disp(Tabla_Mortalidad_Constante)

%% ================== Tasa total de salida ================== %
% Tasas totales de egreso/salida
% → ¿Normalizar? - No, ninguna.

% → Simulación:
pm.dm = pm.Om + pm.mm;               % Tasa total de egreso masculino de 15-49 años [año^-1]

pf.df = pf.Of + pf.mf - pf.mC;       % Tasa total de egreso femenido de 15-49 años sin CC [año^-1]

pf.d = (pf.mfAs - pf.mCAs) + pf.muC; % Egreso del compartimento C [año^-1]

% → Presentación:

Disp.dm_tesis = round(pm.dm .* 100, 2); % Porcentaje / año [%/año]
Disp.df_tesis = round(pf.df .* 100, 2); % Porcentaje / año [%/año]
Disp.d_tesis  = round(pf.d  .* 100, 2); % Porcentaje / año [%/año]

%% === Tabla de tasas totales de salida (2016-2040) === %%

% Conversión únicamente para presentación [%/año].
% Los valores para simulación permanecen en año^(-1).

% Tabla_Salidas = table( ...
%     tempo.anios, ...
%     Disp.dm_tesis, ...
%     Disp.df_tesis, ...
%     Disp.d_tesis, ...
%     'VariableNames', {'Anio','dm','df','d'});
% 
% disp(Tabla_Salidas)

%% infección y progresiones %%

tempo.anios = (2016:2023)'; % Años

SICAM.Pob_F = [
    22604760  % 2016
    22906326  % 2017
    23203138  % 2018
    23485575  % 2019
    23738279  % 2020
    23957350  % 2021
    24168619  % 2022
    24380849  % 2023
];

SICAM.Pob_M = [
    20821319  % 2016
    21118686  % 2017
    21439364  % 2018
    21772805  % 2019
    22027835  % 2020
    22239878  % 2021
    22514043  % 2022
    22773100  % 2023
];

% Casos nuevos observados en mujeres:
 % 2016 R344 y 341; 2017-2023 - R442
SICAM.casos_HPV_f = [
    27319   % 2016
    22360   % 2017
    18316   % 2018
    22393   % 2019
     6686   % 2020
    10349   % 2021
    14118   % 2022
    15900   % 2023
];

SICAM.casos_LSIL = [
    10798   % 2016
    35321   % 2017
    32592   % 2018
    34019   % 2019
    15929   % 2020
    26044   % 2021
    32140   % 2022
    33705   % 2023
];

SICAM.casos_HSIL = [
    4317    % 2016
    4052    % 2017
    3865    % 2018
    4609    % 2019
    2231    % 2020
    3745    % 2021
    5015    % 2022
    5325    % 2023
];

SICAM.casos_CC = [
    % 2016 → no se dispone con el numero de casos
    2544    % 2017
    3043    % 2018
    3203    % 2019
    2246    % 2020
    2950    % 2021
    3979    % 2022
    4133    % 2023
];

%% ================== TRANSMISIÓN HPV  2016-2023 ================== %%

% → ¿Normalizar? - No.
% → Simulación:
%           beta.z   [año^(-1)]

% → Presentación:
%           tasa.HPV_z [Incidencia anual por cada 100,000 habitantes]

%% === Paso 1: HPV femenino ====================================== %%

% Casos nuevos de HPV femenino por cada 100,000 mujeres y año.
% Este valor se conserva para interpretación epidemiológica.

tasa.HPV_f = SICAM.casos_HPV_f ./ SICAM.Pob_F .* escala100milH; 


%% === Paso 2: HPV masculino ===================================== %%

% Se estima el número de casos nuevos de HPV masculino suponiendo
% que son 1.35 veces los casos observados en mujeres.

SICAM.factor_HPV_m = mean([1.2 1.5]);   % 1.35

SICAM.casos_HPV_m = SICAM.casos_HPV_f .* SICAM.factor_HPV_m;


% Casos nuevos estimados de HPV masculino por cada
% 100,000 hombres y año.

tasa.HPV_m = SICAM.casos_HPV_m ./ SICAM.Pob_M .* escala100milH;


%% === Paso 3: Estimación de beta ================================ %%

% Supuesto:
% Los casos reportados representan los casos considerados
% existentes para la estimación de los parámetros.

% beta * escala100milH -> incidencia equivalente por cada 100,000 habitantes/año.
% Unidades finales: año^(-1)

beta.f = tasa.HPV_f ./ escala100milH;
beta.m = tasa.HPV_m ./ escala100milH;


%% === Paso 4: Mostrar resultados 2016-2023 ================================ %%

% Betas = table( ...
%     tempo.anios, ...
%     tasa.HPV_f, ...
%     beta.f, ...
%     tasa.HPV_m, ...
%     beta.m, ...
%     'VariableNames', ...
%     {'Anio','HPV_f_100mil','beta_f','HPV_m_100mil','beta_m'});
% 
% disp(Betas)

%% ================== ESTIMACIÓN DE PROGRESIONES 2016-2023 ================== %%
% Las progresiones corresponden a:

%       HPV_f  --->  LSIL  --->  HSIL  --->  CC
%                PL        PH         PrC

% PL, PH y PrC: Son parámetros efectivos de progresión entre etapas de la enfermedad.

% Los parámetros PL, PH y PrC se estiman como tasas efectivas
% anuales a partir de los casos nuevos registrados en SICAM.

% Se estiman mediante cocientes de casos anuales registrados, suponiendo que representan las 
% transiciones consideradas durante un intervalo de referencia de un año.

% → ¿Normalizar? - No.
% → Interpretación en el modelo: año^(-1).
%       Nota dimensional: Los cocientes de conteos son adimensionales; su uso como
%                         tasas anuales corresponde al supuesto de estimación adoptado.


% → Simulación = Presentación:

%% === Paso 1: HPV_f -> LSIL ===================================== %%

% PL representa la tasa efectiva anual de progresión
% desde infección por HPV hacia LSIL.
%
%             casos nuevos de LSIL
%       PL = -----------------------
%             casos nuevos de HPV_f

prog.PL = SICAM.casos_LSIL ./ SICAM.casos_HPV_f;


%% === Paso 2: LSIL -> HSIL ====================================== %%

% PH representa la tasa efectiva anual de progresión
% desde LSIL hacia HSIL.
%
%             casos nuevos de HSIL
%       PH = -----------------------
%             casos nuevos de LSIL

prog.PH = SICAM.casos_HSIL ./ SICAM.casos_LSIL;


%% === Paso 3: Casos de CC para 2016 ============================= %%

% Para 2016 no se dispone directamente del número de casos nuevos
% de CC. Sin embargo, se conoce una incidencia de:
%
%       6.08 casos por cada 100,000 mujeres/año.
%
% Se reconstruye el número aproximado de casos a partir de
% la población femenina de 2016.

SICAM.tasa_CC_2016 = 6.08;

SICAM.casos_CC_2016 = round(SICAM.tasa_CC_2016 .* SICAM.Pob_F(1) ./ escala100milH);


%% === Paso 4: Casos de CC 2016-2023 ============================= %%

% Se agrega el valor reconstruido de 2016 a los casos
% disponibles de 2017-2023.

SICAM.casos_CC_completo = [
    SICAM.casos_CC_2016
    SICAM.casos_CC
];


%% === Paso 5: Incidencia de CC por cada 100,000 ================= %%

% Se conserva también la incidencia poblacional de CC para
% interpretación, tablas y gráficas.

tasa.CC = SICAM.casos_CC_completo ./ SICAM.Pob_F .* escala100milH;


%% === Paso 6: HSIL -> CC ======================================== %%

% PrC representa la tasa efectiva anual de progresión
% desde HSIL hacia cáncer cervicouterino.
%
%             casos nuevos de CC
%       PrC = --------------------
%             casos nuevos de HSIL

prog.PrC = SICAM.casos_CC_completo ./ SICAM.casos_HSIL;


%% === Paso 7: Tabla de resultados 2016-2023 =============================== %%

% Progresiones = table( ...
%     tempo.anios, ...
%     SICAM.casos_HPV_f, ...
%     SICAM.casos_LSIL, ...
%     SICAM.casos_HSIL, ...
%     SICAM.casos_CC_completo, ...
%     prog.PL, ...
%     prog.PH, ...
%     prog.PrC, ...
%     'VariableNames', ...
%     {'Anio', ...
%      'Casos_HPV_f', ...
%      'Casos_LSIL', ...
%      'Casos_HSIL', ...
%      'Casos_CC', ...
%      'PL', ...
%      'PH', ...
%      'PrC'});
% 
% disp(Progresiones)

%% ================== PROYECCIÓN 2024-2040 ================== %%
% Mediante curva logistica

tempo.annos_fut = 2024:2040;


%% === Paso 1: Valores iniciales ============================= %%
% Se utiliza como valor base el último valor calculado (2023).

beta_f_0 = beta.f(end);
beta_m_0 = beta.m(end);

PL_0  = prog.PL(end);
PH_0  = prog.PH(end);
PrC_0 = prog.PrC(end);


%% === Paso 2: Límites superiores K ========================== %%
% K representa el nivel máximo o nivel de saturación permitido.
% ¿Relacionado con casos no reportados?


% Límite de saturación para transmisión.
% Se permite un crecimiento hasta 1.5 veces el máximo observado (50 % por encima del máximo).
K_beta_f = 1.5 * max(beta.f);
K_beta_m = 1.5 * max(beta.m);

% Progresión:
% Se supone un crecimiento futuro más restringido que en la transmisión, debido a que el avance hacia 
% estados sucesivos de la enfermedad representa una transición progresivamente más limitada.
% Por ello, el nivel de saturación se fija en 1.2 veces el máximo observado (20 % por encima del máximo).
K_PL  = 1.2 * max(prog.PL);
K_PH  = 1.2 * max(prog.PH);
K_PrC = 1.2 * max(prog.PrC);


%% === Paso 3: Velocidades de crecimiento ==================== %%
% r controla la velocidad con la que la curva logística se aproxima al nivel de saturación K.
% Unidades: año^(-1)

% Valores pequeños de r producen una transición más gradual,
% mientras que valores grandes producen una transición más rápida.

% r controla la velocidad de cirecimeinto
%  Si r = 0.1; % La curva crece lentamente.
%  Si r = 1;   % La curva crece rapidamente.

% Se supone una transición más rápida para las tasas efectivas de transmisión del HPV (Betas) y 
% una transición más gradual para las tasas de progresión.

r_beta = 0.35;  % Transmisión

r_PL   = 0.20;  % HPV  → LSIL
r_PH   = 0.20;  % LSIL → HSIL
r_PrC  = 0.15;  % HSIL → CC


%% === Paso 4: Punto medio de crecimiento ==================== %%
% t0 - determina la posición temporal de la transición.
%    - representa el año alrededor del cual ocurre la mayor velocidad de cambio de la componente logística.

% Corresponde al año en el que la componente logística alcanza la mitad del recorrido
% entre el valor inicial y el nivel de saturación K.

% Se selecciona t0 = 2028 como valor de prueba para que la transición hacia la saturación
% ocurra relativamente pronto dentro del periodo de proyección 2024-2040.

% Valores menores de t0 desplazan la transición hacia años anteriores,
% mientras que valores mayores la desplazan hacia años posteriores.

% Ejemplos:
% t0 = 2026 -> transición más temprana
% t0 = 2028 -> escenario utilizado
% t0 = 2032 -> transición más tardía

t0 = 2028;


%% === Paso 5: Proyección logística ========================== %%

proyec.beta_f = beta_f_0 + (K_beta_f - beta_f_0) ./ (1 + exp(-r_beta .* (tempo.annos_fut - t0)));

proyec.beta_m = beta_m_0 + (K_beta_m - beta_m_0) ./ (1 + exp(-r_beta .* (tempo.annos_fut - t0)));

proyec.PL     = PL_0     + (K_PL - PL_0)         ./ (1 + exp(-r_PL   .* (tempo.annos_fut - t0)));

proyec.PH     = PH_0     + (K_PH - PH_0)         ./ (1 + exp(-r_PH   .* (tempo.annos_fut - t0)));

proyec.PrC    = PrC_0    + (K_PrC - PrC_0)       ./ (1 + exp(-r_PrC  .* (tempo.annos_fut - t0)));


%% === Paso 6: Series completas 2016-2040 ==================== %%

pf.beta_f = [beta.f' proyec.beta_f];

pm.beta_m = [beta.m' proyec.beta_m];

pf.PL     = [prog.PL'  proyec.PL];
pf.PH     = [prog.PH'  proyec.PH];
pf.PrC    = [prog.PrC' proyec.PrC];

tempo.annos_total = 2016:2040;


%% ================== TABLA DE PARÁMETROS 2016-2040 ================== %%

% Identificar el origen de los valores:
% 2016-2023 -> calculados a partir de los datos disponibles
% 2024-2040 -> estimados mediante la curva logística

% origen = [
%     repmat("Calculado",8,1)
%     repmat("Estimado",17,1)
% ];
% 
% % % Construcción de la tabla completa
% Tabla_Parametros = table( ...
%     tempo.annos_total', ...
%     origen, ...
%     round(pf.beta_f' .* escala100milH, 2), ...
%     round(pm.beta_m' .* escala100milH, 2), ...
%     round(pf.PL', 2), ...
%     round(pf.PH', 2), ...
%     round(pf.PrC', 2), ...
%     'VariableNames', ...
%     {'Anio','Origen','beta_f_100mil','beta_m_100mil','PL','PH','PrC'});
% 
% % Mostrar tabla
% disp(Tabla_Parametros)

%% ========================== Prevalencias para CIs → año 2016 ========================== %
% Poblaciones expresadas como personas por cada 100,000 habitantes.

% Infeccion activa, acotado a HPV 16 → Prevalencia femenina: 2.4 %.
pf.CI_If = 0.024; % Mujeres infectadas: [2.4 % (IC 95 %: 2.1–2.8)]. R521
pm.CI_Im = 0.05;  % Hombres infectados: [5.0 % (IC 95 %: 4.0–7.0)]. R523 - Mundial
                                                               
% Lesiones cervicales positivas a HPV 16 → Prevalencia masculina: 5.0 %.
 %      =  R521* R522  
pf.CI_L = 0.119*0.05280; % HPV 16 en LSIL: 11.9 % (IC 95 %: 10.2–13.7). R521 
                         % LSIL general: 5.28%. R522 
pf.CI_H = 0.312*0.00230; % HPV 16 en HSIL: 31.2 % (IC 95 %: 25.7–37.2). R521
                         % HSIL general: 0.23%. R522 

% CC positivo a HPV 16
 % Prevalencia general de CC × proporción positiva a HPV 16
 %      =  R521* R520(Normalizado)
pf.CI_C = (0.530 * 60) / escala100milH; % HPV 16 en CC: 53.0 % (IC 95 %: 51.0–55.0). R521
                                        % CC general: 60 casos por cada 100,000 mujeres. R520

% Vacunación inicial femenina (2016)
% Cohorte femenina que ingresa a los 15 años × cobertura completa de 2012

pob.f15 = pob.P15_19_f(1)/5; % Población con 15 años en 2016 que fue vacunada en 2012
                             % Se aproxima la población de 15 años dividiendo entre 5 la población de 15 a 19 años.

% Cobertura completa: 83 % (2012).
% Normalización: respecto a mujeres de 15-49 años.
% Unidades: fracción de población.

pf.CI_Vf = (pob.f15 /pob.Nf_datos(1))* 0.83; % Cobertura completa en 2012: 83 %. R521
pm.CI_Vm = 0;                                % Programa masculino no introducido en 2012<2016

% Susceptibles: población restante después de asignar los demás estados
pf.CI_Sf = pf.N0F - pf.CI_Vf - pf.CI_If - pf.CI_L - pf.CI_H - pf.CI_C;
pm.CI_Sm = pm.N0M - pm.CI_Vm - pm.CI_Im;

%% ================= Verificación de las CIs ================= %%

% Condiciones iniciales femeninas y masculinas.
% Unidades: fracción de la población correspondiente.

Disp.CIf = [
    pf.CI_Sf
    pf.CI_Vf
    pf.CI_If
    pf.CI_L
    pf.CI_H
    pf.CI_C
];

Disp.CIm = [
    pm.CI_Sm
    pm.CI_Vm
    pm.CI_Im
];

% Verificar que las CIs sumen la población inicial normalizada.
tol = 1e-6;


assert(abs(sum(Disp.CIf) - pf.N0F) < tol, 'Las condiciones iniciales femeninas no suman N0F.');

assert(abs(sum(Disp.CIm) - pm.N0M) < tol, 'Las condiciones iniciales masculinas no suman N0M.');

% fprintf('Suma femenina: %.6f\n', sum(Disp.CIf));
% fprintf('Suma masculina: %.6f\n', sum(Disp.CIm));

%% ================= Tabla de condiciones iniciales ================= %%

% Compartimentos del modelo.
Compartimento = [
    "Sf"
    "Vf"
    "If"
    "L"
    "H"
    "C"
    "Sm"
    "Vm"
    "Im"
];

% Valores normalizados utilizados en la simulación.
CI = [
    Disp.CIf
    Disp.CIm
];

% Valores equivalentes por cada 100,000 habitantes.
CI_100mil = round(CI .* escala100milH, 2);

%% Tabla para Excel y tesis.

% Tabla_CI = table( ...
%     Compartimento, ...
%     CI, ...
%     CI_100mil, ...
%     'VariableNames', ...
%     {'Compartimento','CI_normalizada','CI_100mil'});
% 
% disp(Tabla_CI)

%% Extraer datos para A2 - 2022
tempo.anios = (2016:2040)';

idx = tempo.anios == 2022;

% Mujeres
 % Fijos
A2_2022_pf.N0f    = pf.N0F;     % Población inicial normalizada [-].
A2_2022_pf.gammaf = pf.gammaf;  % Recuperación [año^-1].

A2_2022_pf.mC   = pf.mC;        % Mortalidad por CC, 15-49 [año^-1].
A2_2022_pf.mCAs = pf.mCAs;      % Mortalidad por CC, 15+ [año^-1].
A2_2022_pf.muC  = pf.muC;       % Mortalidad específica por CC [año^-1].

 % Variables
   % Demograficos
A2_2022_pf.Af = pf.Af(idx);     % Ingreso normalizado [fracción/año].
A2_2022_pf.Of = pf.Of(idx);     % Egreso por edad [año^-1].

A2_2022_pf.mf   = pf.mf(idx);   % Mortalidad general, 15-49 [año^-1].
A2_2022_pf.mfAs = pf.mfAs(idx); % Mortalidad general, 15+ [año^-1].
A2_2022_pf.df   = pf.df(idx);   % Tasa total de salida [año^-1].

  % HPV & CC
   
A2_2022_pf.beta_f = pf.beta_f(idx); % Transmisión efectiva [año^-1].
A2_2022_pf.PrC    = pf.PrC(idx);    % Progresión a CC [año^-1].
A2_2022_pf.dC     = pf.d(idx);      % Muerte asociada a CC [año^-1].

% Hombres
 % Fijos
A2_2022_pm.N0m     = pm.N0M;      % Población inicial normalizada [-].
A2_2022_pm.gammam  = pm.gammam;   % Recuperación [año^-1].
A2_2022_pm.gammamR = pm.gammamR;  % Recuperación rápida [año^-1].
A2_2022_pm.gammamL = pm.gammamL;  % Recuperación lenta [año^-1].

 % Variables
% Demográficos
A2_2022_pm.Am = pm.Am(idx);       % Ingreso normalizado [fracción/año].
A2_2022_pm.Om = pm.Om(idx);       % Egreso por edad [año^-1].
A2_2022_pm.mm = pm.mm(idx);       % Mortalidad general [año^-1].
A2_2022_pm.dm = pm.dm(idx);       % Tasa total de salida [año^-1].

  % HPV
A2_2022_pm.beta_m = pm.beta_m(idx); % Transmisión efectiva [año^-1].


%% === Guardar Datos ===  %%

% A2
save('BD_Rev_A2.mat','A2_2022_pm','A2_2022_pf'); fprintf('Datos guardados: A2. \n');

% Tr4-8
save('BD_Rev_2016a2040.mat','pm','pf','pV');     fprintf('Datos guardados: Tr4-8.\n');

%% END %%

