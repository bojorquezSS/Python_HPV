# Utilidades compartidas: reorganización autorizada

## Archivos y alcance

src/hpv/utils/:
- __init__.py: exporta las operaciones numéricas y de colores, sin importar gráficos.
- vaccination.py: única implementación de coverage_to_rate.
- numerics.py: única implementación de matlab_round.
- colors.py: hex_to_rgb, color_index y select_color.
- plotting.py: FigureStyle, plotting_style, create_figure, configure_axes y save_figure.

No se crearon utils/metrics.py ni diagnostics.py/plotting.py de Tr0.
Escenarios, ecuaciones, condiciones iniciales, beta y demás funciones específicas
permanecen en sus módulos. Waning mantiene las conversiones mensuales/anuales
ya existentes; no se añadió una implementación paralela.

## Implementaciones trasladadas y reutilizadas

coverage_to_rate conserva exactamente función, argumentos, validaciones, mensajes,
fórmula -log(1-c)/T y retorno NumPy de la versión Python anterior.
hpv.models.tr0.vaccination.coverage_to_rate sigue disponible mediante reexportación:
es el mismo objeto función, no una copia ni una segunda fórmula.
Los siete escenarios siguen siendo propios de Tr0.

matlab_round conserva la función antes llamada _matlab_round en progression.
Se mantiene allí el alias _matlab_round para compatibilidad.
presentation_values de demography utiliza matlab_round(x,2), sustituyendo el
round2 interno duplicado. Su comparación con la función anterior es exacta.
Algoritmo: multiplicar por 10**decimals, sign*floor(abs(x)+0.5), dividir por escala.
No se usa np.round. Se conserva el comportamiento de punto flotante migrado,
sin una corrección nueva para números decimales no representables exactamente.

Los módulos numéricos no importan Matplotlib, cycler ni PIL y utils no importa
modelos. Por tanto, la extracción no introduce una dependencia circular.

## Correspondencia con MATLAB

- B2/F_Cobertura_a_Tasa.m → utils.vaccination.coverage_to_rate.
- main_BD_ParamRev2016_2040.m, llamadas round → utils.numerics.matlab_round.
- B2/F_hex2rgb.m y variantes z_hex2rgb.m → utils.colors.hex_to_rgb.
- 10 - Trs/z_modulo_color.m → utils.colors.color_index/select_color.
- 1 - Funciones/Figuras.m y bloques e.* → configuración explícita en utils.plotting.
- exportgraphics de ejemplos originales → save_figure, sólo por llamada explícita.

Las fórmulas MATLAB y las capturas anteriores no se modificaron.
tests/fixtures/utils/manifest.json registra los hashes anteriores/posteriores y
las copias exactas previas de los tres módulos consumidores y pyproject.toml.
También registra fuentes MATLAB y sus capturas verificadas.
Los manifiestos históricos de las etapas anteriores conservan sus hashes;
las pruebas enlazan esos registros con la nueva extracción autorizada.

## Colores y diferencias explícitas

hex_to_rgb acepta #RRGGBB, en mayúsculas o minúsculas, y devuelve una tupla RGB
con cada canal dividido por 255. No cambia las paletas existentes.
La validación de formato malformado es explícita (ValueError); MATLAB dependía
de sus errores de indexación/hex2dec. No se amplía a nombres CSS o #RGB.

MATLAB:
idx=mod(k-1,n)+1, con índices desde 1.
Python:
color_index(i,n), con índices desde 0.
Para reproducir k de MATLAB: color_index(k,n,index_base=1), o
color_index(k-1,n)+1. select_color aplica la misma convención al seleccionar
una entrada de la paleta. Se conservan los ciclos para índices negativos.
Paletas vacías e índices no enteros se rechazan explícitamente.
No se impone un color biológico universal ni se unifican las paletas distintas.

## Configuración gráfica sin efectos al importar

Matplotlib sólo se importa dentro de funciones que lo necesitan.
Importar hpv.utils.plotting no carga Matplotlib, crea figuras, selecciona backend,
modifica el RNG ni guarda archivos.

