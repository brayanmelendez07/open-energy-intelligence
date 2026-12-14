# Open Energy Intelligence (OEI) v0.1
Observatorio independiente de las tres distribuidoras estatales de República Dominicana. Aplicación estática HTML/CSS/JavaScript, sin servidor propio, base de datos ni credenciales.

## Ejecutar
Abrir `index.html` directamente en un navegador. Para publicar, subir los archivos a un repositorio GitHub nuevo y activar GitHub Pages (Settings > Pages > Deploy from a branch > main / root), o importar el repositorio a Vercel con framework Other, sin build command y directorio raíz de salida.

## Datos y metodología
Fuente: Ministerio de Energía y Minas, Informe de Gestión Comercial de las EDE, septiembre 2026, preliminar, emitido 25/11/2026, pp. 6–9 y 19. https://mem.gob.do/wp-content/uploads/2026/12/Informe_Gestion_Comercial_EDE_septiembre_2026.pdf
Los valores redondeados del informe se utilizan para calcular los porcentajes. Los acumulados son sumas de los datos mensuales redondeados, por lo que pueden diferir ligeramente del acumulado oficial. Los segmentos solo corresponden a septiembre de 2026. La exportación CSV descarga los nueve meses de la empresa seleccionada. El simulador supone compra constante y no incluye costos de intervención. Alcance: las tres EDE, no todo el SENI.

## Roadmap
Conectores de fuentes públicas, detección de novedades, actualización automática en GitHub Actions, versiones de datos, pruebas, documentación de API y ampliación de generación eléctrica. No hay actualización automática habilitada en v0.1.

Código original bajo licencia MIT. Datos de terceros sujetos a sus condiciones de reutilización. No contiene datos privados ni código de SIGP.