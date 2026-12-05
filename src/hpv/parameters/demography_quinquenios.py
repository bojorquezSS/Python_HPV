"""Tablas demográficas por quinquenio (México, 2016–2040).

Transcripción literal de cuatro tablas facilitadas por la usuaria:
    población y defunciones, por sexo y quinquenio de 15 a 49 años.
Los subtotales se preservan tal como fueron proporcionados, incluso cuando
no coinciden con la suma de los siete grupos. No se interpolan datos ni se
alteran las series demográficas utilizadas por otros modelos.

Unidades: personas (población) y defunciones/año (defunciones).
"""
from __future__ import annotations

from typing import Literal

QUINQUENIOS = ("15-19", "20-24", "25-29", "30-34", "35-39", "40-44", "45-49")
ANIOS = tuple(range(2016, 2041))

# Tabla original: poblacion femenina por quinquenio.
POBLACION_FEMENINA = {
    2016: (5666681, 5595305, 5270719, 4839056, 4471878, 4265596, 3757511),
    2017: (5670370, 5577115, 5334712, 4902679, 4505826, 4308448, 3854661),
    2018: (5665627, 5561170, 5394519, 4965833, 4555120, 4336383, 3951283),
    2019: (5647119, 5556576, 5442117, 5028763, 4616369, 4355421, 4042905),
    2020: (5618427, 5563996, 5469917, 5093463, 4683563, 4371237, 4120099),
    2021: (5589928, 5576853, 5475466, 5162202, 4750981, 4391928, 4176773),
    2022: (5571193, 5586722, 5467669, 5233563, 4819107, 4428573, 4219707),
    2023: (5564568, 5585055, 5459302, 5299979, 4887520, 4481896, 4252152),
    2024: (5564987, 5567936, 5459620, 5352822, 4954478, 4546015, 4275120),
    2025: (5563771, 5540050, 5470611, 5385792, 5023257, 4616724, 4296374),
    2026: (5552393, 5511932, 5486090, 5396425, 5096370, 4689057, 4324084),
    2027: (5525315, 5492831, 5497011, 5391419, 5169607, 4759595, 4364120),
    2028: (5483373, 5485488, 5495399, 5383558, 5235410, 4827383, 4417170),
    2029: (5431776, 5485329, 5478246, 5383713, 5287422, 4893477, 4480686),
    2030: (5374631, 5483941, 5450482, 5394218, 5319718, 4961344, 4550676),
    2031: (5312014, 5472950, 5422686, 5409248, 5330078, 5033617, 4622365),
    2032: (5246424, 5446824, 5404045, 5420025, 5325222, 5106216, 4692434),
    2033: (5186298, 5406277, 5397243, 5418718, 5317800, 5171697, 4759970),
    2034: (5133152, 5356306, 5397694, 5402299, 5318515, 5223755, 4825998),
    2035: (5085738, 5300830, 5397017, 5375532, 5329602, 5256483, 4893901),
    2036: (5049834, 5239803, 5386862, 5348759, 5345238, 5267615, 4966238),
    2037: (5021076, 5175645, 5361713, 5330970, 5356674, 5263730, 5038932),
    2038: (4987097, 5116709, 5322242, 5324783, 5356115, 5257274, 5104592),
    2039: (4945825, 5064531, 5273366, 5325673, 5340532, 5258801, 5156962),
    2040: (4898899, 5017895, 5218984, 5325395, 5314632, 5270513, 5190193),
}

# Subtotales publicados, conservados aun si difieren de la suma.
SUBTOTALES_POBLACION_FEMENINA = {
    2016: 33866746,
    2017: 34153811,
    2018: 34429935,
    2019: 34689270,
    2020: 34920702,
    2021: 35124131,
    2022: 35326534,
    2023: 35530472,
    2024: 35720978,
    2025: 35896579,
    2026: 36056351,
    2027: 36199898,
    2028: 36327781,
    2029: 36440649,
    2030: 36535010,
    2031: 36602958,
    2032: 36641190,
    2033: 36658003,
    2034: 36657719,
    2035: 36639103,
    2036: 36604349,
    2037: 36548740,
    2038: 36468812,
    2039: 36365690,
    2040: 36236511,
}

