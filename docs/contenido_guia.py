"""Contenido de la Guía del psicólogo evaluador (CePSO).

Cada bloque es una tupla (operación, ...). Operaciones: h1, h2, h3, p, b, ul,
ol, nota, tabla, img, corte. Las imágenes viven en docs/img/.
"""

GUIA = [
    ("h1", "Guía del psicólogo evaluador"),
    ("p", "Evaluación de aptitud psicológica · Centro Preventivo de Salud "
          "Ocupacional (CePSO)"),
    ("p", "Versión del prototipo: diciembre de 2026"),
    ("nota", "Esta aplicación es un prototipo de trabajo. Su objetivo es "
             "ordenar y registrar la evaluación psicológica de las "
             "habilitaciones, no reemplazar el criterio del profesional ni la "
             "documentación que exige el procedimiento de Desarrollo Humano. "
             "Los puntos que dependen de definiciones pendientes están "
             "marcados como supuestos en la sección 12."),

    ("h2", "1 · Qué resuelve esta aplicación"),
    ("p", "Registra la evaluación psicológica de cada persona para las "
          "habilitaciones que Desarrollo Humano solicitó, emite el certificado "
          "de aptitud y deja el caso disponible para consulta posterior. La "
          "evaluación se organiza en cuatro pantallas, en el mismo orden en "
          "que se trabaja: identificar a la persona, marcar lo solicitado y el "
          "resultado, revisar y emitir el certificado, y consultar el "
          "historial."),
    ("p", "Qué incluye:"),
    ("ul", ["Identificación de la persona por legajo o DNI, con los datos del "
            "padrón de empleados o carga manual para ingresantes.",
            "Árbol de habilitaciones con la lógica de propagación de la "
            "aptitud, para no volver a evaluar lo que ya está definido.",
            "Estados de la evaluación: pendiente, ausente, cerrada, "
            "descartada y eliminada.",
            "Indicaciones que van al certificado y tres niveles de "
            "observaciones.",
            "Seguimiento por persona, con eventos y filtros propios.",
            "Certificado de aptitud en PDF, por lo solicitado.",
            "Historial con filtros combinables, rectificación y reutilización "
            "de resultados."]),
    ("p", "Qué queda fuera de esta etapa, por definición:"),
    ("ul", ["El cruce con la aplicación de Medicina: cada área trabaja sobre "
            "su propia base y se comunican por los medios actuales.",
            "La lectura del roster de Desarrollo Humano y la planificación de "
            "renovaciones.",
            "El tablero gerencial y los indicadores.",
            "La gestión de usuarios y permisos: en el prototipo todos los "
            "psicólogos del CePSO ven todos los casos."]),

    ("h2", "2 · Antes de empezar"),
    ("h3", "2.1 · Identificarse la primera vez"),
    ("p", "Al abrir la aplicación por primera vez, el sistema pide el nombre y "
          "la matrícula profesional. Esos datos quedan asociados al usuario de "
          "Windows con el que se inició sesión y se usan para firmar los "
          "certificados y para registrar quién cargó cada evaluación. En las "
          "aperturas siguientes no se vuelve a preguntar."),
    ("p", "Si hay un error en el nombre o en la matrícula, se corrige desde "
          "«Quién firma los certificados», en el encabezado. El cambio alcanza "
          "a los certificados que se emitan desde ese momento: los ya emitidos "
          "conservan los datos con los que se generaron."),
    ("h3", "2.2 · Dónde se guarda la información"),
    ("p", "Junto al ejecutable se crean cuatro elementos:"),
    ("ul", ["La base de datos, con las evaluaciones, los resultados y los "
            "seguimientos.",
            "La carpeta certificados, con un PDF por cada certificado emitido.",
            "La carpeta adjuntos, con la documentación que se sume a cada "
            "evaluación.",
            "La carpeta backups, con una copia de la base al iniciar la "
            "aplicación. Se conservan los últimos 30 días."]),
    ("nota", "Los adjuntos no entran en el respaldo automático, para no "
             "multiplicar su tamaño. Si se adjunta documentación importante, "
             "conviene respaldar la carpeta adjuntos por separado."),
    ("h3", "2.3 · De dónde salen los datos de las personas"),
    ("p", "El padrón de empleados se actualiza una vez por mes y la aplicación "
          "usa el mes más reciente anterior a la fecha de la evaluación. Si la "
          "persona no aparece —por ejemplo, un ingreso reciente— se usa «Carga "
          "manual» y se completan los datos a mano."),

    ("h2", "3 · Pantalla 1 · Identificación"),
    ("img", "01_identificacion.png",
     "Pantalla 1: datos de la persona e historial de solo lectura."),
    ("ol", ["Escribir el legajo o el DNI en el buscador y presionar «Por "
            "legajo o DNI». También se puede presionar Enter.",
            "Si la persona está en el padrón, los datos se completan solos y "
            "se indica de qué mes provienen.",
            "Revisar la fecha de la evaluación: es la fecha de la entrevista y "
            "es la que figurará en el certificado y desde la cual se calcula el "
            "vencimiento.",
            "Consultar el historial de la persona, al pie, antes de empezar."]),
    ("p", "El historial de esta pantalla es de solo lectura: muestra las "
          "evaluaciones y los eventos anteriores, con la fecha, el estado y las "
          "habilitaciones. Un doble clic abre el detalle. No permite abrir ni "
          "rectificar una evaluación: esas acciones están en la pantalla 4, "
          "para no confundir una carga nueva con una corrección."),
    ("p", "El estado de cada fila se lee por color: amarillo pendiente, rojo "
          "ausente, azul evento, gris descartada o eliminada, blanco cerrada."),

    ("corte"),
    ("h2", "4 · Pantalla 2 · Habilitaciones y árbol"),
    ("img", "02_arbol.png",
     "Pantalla 2: a la izquierda lo solicitado por Desarrollo Humano, a la "
     "derecha el resultado."),
    ("h3", "4.1 · Marcar lo que se solicitó"),
    ("p", "La columna izquierda muestra el árbol de doce nodos. Se hace clic en "
          "los nodos que Desarrollo Humano pidió evaluar: el nodo queda "
          "resaltado y el resultado aparece habilitado a la derecha. Los nodos "
          "no solicitados no se pueden marcar."),
    ("p", "Cuando el nodo agrupa más de una habilitación, al hacer clic se abre "
          "la lista debajo del árbol. PT15 tiene dos —Operador de Sala y "
          "Encargado de Operación de Retén— e Izaje seis —grúa, hidrogrúa, "
          "hidroelevador, puente grúa, autoelevador y minicargador—. Se tilda "
          "cada habilitación que se pidió y el nodo muestra cuántas van sobre "
          "el total, por ejemplo «Izaje + Minicargador 2/6»."),
    ("h3", "4.2 · Marcar el resultado"),
    ("p", "Cada clic en un nodo de la derecha recorre tres estados: verde "
          "(apto), rojo (no apto) y sin marcar. El cuarto clic vuelve al verde. "
          "La letra A o NA se muestra junto al nombre del nodo, para que el "
          "resultado no dependa solo del color."),
    ("h3", "4.3 · Cómo se propaga la aptitud"),
    ("p", "El árbol está ordenado de mayor a menor exigencia. Un resultado no "
          "queda solo en el nodo marcado: se propaga según dos reglas."),
    ("tabla", [["Resultado marcado", "Qué pasa en el árbol"],
               ["Apto (verde)", "Se propaga hacia abajo: todo lo que exige "
                                "menos queda apto."],
               ["No apto (rojo)", "Se propaga hacia arriba: todo lo que exige "
                                  "más queda no apto."],
               ["Sin marcar (gris)", "Queda indeterminado. Si más adelante se "
                                     "pide esa habilitación, hay que evaluarla."]]),
    ("p", "Un ejemplo: si se marca Apto en ATJ1, quedan aptos ATO y todo el "
          "tronco —PT15, BT2, BT1, ATA, MTA e Izaje—; ATJ2 queda gris, porque "
          "exige más que ATJ1 y no fue evaluado. Si en cambio se marca No apto "
          "en BT1, quedan no aptos BT2, PT15, ATO, ATJ1, ATJ2 y también MTJ1 y "
          "MTO, porque el tronco es común a las dos ramas."),
    ("p", "El verde que proviene de una propagación se muestra en un tono más "
          "claro. No es un resultado nuevo: es el mismo resultado visto desde "
          "otro nodo."),
    ("h3", "4.4 · Contradicciones"),
    ("p", "El árbol no admite combinaciones imposibles. Si se marca Apto en un "
          "nodo y después se intenta marcar No apto en uno que está por debajo, "
          "la aplicación avisa desde qué nodo viene la propagación y ofrece "
          "quitar la marca anterior. La regla es simple: si la persona es apta "
          "para lo más exigente, no puede ser no apta para lo menos exigente."),
    ("h3", "4.5 · Cerrar la evaluación"),
    ("p", "Al pie de la pantalla están las tres salidas:"),
    ("ul", ["Cerrar evaluación: exige que todos los nodos solicitados tengan "
            "resultado, propio o por propagación. Si falta alguno, la "
            "aplicación lo indica.",
            "Guardar como pendiente: deja el caso abierto, con lo que ya esté "
            "cargado. Es lo que se usa cuando falta una entrevista, un informe "
            "o una definición.",
            "Marcar ausente: se usa cuando la persona no se presentó. El caso "
            "queda registrado para la métrica de presentismo, sin resultados."]),
    ("nota", "Una evaluación ausente no puede tener resultado de aptitud: si "
             "no hubo evaluación, no hay aptitud. Si la persona llega más "
             "tarde, se cargan los resultados y se cierra la evaluación."),

    ("h2", "5 · Estados de una evaluación"),
    ("tabla", [["Estado", "Cuándo se usa", "Qué permite"],
               ["Pendiente", "Falta información o una definición.",
                "Completar y cerrar más adelante."],
               ["Ausente", "La persona no se presentó.",
                "Registrar el resultado de la convocatoria; no emite "
                "certificado."],
               ["Cerrada", "Todos los solicitados tienen resultado.",
                "Emitir el certificado y reutilizar resultados."],
               ["Descartada", "Se reemplazó por una rectificación.",
                "Consultar; restaurar si fue un error."],
               ["Eliminada", "Se dio de baja con un motivo.",
                "Consultar; restaurar si fue un error."]]),
    ("p", "El borrado es lógico: la evaluación eliminada deja de aparecer en el "
          "historial habitual, pero sus datos siguen en la base y se puede "
          "restaurar. Para verlas hay que tildar «Incluir descartadas y "
          "eliminadas»."),

    ("h2", "6 · Pantalla 3 · Resultado y certificado"),
    ("img", "03_resultado.png",
     "Pantalla 3: resultado por habilitación, indicaciones, observaciones y "
     "seguimiento."),
    ("p", "La columna izquierda resume el resultado de cada habilitación "
          "solicitada, con su letra. La derecha tiene tres bloques de texto y "
          "el seguimiento."),
    ("h3", "6.1 · Indicaciones"),
    ("p", "Son las únicas que se imprimen en el certificado. El botón «+ "
          "Seguimiento» inserta el texto de disponibilidad y comunicación "
          "abierta con el CePSO, que se usa cuando la persona queda en "
          "seguimiento. Se puede editar libremente y agregar otras "
          "indicaciones."),
    ("h3", "6.2 · Observaciones internas y confidenciales"),
    ("p", "Ninguna de las dos va al certificado. Las observaciones internas "
          "documentan el criterio, el motivo de una reevaluación o el resultado "
          "de los estudios. Las confidenciales son de uso exclusivo del CePSO: "
          "las ve cualquier psicólogo del equipo, no se comparten con otras "
          "áreas y no se incluyen en ningún documento que se entregue."),
    ("h3", "6.3 · Seguimiento"),
    ("p", "Tildar «Requiere seguimiento» no activa nada en ese momento: deja "
          "registrada la intención y la aplicación lo indica. El seguimiento se "
          "abre cuando se guarda la evaluación. Así, si se tilda por error y se "
          "destilda, no queda ningún registro. Cuando la persona ya tiene un "
          "seguimiento abierto, la pantalla lo informa con la fecha de "
          "apertura."),
    ("h3", "6.4 · Documentación adjunta"),
    ("p", "Se pueden adjuntar PDF, imágenes o documentos de Word a la "
          "evaluación: transcripciones, planillas de resultados, informes. "
          "Quedan guardados en la carpeta adjuntos, asociados a esa evaluación "
          "y visibles desde el historial. Mientras la evaluación no esté "
          "cerrada se pueden quitar."),

    ("h2", "7 · El certificado"),
    ("img", "04_certificado.png",
     "Certificado de aptitud psicológica: solo las habilitaciones solicitadas."),
    ("p", "El certificado se emite desde la pantalla 3, con el botón «Generar "
          "certificado». Se guarda en la carpeta certificados con el nombre de "
          "la persona y el número de evaluación, y se abre para imprimir."),
    ("p", "Contiene los datos personales, los datos laborales, la tabla de "
          "habilitaciones solicitadas con el resultado y la vigencia, las "
          "indicaciones y la firma con el nombre y la matrícula del "
          "profesional. No incluye las habilitaciones que no se solicitaron, "
          "aunque hayan quedado definidas por propagación, ni las "
          "observaciones."),
    ("p", "Vigencias aplicadas en esta versión:"),
    ("tabla", [["Habilitación", "Vigencia"],
               ["Trabajos con Tensión, todos los niveles", "24 meses"],
               ["PT15, Sala y EOR", "36 meses"],
               ["Izaje y Minicargador", "12 meses"]]),
    ("nota", "La vigencia de PT15 en 36 meses es un supuesto a confirmar con "
             "Desarrollo Humano: Medicina aplica 24 meses para la misma "
             "habilitación. Hasta que se defina, el certificado muestra lo que "
             "dice esta tabla."),

    ("h2", "8 · Seguimiento y eventos"),
    ("img", "06_evento.png", "Nuevo evento, con la opción de activar "
                             "seguimiento."),
    ("p", "El seguimiento es de la persona, no de la evaluación: una evaluación "
          "se cierra en un día y un acompañamiento puede durar meses. Por eso "
          "el caso sobrevive a la evaluación que lo originó y sigue abierto "
          "hasta que se registra el cierre."),
    ("p", "Un evento es cualquier registro que se agrega a la historia de la "
          "persona: una comunicación, una entrevista, un suceso que llegó por "
          "otra vía. Se carga desde el botón «Evento» del encabezado o desde la "
          "pantalla 3, y sirve para cualquier persona, tenga o no un "
          "seguimiento abierto. Si el evento amerita acompañamiento, se tilda "
          "«Activar seguimiento» y el caso queda abierto."),
    ("p", "Cuando el acompañamiento termina, se destilda «Requiere "
          "seguimiento» en la pantalla 3 y se guarda: el caso se cierra. El "
          "historial conserva todos los eventos y el cierre."),

    ("h2", "9 · Pantalla 4 · Historial"),
    ("img", "05_historial.png", "Historial: evaluaciones y eventos con filtros "
                                "combinables."),
    ("p", "Muestra evaluaciones y eventos en una sola tabla, ordenados por "
          "fecha. Los filtros se aplican solos, sin necesidad de confirmar:"),
    ("ul", ["Buscar: legajo, DNI, apellido o nombre.",
            "Estado: pendiente, ausente, cerrada, descartada o eliminada.",
            "Tipo: todo, evaluaciones o eventos.",
            "Habilitación: solo las que fueron solicitadas. Un resultado que "
            "llegó por propagación no aparece en este filtro, porque el filtro "
            "sirve para encontrar lo que se evaluó.",
            "Solo con seguimiento activo.",
            "Incluir descartadas y eliminadas."]),
    ("p", "Con una fila seleccionada se puede abrir la evaluación, "
          "rectificarla, reutilizar sus resultados, reabrirla, eliminarla con "
          "un motivo o restaurarla. «Reutilizar resultados» sirve cuando se "
          "pide una habilitación nueva que ya estaba cubierta por una "
          "evaluación anterior: genera un certificado nuevo con la fecha de "
          "vigencia original, sin necesidad de volver a evaluar."),

    ("h2", "10 · Reglas del catálogo"),
    ("p", "Los doce nodos y las habilitaciones que informa cada uno:"),
    ("tabla", [["Nodo", "Habilitaciones que informa"],
               ["ATJ2, ATJ1, ATO, ATA", "Trabajos con Tensión en Alta Tensión "
                                         "(ATJ2 y ATJ1 son jefes de trabajo; "
                                         "ATO, operario; ATA, auxiliar)"],
               ["MTJ2, MTJ1, MTO, MTA", "Trabajos con Tensión en Media Tensión "
                                        "(mismos roles)"],
               ["PT15", "PT15 · Operador de Sala y PT15 · Encargado de "
                        "Operación de Retén"],
               ["BT2, BT1", "Trabajos con Tensión en Baja Tensión (BT2, jefe "
                            "de trabajo; BT1, operario)"],
               ["Izaje + Minicargador", "Operación de Grúa, Hidrogrúa, "
                                        "Hidroelevador, Puente Grúa, "
                                        "Autoelevador y Minicargador"]]),
    ("p", "No forman parte de este catálogo el dron, la conducción de vehículos "
          "livianos y la conducción de camiones: en esos casos la empresa "
          "adopta la habilitación que emite el organismo correspondiente."),

    ("h2", "11 · Preguntas frecuentes"),
    ("b", "¿Por qué un nodo quedó gris?"),
    ("p", "Porque no fue evaluado ni alcanzado por una propagación. Si más "
          "adelante se pide esa habilitación, hay que evaluarla."),
    ("b", "¿Por qué no puedo marcar No apto debajo de un Apto?"),
    ("p", "Porque sería contradictorio: quien es apto para lo más exigente no "
          "puede ser no apto para lo menos exigente. La aplicación indica qué "
          "marca hay que quitar para continuar."),
    ("b", "Marqué mal un resultado y ya cerré la evaluación."),
    ("p", "Se rectifica desde el historial. La rectificación crea una "
          "evaluación nueva y deja la anterior como descartada, con el vínculo "
          "entre las dos."),
    ("b", "El certificado no muestra una habilitación que sí evalué."),
    ("p", "El certificado incluye solo lo que Desarrollo Humano solicitó. Si la "
          "habilitación no estaba en lo solicitado, hay que agregarla a la "
          "evaluación o emitir un certificado nuevo desde «Reutilizar "
          "resultados»."),
    ("b", "¿Qué pasa si la persona no se presentó?"),
    ("p", "Se marca ausente. El caso queda registrado sin resultados y no "
          "emite certificado. Si llega más tarde, se cargan los resultados y se "
          "cierra."),
    ("b", "¿Puedo cargar un evento a alguien que no está en seguimiento?"),
    ("p", "Sí. Cualquier persona puede recibir un evento, y si el evento "
          "amerita acompañamiento se activa el seguimiento en ese momento."),

    ("h2", "12 · Decisiones y supuestos a validar"),
    ("p", "Estos son los comportamientos que la aplicación asume hoy. Se "
          "recorren con el equipo para confirmarlos o cambiarlos."),
    ("tabla", [["Tema", "Supuesto aplicado"],
               ["Resultado", "Solo Apto y No apto. El seguimiento es una marca "
                             "aparte, no una categoría de resultado."],
               ["Unidad de evaluación", "El nodo del árbol; el informe habla de "
                                        "la habilitación concreta."],
               ["Propagación", "Verde hacia abajo, rojo hacia arriba; gris "
                               "queda indeterminado."],
               ["Contradicción", "Se bloquea y se ofrece quitar la marca "
                                 "anterior."],
               ["Certificado", "Solo lo solicitado, con resultados derivados y "
                               "sin observaciones."],
               ["No apto", "Se informa en el certificado, igual que el apto."],
               ["Vigencia de PT15", "36 meses (a confirmar: Medicina usa 24)."],
               ["Datos laborales", "Se incluyen en el certificado."],
               ["Ausente", "Estado propio, sin resultados, para la métrica de "
                           "presentismo."],
               ["Seguimiento", "Caso por persona, con eventos; se activa al "
                               "guardar."],
               ["Observaciones confidenciales", "Las ve todo el equipo del "
                                                "CePSO."],
               ["Roles", "Un solo rol: todos los psicólogos ven todos los "
                         "casos."],
               ["Autoría", "Se toma el usuario de Windows y el nombre y "
                           "matrícula configurados."],
               ["Firma", "Imagen de firma no incluida; el certificado lleva "
                         "nombre y matrícula."],
               ["Adjuntos", "Fuera del respaldo automático."]]),

    ("h2", "13 · Glosario"),
    ("ul", ["CePSO: Centro Preventivo de Salud Ocupacional.",
            "Desarrollo Humano: dueño del proceso de habilitación; emite la "
            "habilitación y la registra en el roster.",
            "Habilitación: reconocimiento que trasciende el ámbito de la "
            "empresa, emitido por un organismo o formalizado por la empresa.",
            "Certificación interna: reconocimiento que vale solo dentro de la "
            "empresa.",
            "Solicitado: lo que Desarrollo Humano pidió evaluar.",
            "Propagación: resultado que se extiende a otros nodos por la "
            "jerarquía del árbol.",
            "Roster: registro institucional de las habilitaciones emitidas.",
            "PT15: trabajos en la vía, en Sala o como Encargado de Operación "
            "de Retén.",
            "EOR: Encargado de Operación de Retén."]),
]

# imágenes que usa la guía (se regeneran con docs/screenshots.py)
IMG = [
    "01_identificacion.png",
    "02_arbol.png",
    "03_resultado.png",
    "04_certificado.png",
    "05_historial.png",
    "06_evento.png",
]
