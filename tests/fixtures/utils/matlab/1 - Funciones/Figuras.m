%% SBS - 08/04/2026
% Figuras

%% Paso 5: Figuras- Preambulo %%

% =========================
% COLORES
% =========================

e.Color_S = f_hex2rgb('#1A66CC'); % Azul 
e.Color_V = f_hex2rgb('#2E7D32'); % Verde
e.Color_I = f_hex2rgb('#D91919'); % Rojo
e.Color_R = f_hex2rgb('#bb98de'); % Lila
e.Color_C = f_hex2rgb('#e75c4e'); % Rojo ladrillo

% =========================
% PARÁMETROS GRÁFICOS
% =========================
e.tituxy = 24; % Titulo de ejes
e.ejesXY = 14; % Numeros de los ejes
e.Leyend = 14; % Leyendas
e.GroLin =  2; % Lineas
e.tisubf = 14; % Titulos de las subfiguras

%% Ejes XY

ax = gca;
ax.YRuler.Exponent = 0;
ax.FontSize = e.ejesXY;
ax.Box = 'on';
ax.LineWidth = 2;

xlabel('Year','fontsize', e.tituxy)
ylabel('Population','fontsize', e.tituxy)
title(titles{1},'fontsize', e.tisubf)

 %% FIN %%