# Tabla original: poblacion masculina por quinquenio.
POBLACION_MASCULINA = {
    2016: (5856871, 5717243, 5219451, 4460883, 3886550, 3798677, 3455758),
    2017: (5847759, 5695497, 5306007, 4578924, 3916967, 3795996, 3520792),
    2018: (5841073, 5682576, 5391800, 4702952, 3981552, 3784661, 3578399),
    2019: (5830645, 5689112, 5466531, 4822898, 4080232, 3771912, 3631232),
    2020: (5800500, 5693496, 5503809, 4925727, 4187381, 3756220, 3654698),
    2021: (5763717, 5693919, 5503760, 5018364, 4300836, 3756126, 3660792),
    2022: (5763955, 5710773, 5507881, 5120136, 4430204, 3794895, 3660927),
    2023: (5768790, 5704248, 5499947, 5207911, 4552871, 3859698, 3652673),
    2024: (5793558, 5691607, 5506338, 5283735, 4674631, 3960894, 3650102),
    2025: (5800343, 5656169, 5511989, 5327054, 4785031, 4077163, 3649406),
    2026: (5813325, 5643860, 5530334, 5349451, 4892764, 4203009, 3663616),
    2027: (5776564, 5619715, 5525401, 5337511, 4984087, 4323461, 3699570),
    2028: (5755849, 5641484, 5529749, 5335822, 5076539, 4452490, 3772873),
    2029: (5692954, 5649132, 5501360, 5327157, 5137246, 4562674, 3865470),
    2030: (5629599, 5659768, 5467789, 5329387, 5173171, 4662880, 3971533),
    2031: (5572848, 5666238, 5446152, 5338741, 5188275, 4764322, 4094965),
    2032: (5505660, 5647273, 5435179, 5339524, 5179122, 4855805, 4215714),
    2033: (5428826, 5597105, 5433348, 5324988, 5162793, 4931472, 4327959),
    2034: (5387709, 5561213, 5460605, 5314542, 5168066, 5002381, 4444074),
    2035: (5336976, 5503217, 5475786, 5287222, 5173967, 5041937, 4545625),
    2036: (5304703, 5449239, 5487063, 5274074, 5193899, 5064571, 4653829),
    2037: (5271861, 5375393, 5464705, 5264793, 5199052, 5061696, 4746558),
    2038: (5216848, 5299323, 5418483, 5267085, 5190274, 5051453, 4825778),
    2039: (5185157, 5251769, 5377375, 5290245, 5177064, 5054681, 4894107),
    2040: (5137797, 5204630, 5329063, 5313444, 5160485, 5071389, 4943240),
}

# Subtotales publicados, conservados aun si difieren de la suma.
SUBTOTALES_POBLACION_MASCULINA = {
    2016: 32395433,
    2017: 32661942,
    2018: 32963013,
    2019: 33292562,
    2020: 33521831,
    2021: 33697514,
    2022: 33988771,
    2023: 34246138,
    2024: 34560865,
    2025: 34807155,
    2026: 35096359,
    2027: 35266309,
    2028: 35564806,
    2029: 35735993,
    2030: 35894127,
    2031: 36071541,
    2032: 36178277,
    2033: 36206491,
    2034: 36338590,
    2035: 36364730,
    2036: 36427378,
    2037: 36384058,
    2038: 36269244,
    2039: 36230398,
    2040: 36160048,
}

