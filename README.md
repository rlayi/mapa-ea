# Dónde se enseña arte en Chile · mapa v0.1

Mapa de lo que las bases públicas registran sobre la educación artística en Chile, y de lo que no registran. Forma parte del Observatorio de [robertolayi.art](https://robertolayi.art/#observatorio). Base cartográfica: OpenStreetMap.

    datos/                    lo que se edita a mano
      valores_regiones.csv    una fila por región, una columna por capa
      capas.json              título, lectura, límite, fuente y año de cada capa (ES, EN, PT)
      escuelas.csv            la escribe el programa; no se edita
    programa/construir.py     arma y controla los datos
    docs/                     lo que se publica
    .github/workflows/        la actualización mensual

Las instrucciones para publicar y mantener el mapa están en [GUIA.md](GUIA.md).

## Créditos

- Fondo: © colaboradores de OpenStreetMap, licencia ODbL.
- Límites regionales: Biblioteca del Congreso Nacional, vía [fcortes/Chile-GeoJSON](https://github.com/fcortes/Chile-GeoJSON), simplificados.
- Catastro 2021, Puntos de Cultura y Registro de Agentes Culturales: Ministerio de las Culturas, vía Data Cultura (2026), *Atlas cultural de Chile*, https://datacultura.org/atlas/, CC BY 4.0.
- Escuelas: directorio oficial del Ministerio de Educación.
- La fuente de cada capa figura en el propio mapa.
