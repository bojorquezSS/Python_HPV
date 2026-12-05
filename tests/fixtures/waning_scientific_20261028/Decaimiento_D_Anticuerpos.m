%% Calculo de la tasa de decaimiento de anticuerpos (K) - BOSS - 23/04/2026 %%
  % Valores extraidos de Hoja de calculo en: 
  % Drive -> BD -> Mias -> INSP - Titulos de anticuerpos
  % Hojas: ABCD - Ln
   
close all
clear
clc

%% === Paso 1: Parametros === %%

 t1  = [7 21 48 61]; % Meses desde el inicio del estudio; A/C incluyen la medición final.
 t2  = [7 21 48]   ; % B/D excluyen la medición de 61 meses posterior al booster del mes 60.

lnA.A16 = log([6619 1034 693 569]); % mean(Ln(A)) - Grupo A - HPV 16
lnA.A18 = log([3397 439 370 245]);  % mean(Ln(A)) - Grupo A - HPV 18

lnA.B16 = log([5115 807 199]); % mean(Ln(A)) - Grupo B - HPV 16.
lnA.B18 = log([3291 403 160]); % mean(Ln(A)) - Grupo B - HPV 18.

lnA.C16 = log([17861 2330 1304 1206]); % mean(Ln(A)) - Grupo C - HPV 16.
lnA.C18 = log([ 8912 1009  585  555]); % mean(Ln(A)) - Grupo C - HPV 18.

lnA.D16 = log([10189 1418 777]); % mean(Ln(A)) - Grupo D - HPV 16.
lnA.D18 = log([ 5749  613 363]); % mean(Ln(A)) - Grupo D - HPV 18.

%% === Paso 2: Calcular K === %%

% =========================
% Ajuste lineal (regresión)
% =========================

p.A16 = polyfit(t1, lnA.A16, 1); % Grupo A - HPV 16
p.A18 = polyfit(t1, lnA.A18, 1); % Grupo A - HPV 18

p.B16 = polyfit(t2, lnA.B16, 1); % Grupo B - HPV 16
p.B18 = polyfit(t2, lnA.B18, 1); % Grupo B - HPV 18

p.C16 = polyfit(t1, lnA.C16, 1); % Grupo C - HPV 16
p.C18 = polyfit(t1, lnA.C18, 1); % Grupo C - HPV 18

p.D16 = polyfit(t2, lnA.D16, 1); % Grupo D - HPV 16
p.D18 = polyfit(t2, lnA.D18, 1); % Grupo D - HPV 18

% ==========================================================================
% Calculo de K = tasa de decaimiento de anticuerpos - pendiente de la recta
% ==========================================================================

K.A16 = -p.A16(1); % Grupo A - HPV 16
K.A18 = -p.A18(1); % Grupo A - HPV 18

K.B16 = -p.B16(1); % Grupo B - HPV 16
K.B18 = -p.B18(1); % Grupo B - HPV 18

K.C16 = -p.C16(1); % Grupo C - HPV 16
K.C18 = -p.C18(1); % Grupo C - HPV 18

K.D16 = -p.D16(1); % Grupo D - HPV 16
K.D18 = -p.D18(1); % Grupo D - HPV 18

% ==========================================================
% A0 = Anticuerpos AL INICIO DEL DECAIMIENTO (\APPROX PICO)
%    = nivel máximo (después de vacunación)
% ==========================================================

A0.A16 = exp(p.A16(2)); % Grupo A - HPV 16
A0.A18 = exp(p.A18(2)); % Grupo A - HPV 18

A0.B16 = exp(p.B16(2)); % Grupo B - HPV 16
A0.B18 = exp(p.B18(2)); % Grupo B - HPV 18

A0.C16 = exp(p.C16(2)); % Grupo C - HPV 16
A0.C18 = exp(p.C18(2)); % Grupo C - HPV 18

A0.D16 = exp(p.D16(2)); % Grupo D - HPV 16
A0.D18 = exp(p.D18(2)); % Grupo D - HPV 18

%% === Paso 3: Calcular omega === %%
% La protección se pierde cuando los anticuerpos bajan al n% del nivel máximo.
        %  1%: 0.01 → aún más conservador.
        %  5%: 0.05 → más conservador.
        % 10%: 0.1  → agresivo (protección dura más) - No recomendable para HPV.
alpha = [0.01 0.05]; 

% ===============================
% Ac = n% de A0 -> n = alpha*100
%    = nivel mínimo de protección
% ===============================
Ac.A16 = alpha .* A0.A16;  % Grupo A - HPV 16
Ac.A18 = alpha .* A0.A18;  % Grupo A - HPV 18

Ac.B16 = alpha .* A0.B16;  % Grupo B - HPV 16
Ac.B18 = alpha .* A0.B18;  % Grupo B - HPV 18

Ac.C16 = alpha .* A0.C16;  % Grupo C - HPV 16
Ac.C18 = alpha .* A0.C18;  % Grupo C - HPV 18

Ac.D16 = alpha .* A0.D16;  % Grupo D - HPV 16
Ac.D18 = alpha .* A0.D18;  % Grupo D - HPV 18

% ===============================================================================
% t∗ = el tiempo que tardan los anticuerpos en bajar desde A0 hasta el umbral Ac 
%    = duración de la inmunidad efectiva
% ===============================================================================

t_star.A16 = (1 ./ K.A16) .* log(A0.A16 ./ Ac.A16); % Grupo A - HPV 16
t_star.A18 = (1 ./ K.A18) .* log(A0.A18 ./ Ac.A18); % Grupo A - HPV 18

