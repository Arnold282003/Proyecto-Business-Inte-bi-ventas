# Proyecto de Power BI (PBIP)

Es el mismo informe que [`NovaMarket.pbix`](../NovaMarket.pbix), guardado como archivos de texto para poder
revisar sus cambios con Git. **Para ver el dashboard usa el `.pbix`**, que ya incluye los datos.

Probado con Power BI Desktop 2.149 (noviembre de 2025): abre, actualiza y muestra las seis páginas.

## Contenido

* `NovaBI.SemanticModel/`: modelo en formato TMDL (tablas, relaciones, 88 medidas).
* `NovaBI.Report/`: seis páginas y el tema.

## Cómo usarlo

1. Deja el proyecto en `C:\bi-ventas-powerbi\`.
2. Abre `NovaBI.pbip`. El PBIP no incluye datos: pulsa **Actualizar**.
3. Si usas otra carpeta, cambia antes `RutaDatos` en *Transformar datos > Editar parámetros*, con `\` final.

Al guardar, Power BI puede ofrecer convertir el informe al formato PBIR (versión preliminar, no se puede
deshacer). El proyecto se probó respondiendo **No actualizar**.
