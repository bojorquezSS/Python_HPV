% Referencia numérica HPV: ejecuta copias locales, nunca escribe sobre los MAT originales.
% El directorio actual es esta carpeta nueva, seleccionada explícitamente por -batch.
Decaimiento_D_Anticuerpos
% Conserva todas las magnitudes de ajuste y protección, no solo la matriz A16/B16.
save('fit_reference.mat','p','lnA','K','A0','Ac','t_star','omega','omega_low','omega_high', ...
     'Omega_Mujeres_HPV16','Omega_Mujeres_HPV18','Omega_Ninnas_HPV16','Omega_Ninnas_HPV18','t1','t2');
BD_param
% Evalúa los bloques numéricos del graficador, sin ejecutar sus cruces HPV18 inválidos.
t = 7:150;
grupos = {'A16','A18','B16','B18','C16','C18','D16','D18'};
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



model.A16 = GTM.A16(2)*exp(-K.A16*(t-t_peak)); % Con medición en tiempo 0
model.B16 = GTM.B16(2)*exp(-K.B16*(t-t_peak)); % Con medición en tiempo 0 y con booster
model.C16 = GTM.C16(1)*exp(-K.C16*(t-t_peak)); % Sin tiempo 0
model.D16 = GTM.D16(1)*exp(-K.D16*(t-t_peak)); % Sin tiempo 0 y con booster

% HPV 18
model.A18 = GTM.A18(2)*exp(-K.A18*(t-t_peak)); % Con medición en tiempo 0
model.B18 = GTM.B18(2)*exp(-K.B18*(t-t_peak)); % Con medición en tiempo 0 Y booster
model.C18 = GTM.C18(1)*exp(-K.C18*(t-t_peak));
model.D18 = GTM.D18(1)*exp(-K.D18*(t-t_peak)); % Booster



t_cross.A16 = t_peak + (1/K.A16) * log(GTM.A16(2) / protect.alpha1.A16);
t_cross.B16 = t_peak + (1/K.B16) * log(GTM.B16(2) / protect.alpha1.B16);
t_cross.C16 = t_peak + (1/K.C16) * log(GTM.C16(1) / protect.alpha1.C16);
t_cross.D16 = t_peak + (1/K.D16) * log(GTM.D16(1) / protect.alpha1.D16);


% Cruces originales HPV16 únicamente; no se elige umbral para nuevos cruces HPV18.
save('curves_reference.mat','t','model','protect','t_cross','GTM','ICL','ICH','td','tf','t_peak');
disp('Referencia HPV corregida generada en carpeta aislada.');