# Tabla original: defunciones femeninas por quinquenio.
DEFUNCIONES_FEMENINAS = {
    2016: (3301, 4519, 5069, 5455, 6319, 8250, 10657),
    2017: (3387, 4571, 5303, 5799, 6644, 8522, 10919),
    2018: (3292, 4606, 5546, 6106, 6921, 8719, 11224),
    2019: (3326, 4743, 5758, 6300, 7079, 8801, 11531),
    2020: (3302, 5311, 7429, 8950, 10222, 13081, 19180),
    2021: (3202, 5276, 7744, 9763, 11840, 14104, 20798),
    2022: (2957, 4370, 5356, 6140, 6913, 8309, 11167),
    2023: (2897, 4279, 5239, 6088, 6876, 8266, 11057),
    2024: (2831, 4163, 5120, 5994, 6807, 8210, 10888),
    2025: (2774, 4054, 5023, 5890, 6758, 8175, 10742),
    2026: (2705, 3945, 4921, 5753, 6700, 8121, 10604),
    2027: (2635, 3856, 4824, 5616, 6646, 8072, 10511),
    2028: (2559, 3773, 4710, 5481, 6572, 8007, 10436),
    2029: (2484, 3700, 4592, 5364, 6484, 7948, 10389),
    2030: (2406, 3625, 4469, 5258, 6366, 7885, 10347),
    2031: (2331, 3547, 4356, 5159, 6229, 7834, 10306),
    2032: (2259, 3460, 4258, 5054, 6080, 7775, 10253),
    2033: (2192, 3368, 4171, 4939, 5940, 7705, 10197),
    2034: (2129, 3274, 4088, 4812, 5815, 7610, 10133),
    2035: (2070, 3181, 4006, 4683, 5704, 7484, 10077),
    2036: (2020, 3088, 3918, 4562, 5595, 7331, 10028),
    2037: (1973, 2997, 3818, 4454, 5483, 7165, 9971),
    2038: (1923, 2912, 3711, 4359, 5357, 7005, 9898),
    2039: (1871, 2831, 3603, 4267, 5218, 6863, 9796),
    2040: (1819, 2756, 3494, 4175, 5076, 6736, 9655),
}

# Subtotales publicados, conservados aun si difieren de la suma.
SUBTOTALES_DEFUNCIONES_FEMENINAS = {
    2016: 43570,
    2017: 45145,
    2018: 46414,
    2019: 47538,
    2020: 67475,
    2021: 72727,
    2022: 45212,
    2023: 44702,
    2024: 44013,
    2025: 43416,
    2026: 42749,
    2027: 42160,
    2028: 41538,
    2029: 40961,
    2030: 40356,
    2031: 39762,
    2032: 39139,
    2033: 38512,
    2034: 37861,
    2035: 37205,
    2036: 36542,
    2037: 35861,
    2038: 35165,
    2039: 34449,
    2040: 33711,
}

# Tabla original: defunciones masculinas por quinquenio.
DEFUNCIONES_MASCULINAS = {
    2016: (7559, 14044, 17598, 17387, 16534, 18103, 19845),
    2017: (9941, 17159, 20756, 19930, 18087, 19203, 20982),
    2018: (8571, 16643, 22038, 22022, 19695, 19961, 21559),
    2019: (8507, 16638, 22445, 22745, 20357, 20123, 22181),
    2020: (8371, 17710, 28456, 31764, 30597, 31097, 40116),
    2021: (8274, 18070, 29364, 35110, 33964, 32334, 40387),
    2022: (7659, 16228, 22619, 24549, 22417, 20023, 21606),
    2023: (7635, 16220, 22633, 24950, 22983, 20367, 21417),
    2024: (7603, 16140, 22665, 25220, 23463, 20791, 21182),
    2025: (7572, 16036, 22723, 25348, 23918, 21300, 21025),
    2026: (7513, 15941, 22763, 25321, 24319, 21798, 20960),
    2027: (7423, 15893, 22754, 25213, 24653, 22270, 21053),
    2028: (7300, 15880, 22662, 25081, 24872, 22663, 21270),
    2029: (7159, 15877, 22493, 24985, 24969, 22993, 21607),
    2030: (7008, 15850, 22294, 24907, 24912, 23274, 22005),
    2031: (6850, 15772, 22127, 24821, 24726, 23525, 22418),
    2032: (6696, 15626, 22035, 24684, 24470, 23708, 22799),
    2033: (6546, 15428, 21999, 24481, 24224, 23809, 23126),
    2034: (6393, 15195, 21981, 24215, 24030, 23806, 23394),
    2035: (6251, 14946, 21934, 23947, 23877, 23680, 23632),
    2036: (6138, 14686, 21824, 23734, 23729, 23445, 23848),
    2037: (6037, 14429, 21628, 23609, 23547, 23162, 24013),
    2038: (5927, 14190, 21369, 23554, 23310, 22891, 24101),
    2039: (5813, 13955, 21075, 23514, 23022, 22674, 24092),
    2040: (5690, 13745, 20762, 23437, 22725, 22494, 23954),
}

