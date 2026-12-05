function idx = z_modulo_color(k, e)

    idx = mod(k-1, numel(e.Colors)) + 1;

end