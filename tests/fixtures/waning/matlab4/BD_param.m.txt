%% SBS - 10/05/2026
% La base de datos (BD) utilizada se encuentra en Drive/BD/Mias/INSP

% GTMs calculados apartir de la BD del INSP
% tiempos extraidos de la BD del INSP
% Indices de cofianza calculados

close all
clear
clc

%% Paso 1: Datos de anticuerpos %%

% Tiempo de toma de muestra de anticuerpos.
           % Meses      % Grupo:
td.m  = [0 7 21 48 61]; % A y B
td.n  =   [7 21 48 61]; % C y D

% Tiempo sin Boost - para el ajuste.
 tf.m  = [0 7 21 48]; % Grupo B
 tf.n  = [  7 21 48]; % Grupo D
 
% Pico anticuerpos
t_peak = 7;

% Qué tan rápido suben los anticuerpos antes del pico.
r = 3/t_peak;

% Parámetro k ya calculado
load('k_8Grupos.mat');

% Grupo A
GTM.A16 = [6 6619 1034  693 569];  
ICL.A16 = [5 5886  952  466 507];
ICH.A16 = [7 7444 1123 1030 638];

GTM.A18 = [4 3397 439 370 245];    
ICL.A18 = [3 3061 397 236 215];
ICH.A18 = [4 3770 486 581 279];

% Grupo B - con booster
GTM.B16 = [ 9 5115 807 199 1412];  
ICL.B16 = [ 4 3998 654  59  980];
ICH.B16 = [21 6545 996 675 2032];

GTM.B18 = [4 3291 403 160  715];   
ICL.B18 = [4 2654 332  53  506];
ICH.B18 = [4 4080 490 485 1010];

% Grupo C - Sin mes 0
GTM.C16 = [17861 2330 1304 1206];  
ICL.C16 = [16351 2159 1170 1107];
ICH.C16 = [19511 2514 1453 1314];

GTM.C18 = [8912 1009 585 555];     
ICL.C18 = [8200  932 517 502];
ICH.C18 = [9685 1113 661 614];

% Grupo D - Sin mes 0 Y con booster
GTM.D16 = [10189 1418 777 4462];  
ICL.D16 = [ 9597 1343 680 3981];
ICH.D16 = [10817 1497 889 5001];

GTM.D18 = [5749 613 363 2232];    
ICL.D18 = [5417 577 312 1979];
ICH.D18 = [6102 652 423 2518];


%% Paso 2: Guardar Datos %%

save("BD_params.mat")


 %% FIN %%