%% SBS - 10/05/2026

% IDEAS:
%   1) Autoajustar K, para mejorar resultados?
%   2) Modelar por trozos?
%   3) Modelar aumento de anticuerpos, para estimar efecto del boost del
%   mes 60. (Suponer mes 0 de las niñas (grupos CyD) aprox 0.

% Base de datos INSP
% Grupos:
% Rando de edad: 
%  I) 18-24 años
%     A) Esquema de vacunación: 0, 1,  6
%     B) Esquema de vacunación: 0, 6, 60
%  II) 9-10 años
%     C) Esquema de vacunación: 0, 1,  6
%     D) Esquema de vacunación: 0, 6, 60
% Los 4 grupos tienen anticuerpos de HPV 16 y 18.

close all
clear
clc

%% Paso 1: Carga de Datos %%

load('BD_params.mat');

% Lista de grupos
grupos = {'A16','A18','B16','B18','C16','C18','D16','D18'};

% Necesarios
meses = 150;
t = 7:1:meses; 
ta = t/12;

% ===============================
% Punto de crucen
% ===============================

% A) por EU/ml 
% R491 - 7–64 EU/mL % Rango de anticuerpos naturales observados experimentalmente
% R492 - 14.6 EU/mL % Nivel asociado con una reducción del riesgo relativo de reinfección cercana al 30–36% respecto a individuos seronegativos.

protect.Up   = 64;   % Rango superior 
protect.Nat  = 14.6; % Corresponde al orden de magnitud de inmunidad natural, asociada únicamente con protección parcial
protect.Down = 7;    % Rango inferior 

% B) La protección se pierde cuando los anticuerpos bajan al n% del nivel máximo. 
%    1%: 0.01 → aún más conservador. 
%    5%: 0.05 → más conservador.
alpha.p1 = 0.01; % 1% del nivel maximo de anticuerpos.
alpha.p5 = 0.05; % 5% del nivel maximo de anticuerpos.
% alpha = protec.Nat/GTM.A16(2); 

for i = 1:length(grupos)

    g = grupos{i};

    % Valor máximo de anticuerpos - Celdas uno o dos.
    maxGTM = max(GTM.(g)(1:2));

    % Umbrales automáticos
    protect.alpha1.(g) = alpha.p1 * maxGTM;
    protect.alpha5.(g) = alpha.p5 * maxGTM;

end


%% Paso 2: Modelo de caida de anticuerpos %%
% Modelo GTM
 % modelo  =  PicoGTM  *exp(-K    * t_Pico); 
  % El modelo no es de ajuste fino, es de representación estructural.
  % Solo representa la tendencia global de pérdida de anticuerpos.

% C/D comienzan sus mediciones en 7 meses, sin medición basal ficticia.
% P es el GTM del mes 7; todas las curvas usan el calendario del estudio.
% HPV 16
model.A16 = GTM.A16(2)*exp(-K.A16*(t-t_peak)); % Con medición en tiempo 0
model.B16 = GTM.B16(2)*exp(-K.B16*(t-t_peak)); % Con medición en tiempo 0 y con booster
model.C16 = GTM.C16(1)*exp(-K.C16*(t-t_peak)); % Sin tiempo 0
model.D16 = GTM.D16(1)*exp(-K.D16*(t-t_peak)); % Sin tiempo 0 y con booster

% HPV 18
model.A18 = GTM.A18(2)*exp(-K.A18*(t-t_peak)); % Con medición en tiempo 0
model.B18 = GTM.B18(2)*exp(-K.B18*(t-t_peak)); % Con medición en tiempo 0 Y booster
model.C18 = GTM.C18(1)*exp(-K.C18*(t-t_peak));
model.D18 = GTM.D18(1)*exp(-K.D18*(t-t_peak)); % Booster


%% Paso 3: Cruce caida anticuerpos y inmunidad natural %%

% HPV 16
t_cross.A16 = t_peak + (1/K.A16) * log(GTM.A16(2) / protect.alpha1.A16);
t_cross.B16 = t_peak + (1/K.B16) * log(GTM.B16(2) / protect.alpha1.B16);
t_cross.C16 = t_peak + (1/K.C16) * log(GTM.C16(1) / protect.alpha1.C16);
t_cross.D16 = t_peak + (1/K.D16) * log(GTM.D16(1) / protect.alpha1.D16);

% HPV 18
t_cross.A18 = t_peak + (1/K.A18) * log(GTM.A18(2) / protect.alpha.A18);
t_cross.B18 = t_peak + (1/K.B18) * log(GTM.B18(2) / protect.alpha.B18);
t_cross.C18 = t_peak + (1/K.C18) * log(GTM.C18(1) / protect.alpha.C18);
t_cross.D18 = t_peak + (1/K.D18) * log(GTM.D18(1) / protect.alpha.D18);


%% Paso 4: Graficar %%

% Tamaño de:
e.tituxy = 16;  % Titulo de ejes
e.ejesXY = 13;  % Numeros de los ejes
e.Leyend = 12;  % Leyendas
e.GroLin = 2;   % Lineas
e.GroMak = 6;   % Marcadores
e.tisubf = 14;  % Titulos de las subfiguras

% HPV 16 exportgraphics(gcf,'AntibodiesA16.pdf','ContentType','vector')

f_Graf_CaidaAnticuerpos('A16', 'A (HPV 16)', e, td.m, GTM, ICL, ICH, t, model,  protect, t_cross, [], [])
f_Graf_CaidaAnticuerpos('B16', 'B (HPV 16)', e, td.m, GTM, ICL, ICH, t, model,  protect, t_cross, 60, GTM.B16(5))
f_Graf_CaidaAnticuerpos('C16', 'grupo C (HPV 16)', e, td.n, GTM, ICL, ICH, t, model,  protect, t_cross, [], [])
f_Graf_CaidaAnticuerpos('D16', 'grupo D (HPV 16)', e, td.n, GTM, ICL, ICH, t, model,  protect, t_cross, [], [])


% % HPV 18

%% Paso 5: Guardar figuas %%
% exportgraphics(gcf,'Fig01_CaidaAnticuerposA16.pdf','ContentType','vector')
% exportgraphics(gcf,'Fig01_CaidaAnticuerposA16.png','Resolution',600)

% exportgraphics(gcf,'Fig02_CaidaAnticuerposB16.pdf','ContentType','vector')
% exportgraphics(gcf,'Fig02_CaidaAnticuerposB16.png','Resolution',600)

% exportgraphics(gcf,'AntibodiesA18.pdf','ContentType','vector')
% exportgraphics(gcf,'AntibodiesA18.png','Resolution',600)

 %% FIN %%
 
 
 
 
 
 
 
 
 
 
 
 
 