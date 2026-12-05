%% Figuras - BOSS - 26/11/2024 %%% 

% Convierte un color hexadecimal a RGB normalizado (0-1)
function rgb = F_hex2rgb(hex)
    hex = hex(2:end);  % Quitar el '#' inicial
    r = hex2dec(hex(1:2)) / 255;
    g = hex2dec(hex(3:4)) / 255;
    b = hex2dec(hex(5:6)) / 255;
    rgb = [r, g, b];
end