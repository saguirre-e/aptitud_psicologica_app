# CePSO · Evaluación de aptitud psicológica

Prototipo de escritorio para el Centro Preventivo de Salud Ocupacional (CePSO).
Registra la evaluación psicológica de las habilitaciones que solicita el
Departamento de Desarrollo Humano, aplica la propagación del árbol de aptitud y
emite el certificado de aptitud psicológica.

Es un prototipo provisorio: sirve para validar la lógica y las pantallas con el
equipo de psicólogos antes de migrar a una plataforma web (APEX). La
especificación funcional está en `..\documentacion\Especificacion_CePSO.md`.

## Uso

```
py main.py
```

Al compilar con PyInstaller queda `dist\AptitudPsicologica.exe`. La aplicación
usa su propia carpeta de datos y **nunca lee ni escribe en la carpeta de
Medicina**:

| Archivo / carpeta | Contenido |
|---|---|
| `aptitud_psico.db` | evaluaciones, seguimientos, eventos y datos del profesional |
| `empleados_snapshot.db` | padrón mensual (solo lectura), copia del que genera `carga_empleados` |
| `certificados/` | certificados PDF emitidos |
| `adjuntos/` | documentación adjunta a cada evaluación |
| `backups/` | respaldo diario de la base, retención 30 días |
| `psico.ini` | opcional: rutas alternativas de la base y del padrón |

Las rutas se resuelven junto al ejecutable (o a la raíz del proyecto en
desarrollo). `psico.ini` permite apuntar la base y el padrón a otra carpeta sin
recompilar.

## El árbol de aptitud

```
ATJ2 -> ATJ1 -> ATO ┐
                    ├-> PT15 -> BT2 -> BT1 -> ATA -> MTA -> Izaje
MTJ2 -> MTJ1 -> MTO ┘
```

* El **verde** (apto) propaga hacia abajo: lo que exige menos requisitos queda apto.
* El **rojo** (no apto) propaga hacia arriba: lo que exige más tampoco es apto.
* Lo que no alcanza ninguna propagación queda **indeterminado**: si mañana se
  pide esa habilitación, hay que evaluar de nuevo.
* Un verde arriba de un rojo es contradictorio: la aplicación lo impide y pide
  quitar la marca que lo provoca.
* Sólo se guardan las marcas explícitas; el resto se recalcula.

## Pantallas

1. **Identificación**: búsqueda por legajo o DNI en el padrón, carga manual para
   ingresantes, fecha de la entrevista y evaluaciones anteriores de la persona.
2. **Evaluación**: a la izquierda, las habilitaciones que pidió Desarrollo
   Humano (PT15 e Izaje abren su lista); a la derecha, el árbol de resultados con
   clic verde → rojo → sin marcar.
3. **Resultado y certificado**: resultado por habilitación solicitada,
   indicaciones (van al certificado), observaciones internas, observaciones
   confidenciales, seguimiento, adjuntos y emisión del PDF.
4. **Historial**: evaluaciones y eventos juntos, con filtros combinables por
   texto, estado, habilitación, seguimiento y descartadas/eliminadas. Permite
   abrir, rectificar, reutilizar resultados, eliminar y restaurar.

## Estados de una evaluación

`PENDIENTE` · `AUSENTE` · `CERRADA` · `DESCARTADA` (rectificada) · `ELIMINADA`.

El ausente se registra para la métrica de presentismo y no genera certificado.
Para cerrar, todas las habilitaciones solicitadas tienen que tener resultado; si
falta algo queda pendiente.

## Certificado

Se emite por lo solicitado, en el orden del árbol, con A/NA por habilitación,
vigencia y vencimiento (TcT 24 meses, PT15 36, Izaje 12 —a confirmar con
Desarrollo Humano—), indicaciones y firma con nombre y matrícula. El No Apto se
informa igual.

## Datos y respaldo

El borrado es lógico: la evaluación queda como eliminada y se puede restaurar.
La base se respalda al iniciar en `backups/`, con retención de 30 días. Los
adjuntos **no** se incluyen en el respaldo de la base: viven en `adjuntos/`.

## Estructura

```
main.py                  entrada
config/settings.py       rutas, colores y tipografías
dominio/catalogo.py      árbol, habilitaciones informadas, propagación, vigencias
database/db.py           esquema y acceso a datos
database/snapshot_loader.py  lectura del padrón
reports/certificado_pdf.py   certificado PDF
ui/                      ventana, pestañas y diálogos
docs/                    notas y capturas
```

## Pendientes con Desarrollo Humano

Los supuestos que hay que validar están listados en la especificación funcional
(secciones 12 y 13). Los principales: vigencia de PT15 (36 contra 24 de
Medicina), si la solicitud incluye el rol, desde cuándo corre la vigencia, si el
No Apto va en el certificado y qué documento aceptan en el legajo.