t_star.B16 = (1 ./ K.B16) .* log(A0.B16 ./ Ac.B16); % Grupo A - HPV 16
t_star.B18 = (1 ./ K.B18) .* log(A0.B18 ./ Ac.B18); % Grupo A - HPV 18

t_star.C16 = (1 ./ K.C16) .* log(A0.C16 ./ Ac.C16); % Grupo C - HPV 16
t_star.C18 = (1 ./ K.C18) .* log(A0.C18 ./ Ac.C18); % Grupo C - HPV 18

t_star.D16 = (1 ./ K.D16) .* log(A0.D16 ./ Ac.D16); % Grupo D - HPV 16
t_star.D18 = (1 ./ K.D18) .* log(A0.D18 ./ Ac.D18); % Grupo D - HPV 18

% ==========================================================
% ω = Tasa de pérdida de inmunidad
%   = Qué tan rápido una persona deja de estar protegida
% ==========================================================

omega.A16 = 1 ./ t_star.A16; % Grupo A - HPV 16
omega.A18 = 1 ./ t_star.A18; % Grupo A - HPV 18

omega.B16 = 1 ./ t_star.B16; % Grupo B - HPV 16
omega.B18 = 1 ./ t_star.B18; % Grupo B - HPV 18

omega.C16 = 1 ./ t_star.C16; % Grupo C - HPV 16
omega.C18 = 1 ./ t_star.C18; % Grupo C - HPV 18

omega.D16 = 1 ./ t_star.D16; % Grupo D - HPV 16
omega.D18 = 1 ./ t_star.D18; % Grupo D - HPV 18

%% === Paso 4: Analisis de sensibilidad === %%

% ==========================================================
% ω_low = Pérdida de inmunidad más lenta
% ==========================================================
omega_low.A16  = 0.9 .* omega.A16; % Grupo A - HPV 16
omega_low.A18  = 0.9 .* omega.A18; % Grupo A - HPV 18

omega_low.B16  = 0.9 .* omega.B16; % Grupo B - HPV 16
omega_low.B18  = 0.9 .* omega.B18; % Grupo B - HPV 18

omega_low.C16  = 0.9 .* omega.C16; % Grupo C - HPV 16
omega_low.C18  = 0.9 .* omega.C18; % Grupo C - HPV 18

omega_low.D16  = 0.9 .* omega.D16; % Grupo B - HPV 16
omega_low.D18  = 0.9 .* omega.D18; % Grupo B - HPV 18

% ==========================================================
% ω_high = Pérdida de inmunidad más lenta
% ==========================================================
omega_high.A16  = 1.1 .* omega.A16; % Grupo A - HPV 16
omega_high.A18  = 1.1 .* omega.A18; % Grupo A - HPV 18

omega_high.B16  = 1.1 .* omega.B16; % Grupo B - HPV 16
omega_high.B18  = 1.1 .* omega.B18; % Grupo B - HPV 18

omega_high.C16  = 1.1 .* omega.C16; % Grupo C - HPV 16
omega_high.C18  = 1.1 .* omega.C18; % Grupo C - HPV 18

omega_high.D16  = 1.1 .* omega.D16; % Grupo B - HPV 16
omega_high.D18  = 1.1 .* omega.D18; % Grupo B - HPV 18

%% === Paso 5: Estructurar omega por Gurpo y Genotipo === %%
% Sin booster A y C
% Con booster B y D
% omega = escenario base
% Analisis de sensibilidad dentro de cada escenario: omega_low, omega y omega_high.

Omega_Mujeres_HPV16 = [
    omega_low.A16(1) omega.A16(1) omega_high.A16(1); % alpha1 =  0.01
    omega_low.A16(2) omega.A16(2) omega_high.A16(2); % alpha2 =  0.05
    
    omega_low.B16(1) omega.B16(1) omega_high.B16(1); % alpha1 =  0.01
    omega_low.B16(2) omega.B16(2) omega_high.B16(2)  % alpha2 =  0.05
];

Omega_Mujeres_HPV18 = [
    omega_low.A18(1) omega.A18(1) omega_high.A18(1); % alpha1 =  0.01
    omega_low.A18(2) omega.A18(2) omega_high.A18(2); % alpha2 =  0.05

    omega_low.B18(1) omega.B18(1) omega_high.B18(1); % alpha1 =  0.01
    omega_low.B18(2) omega.B18(2) omega_high.B18(2)  % alpha2 =  0.05
];

Omega_Ninnas_HPV16 = [
    omega_low.C16(1) omega.C16(1) omega_high.C16(1); % alpha1 =  0.01
    omega_low.C16(2) omega.C16(2) omega_high.C16(2); % alpha2 =  0.05

    omega_low.D16(1) omega.D16(1) omega_high.D16(1); % alpha1 =  0.01
    omega_low.D16(2) omega.D16(2) omega_high.D16(2)  % alpha2 =  0.05
];

Omega_Ninnas_HPV18 = [
    omega_low.C18(1) omega.C18(1) omega_high.C18(1); % alpha1 =  0.01
    omega_low.C18(2) omega.C18(2) omega_high.C18(2); % alpha2 =  0.05

    omega_low.D18(1) omega.D18(1) omega_high.D18(1); % alpha1 =  0.01
    omega_low.D18(2) omega.D18(2) omega_high.D18(2)  % alpha2 =  0.05
];

%% === Paso 6: Guardar datos === %%
% 
omegas = Omega_Mujeres_HPV16;
save("BD_omegas.mat", "omegas")

save("k_8Grupos.mat", "K")



 %% FIN %%