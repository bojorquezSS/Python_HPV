%% Convierte cobertura de vacunacion a tasa de vacunacion.

%   kf = Cobertura_a_Tasa(Xcov, T)

% Entradas:
%   Xcov : Cobertura de vacunacion expresada como proporcion [0,1].
%          Ejemplo: 90% de cobertura -> Xcov = 0.90
%
%   T    : Periodo en el que se alcanza la cobertura.
%          Debe estar expresado en anos si kf se requiere en 1/ano.

% Salida:
%   kf   : Tasa de vacunacion correspondiente [1/ano].

% Relacion:
%   Xcov = 1 - exp(-kf*T)

% Despejando:
%   kf = -ln(1-Xcov)/T


function k = F_Cobertura_a_Tasa(X, T)

    % Verificar coberturas
    if any(X(:) < 0) || any(X(:) >= 1)
        error('Los valores de X deben cumplir 0 <= X < 1.');
    end

    % Verificar tiempo
    if T <= 0
        error('T debe ser mayor que cero.');
    end


    % Conversión de cobertura a tasa
    k = -log(1 - X) ./ T;
    
    k(k == 0) = 0;

end


%% END %%

