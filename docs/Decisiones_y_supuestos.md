# Decisiones y supuestos del prototipo

Lo que el prototipo asume hoy. Se recorre con el equipo del CePSO para
confirmarlo o cambiarlo; lo que no se acuerde queda como consulta a Desarrollo
Humano.

## Roles y autoría

1. **Un solo rol**: todos los psicólogos ven todos los casos.
2. **Autoría por usuario de Windows**: la aplicación toma el usuario de la sesión
   y lo guarda en cada evaluación y evento. No hay contraseña propia.
3. **Nombre y matrícula** se cargan la primera vez que entra cada profesional y
   se pueden editar desde «Mis datos». Son los que firman el certificado.

## Resultado y propagación

4. **Sólo A / NA**. El seguimiento no es una categoría: es un tilde.
5. **Verde propaga hacia abajo, rojo hacia arriba**; lo que no alcanza ninguna
   propagación queda indeterminado y hay que evaluarlo si se pide después.
6. **Un verde arriba de un rojo es imposible**: la aplicación pide quitar la
   marca que provoca la contradicción.
7. **Se guardan sólo las marcas explícitas**; el resto se recalcula cada vez.

## Habilitaciones

8. **La solicitud es por habilitación**, con el nombre que usa Medicina
   («Operación de Puente Grúa», no «Izaje»). El árbol agrupa PT15 (Sala y EOR) e
   Izaje (grúa, hidroelevador, puente grúa, autoelevador, minicargador y grúa de
   gran porte).
9. **Minicargador y grúa de gran porte van dentro de Izaje** (a confirmar con
   Desarrollo Humano).
10. **Vigencias**: TcT 24 meses, PT15 36, Izaje 12 (a confirmar; Medicina usa 24
    para PT15).

## Estados y correcciones

11. **Ausente es un estado propio**, no una eliminación: sirve para la métrica de
    presentismo y no genera certificado.
12. **Pendiente admite información parcial**; para cerrar, todas las
    habilitaciones solicitadas tienen que tener resultado.
13. **Si la persona llega después**, la evaluación se reabre como pendiente.
14. **Rectificar** crea una evaluación nueva y deja la anterior como descartada.
15. **Eliminar es lógico**: la evaluación se oculta, se puede restaurar y los
    datos quedan en la base.
16. **Reutilizar resultados**: se abre una evaluación nueva con los resultados y
    la fecha de la anterior, para emitir un certificado por una habilitación
    nueva ya cubierta.

## Seguimiento

17. **El seguimiento es de la persona**, no de la evaluación: sobrevive a las
    evaluaciones y se consulta en el historial.
18. **Un evento se puede cargar para cualquier persona**, tenga o no seguimiento
    activo; si el evento lo amerita, se activa el seguimiento en ese momento.
19. **La indicación de seguimiento en el certificado es opcional**: el psicólogo
    decide si la incluye.
20. **Observaciones internas y confidenciales** se ven desde todo el CePSO; la
    diferencia es que las internas pueden compartirse con la Gerencia y las
    confidenciales no salen del CePSO.

## Documento y datos

21. **El certificado se emite por lo solicitado** e incluye los No Apto.
22. **Firma**: nombre y matrícula del profesional, sin imagen de firma. Si
    Desarrollo Humano pide firma escaneada, se agrega.
23. **Datos laborales** en la carátula del certificado: a confirmar si se
    mantienen o se quitan.
24. **Los adjuntos se guardan por evaluación** y no entran en el respaldo de la
    base (ocupan lugar y se pueden volver a pedir).
25. **Sin cruce con Medicina y sin lectura del roster** en el prototipo: eso es
    parte de la plataforma web.
26. **El filtro por habilitación del historial** muestra sólo las evaluaciones en
    las que esa habilitación fue solicitada, no las que la heredaron por
    propagación.

## Revisión del 2/12/2026

27. **Ausente no admite resultado**: si la persona no se presentó, no hubo
    evaluación. Al marcar Ausente se descartan las marcas cargadas; el registro
    se guarda igual, para la métrica de presentismo. Si la persona llega más
    tarde el mismo día, se cargan los resultados y se cierra como Cerrada.
28. **El seguimiento se aplica al guardar**, no al tildar: marcar o desmarcar la
    casilla sólo registra la intención y se ve en pantalla; el caso se abre o se
    cierra cuando se guarda la evaluación. Así, un tildado por error no deja
    registros.
29. **El historial de la persona es de solo lectura**: la pestaña 1 lista
    evaluaciones y eventos y abre un detalle; abrir, rectificar o eliminar se
    hacen desde la pestaña 4, para no confundir una carga nueva con una
    rectificación.
30. **Los filtros del historial se aplican solos**, al escribir o al elegir una
    opción, igual que en la aplicación médica.
31. **El certificado usa el mismo formato que el de Medicina**: márgenes, título,
    secciones, tabla y firma. Cambia la lógica (roles, vigencia por habilitación)
    pero no la presentación. Sin la leyenda del CePSO; la fecha se rotula
    «Fecha de la evaluación».
32. **El icono es una cabeza de perfil con una espiral**, en el mismo azul del
    icono médico. Se regenera con `docs/generar_icono.py`.
33. **El grupo de izaje se llama «Izaje + Minicargador»** e incluye grúa,
    hidroelevador, puente grúa, autoelevador, minicargador y grúa de gran porte.
