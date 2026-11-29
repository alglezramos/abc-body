# Cazadora de METs — prototipo v2

Juego escolar de recreo: los niños juegan, el docente registra por grupo en menos de un minuto y un sendero de 42 piedras se ilumina en silencio (cada piedra = 10 minutos activos promedio por niño; 42 = 60 min/día × 7 días, meta OMS).

Abrir `index.html` en el navegador. No necesita servidor ni instalación. Trae un grupo de ejemplo con datos ficticios.

## Decisiones
- Sin pitido ni sonido por MET.
- El niño no registra: registra el docente, un monitor o un capitán rotativo, por grupo ("todos menos los ausentes").
- Sin acelerómetros: valores del Youth Compendium 2018 y validación por observación directa tipo SOPLAY.
- Fuera del aula solo cifras de grupo; grupos de menos de 5 niños no se publican.

## Reglas de cálculo (iguales a Aethlos MET para menores)
- METy-h = METy × minutos ÷ 60, con METy por banda de edad 6–9, 10–12, 13–15, 16–17.
- Moderado desde 4 METy, vigoroso desde 6 (provisionales). En menores el vigoroso no cuenta doble.
- Meta: promedio de 60 minutos activos por día en la semana (lunes a domingo, ISO 8601).
- Semana incompleta: "Provisional (N de 7 días)"; los días sin dato cuentan 0.
- MET de adulto y METy nunca se suman.

Fuentes: https://mets.alfabetizacionfisica.com/como-calculamos · https://mets.alfabetizacionfisica.com/como-se-leen · Butte et al., A Youth Compendium of Physical Activities (https://stacks.cdc.gov/view/cdc/50879/cdc_50879_DS1.pdf)

## Pantallas
Registrar recreo · Semana y mapa · Observación (SOPLAY) · Catálogo · Grupos · Exportar (CSV).

## Limitaciones actuales
- Datos solo en el navegador (localStorage). Para un piloto con varios centros hace falta una base compartida con cuentas por rol (docente, director, MEP).
- Nombres locales de los juegos por confirmar con Osman Murillo.
- Umbral de concordancia registro vs. observación (50 % muy activos) provisional.

## Próximos pasos
1. Probar con un docente real en un recreo.
2. Confirmar catálogo, cortes y duración del recreo con Osman.
3. Decidir si es módulo de Aethlos MET o app aparte que exporta.
4. Backend compartido y consentimiento de encargados (Ley 8968).