FigureStyle configura tamaño en pulgadas, fondo, tamaños de texto, anchos de
líneas/ejes, paleta y cuadrícula. Los valores predeterminados se inspiran en los
bloques de B2; no pretenden reproducir todas las figuras del proyecto.
plotting_style aplica rc_context temporal y restaura los ajustes también ante
excepciones. La selección de backend queda fuera y se rechaza en su argumento rc.
create_figure utiliza Figure directamente, sin registrar ventanas en pyplot.
configure_axes actúa sobre un Axes suministrado, preservando datos, límites,
títulos, etiquetas y escalas. scientific=False sólo se aplica a ScalarFormatter,
sin sustituir formateadores de ejes logarítmicos.

save_figure guarda únicamente la figura y ruta suministradas:
- formato inferido de extensión o indicado expresamente;
- dpi=600 por defecto, configurable, como los ejemplos PNG originales;
- PDF/SVG usan su renderizador vectorial; elementos rasterizados siguen siéndolo;
- transparencia y bbox configurables;
- no crea directorios, abre ventanas, muestra o cierra figuras automáticamente.

Esta etapa comprueba configuración y exportación, no equivalencia visual píxel
a píxel con MATLAB. Las gráficas epidemiológicas permanecen pendientes.

## Dependencias

NumPy sigue siendo la única dependencia numérica obligatoria.
pyproject.toml añade el extra plotting=[matplotlib>=3.7] y Matplotlib al extra test
para ejecutar las pruebas gráficas completas.
En el entorno de verificación se instaló Matplotlib 3.11.2.
Un entorno sin el extra gráfico puede importar y ejecutar parámetros y simulación.

## Ejemplos

~~~python
from hpv.utils import coverage_to_rate, matlab_round, hex_to_rgb, select_color

rate = coverage_to_rate(0.90, target_years=1)
rounded = matlab_round([-2.5, -0.5, 0.5, 2.5])  # [-3,-1,1,3]
rgb = hex_to_rgb("#6F574E")
color = select_color(("#FF0000", "#0000FF"), 2)  # Primer color; índice Python.

# Importación anterior preservada:
from hpv.models.tr0.vaccination import coverage_to_rate as compatible
assert compatible is coverage_to_rate
~~~

~~~python
from hpv.utils.plotting import (
    FigureStyle, plotting_style, create_figure, configure_axes, save_figure
)

style = FigureStyle(figsize=(8, 4), colors=("#1A66CC", "#D91919"))
with plotting_style(style):
    figure = create_figure(style)
    ax = figure.subplots()
    ax.plot([0, 1], [0, 1], label="Ejemplo")
    ax.set(xlabel="Tiempo", ylabel="Valor")
    ax.legend()
    configure_axes(ax, style)
# El guardado sólo se realiza si se solicita:
# save_figure(figure, "ejemplo.pdf")
# save_figure(figure, "ejemplo.png", dpi=300)
~~~

## Pruebas y resultado

Comando:
~~~powershell
.\.venv\Scripts\python.exe -B -m unittest discover -s tests -q
~~~

102 pruebas aprobadas, sin omisiones: 86 anteriores y 16 nuevas.

Las nuevas pruebas verifican:
- Función cobertura→tasa idéntica por AST a su implementación anterior, mismas
  firmas, tipos, valores y errores; reexportación del mismo objeto.
- Función de redondeo idéntica por AST, alias anterior, escalares/matrices,
  negativos/positivos, empates, decimales positivos/negativos y no mutación.
- Todos los resultados de presentación demográfica frente a la función anterior.
- Conversión de 256 combinaciones de canales, extremos y validación de formato.
- Ciclos de colores desde índices 0/1 y ciclos negativos.
- Importación de utilidades, parametrización y simulación en un proceso nuevo
  que bloquea Matplotlib/cycler/PIL y comprueba ausencia de efectos en el RNG.
- Figuras sin registro de ventanas y restauración de ajustes gráficos.
- Conservación de datos, límites y etiquetas al configurar ejes.
- Exportación real a PDF/PNG/SVG, resolución PNG, formato explícito,
  ausencia de creación de directorios y errores de argumentos.
- Hashes anteriores/nuevos y conservación de los originales MATLAB.

Las pruebas anteriores conservan su cobertura de las bases MATLAB y de Tr0.
No se identificaron cambios numéricos atribuibles a la reorganización.
