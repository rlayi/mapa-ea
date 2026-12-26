# Guía del mapa

## 1. Publicarlo (una sola vez)

1. En github.com crea un repositorio **público** llamado `mapa-ea`.
2. **Add file → Upload files** y arrastra todo el contenido de esta carpeta. Las carpetas `.github` y los archivos que empiezan con punto suelen estar ocultos: en Mac se muestran con **Cmd + Shift + punto**. Si `.github` no sube, crea el archivo `.github/workflows/actualizar.yml` con **Add file → Create new file** y pega su contenido.
3. **Settings → Pages**: *Deploy from a branch*, rama `main`, carpeta `/docs`.
4. El mapa queda en `https://robertolayi.art/mapa-ea/`, porque tu dominio cubre también los otros repositorios de tu cuenta.
5. **Actions → Actualizar mapa → Run workflow**, para probar la descarga del Mineduc.
6. En Pages CMS, copia en la ficha **2a** los textos de `ficha-2a.txt`.

Para verlo antes en tu computador, abre una terminal en esta carpeta, escribe `python3 -m http.server -d docs` y entra a http://localhost:8000. Con doble clic en `index.html` no funciona.

## 2. Qué se actualiza solo

El día 2 de cada mes el programa entra a Datos Abiertos del Mineduc, busca el directorio del **año más nuevo** y rehace los puntos. No hay que cambiar direcciones cada año. Si el Mineduc cambia las columnas o el archivo llega incompleto, el programa se detiene, conserva lo publicado y GitHub te avisa por correo.

GitHub apaga las tareas programadas de un repositorio público tras 60 días sin cambios. Te avisa por correo, y se reactivan con un botón en **Actions**.

## 3. Qué se actualiza a mano

Abre `datos/valores_regiones.csv` en GitHub y pulsa el lápiz. En cada casillero va una de tres cosas:

| Escribe | Significa |
|---|---|
| un número | la cifra; `0` si el registro existe y no trae ninguno |
| `sd` | se buscó y no hay dato |
| `nb` | todavía no se busca |

No dejes casilleros vacíos: `sd` y `nb` son cosas distintas y el mapa las muestra distintas.

Al agregar cifras a una capa que no las tenía, completa en `datos/capas.json` su `fuente`, `url`, `anio` y `unidad`, y cambia la `lectura`, que hoy dice que falta. Si la fuente declara un total, agrega `"total": 123` y el programa comprobará la suma. Al guardar, el mapa se rearma solo en uno o dos minutos. Si algo está mal, aparece una cruz roja en **Actions** con la explicación.

## 4. Calendario

| Cuándo | Qué revisar | Dónde |
|---|---|---|
| Enero y julio | Museos | registromuseoschile.cl |
| Junio | Puntos de Cultura y los financiados del año | puntos.cultura.gob.cl |
| Septiembre | Déficit docente, si hay informe nuevo | eligeeducar.cl |
| Noviembre | Directorio de Espacios Culturales | cultura.gob.cl/redcultura |
| Cuando respondan | Nómina de escuelas artísticas | tu solicitud de transparencia |

## 5. Lo que sigue, en orden

1. **Escuelas artísticas.** El estudio del Mineduc *Análisis de planes y programas de establecimientos que desarrollan educación artística especializada* trae una tabla con el RBD de las 37: https://artistica.mineduc.cl/estudios/. Con ella el recuento pasa a ser un punto por escuela.
2. **Educación superior en artes** (SIES, base de matrícula por carrera).
3. **Cultores y fiestas** (SIGPA e IDE Patrimonio). Por comuna, nunca con la ubicación de una persona.
4. **Talleres y artistas educadores.** Catastros regionales como el de Atacama, y tu encuesta leída como síntoma, no como estadística.

## 6. Antes de difundirlo

- Consulta a la DIFROL (difrol.gob.cl) si un mapa web con los límites de Chile requiere autorización.
- El servidor de OpenStreetMap es gratuito y sirve para un sitio de visitas moderadas. No quites su crédito. Si el mapa llegara a tener mucho tráfico, hay que contratar otro servidor de fondos.