# Subtotales publicados, conservados aun si difieren de la suma.
SUBTOTALES_DEFUNCIONES_MASCULINAS = {
    2016: 111070,
    2017: 126058,
    2018: 130489,
    2019: 132996,
    2020: 188111,
    2021: 197503,
    2022: 135101,
    2023: 136205,
    2024: 137064,
    2025: 137922,
    2026: 138615,
    2027: 139259,
    2028: 139728,
    2029: 140083,
    2030: 140250,
    2031: 140239,
    2032: 140018,
    2033: 139613,
    2034: 139014,
    2035: 138267,
    2036: 137404,
    2037: 136425,
    2038: 135342,
    2039: 134145,
    2040: 132807,
}

# Diccionarios de consulta sin duplicación de los datos originales.
_TABLAS = {
    ("femenino", "poblacion"): POBLACION_FEMENINA,
    ("masculino", "poblacion"): POBLACION_MASCULINA,
    ("femenino", "defunciones"): DEFUNCIONES_FEMENINAS,
    ("masculino", "defunciones"): DEFUNCIONES_MASCULINAS,
}
_SUBTOTALES = {
    ("femenino", "poblacion"): SUBTOTALES_POBLACION_FEMENINA,
    ("masculino", "poblacion"): SUBTOTALES_POBLACION_MASCULINA,
    ("femenino", "defunciones"): SUBTOTALES_DEFUNCIONES_FEMENINAS,
    ("masculino", "defunciones"): SUBTOTALES_DEFUNCIONES_MASCULINAS,
}

# Comprueba que sexo, magnitud, año y quinquenio pertenecen al dominio.
def _validar(sexo: str, magnitud: str, anio: int, quinquenio: str | None = None) -> None:
    if (sexo, magnitud) not in _TABLAS:
        raise ValueError("Usar sexo='femenino' o 'masculino', magnitud='poblacion' o 'defunciones'.")
    if anio not in ANIOS:
        raise ValueError("Año fuera de 2016–2040.")
    if quinquenio is not None and quinquenio not in QUINQUENIOS:
        raise ValueError(f"Quinquenio desconocido: {quinquenio!r}.")

# Recupera el valor absoluto de un quinquenio, sin normalizar.
def obtener_valor(sexo: str, magnitud: str, anio: int, quinquenio: str) -> int:
    _validar(sexo, magnitud, anio, quinquenio)
    return _TABLAS[(sexo, magnitud)][anio][QUINQUENIOS.index(quinquenio)]

# Suma los siete quinquenios de una tabla y año especificados.
def total_calculado(sexo: str, magnitud: str, anio: int) -> int:
    _validar(sexo, magnitud, anio)
    return sum(_TABLAS[(sexo, magnitud)][anio])

# Consulta el subtotal exactamente como aparece en la tabla aportada.
def subtotal_reportado(sexo: str, magnitud: str, anio: int) -> int:
    _validar(sexo, magnitud, anio)
    return _SUBTOTALES[(sexo, magnitud)][anio]

# Detecta discrepancias entre subtotales proporcionados y sumas por quinquenios.
def validar_subtotales() -> dict[tuple[str, str], list[dict[str, int]]]:
    diferencias = {}
    for clave, tabla in _TABLAS.items():
        diferencias[clave] = []
        for anio in ANIOS:
            calculado = sum(tabla[anio])
            reportado = _SUBTOTALES[clave][anio]
            if calculado != reportado:
                diferencias[clave].append({
                    "anio": anio,
                    "calculado": calculado,
                    "reportado": reportado,
                    "diferencia": calculado - reportado,
                })
    return diferencias

# Valida la cobertura temporal, quinquenios, tipos enteros y no negatividad.
def validar_estructura() -> None:
    for clave, tabla in _TABLAS.items():
        if set(tabla) != set(ANIOS):
            raise AssertionError(f"Años incompletos en {clave}.")
        for anio in ANIOS:
            fila = tabla[anio]
            if len(fila) != len(QUINQUENIOS) or any(type(v) is not int or v < 0 for v in fila):
                raise AssertionError(f"Fila inválida en {clave}, {anio}.")
            subtotal = _SUBTOTALES[clave][anio]
            if type(subtotal) is not int or subtotal < 0:
                raise AssertionError(f"Subtotal inválido en {clave}, {anio}.")


if __name__ == "__main__":
    validar_estructura()
    diferencias = validar_subtotales()
    for clave, casos in diferencias.items():
        print(f"{clave}: {len(casos)} discrepancia(s) entre suma y subtotal")
        for caso in casos:
            print("  ", caso)
