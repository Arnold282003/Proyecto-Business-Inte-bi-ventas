// Consulta Power Query de la tabla Pronostico. Requiere el parámetro de texto RutaDatos.
let
    Origen = Csv.Document(File.Contents(RutaDatos & "pronostico_ventas.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Encabezados = Table.PromoteHeaders(Origen, [PromoteAllScalars = true]),
    // "en-US": los CSV usan punto decimal, sea cual sea la configuración regional del equipo
    Tipos = Table.TransformColumnTypes(Encabezados, {
        {"fecha_mes", type date},
        {"tipo", type text},
        {"ventas_reales", type number},
        {"pronostico", type number},
        {"limite_inferior", type number},
        {"limite_superior", type number},
        {"modelo", type text}}, "en-US"),
    Renombrado = Table.RenameColumns(Tipos, {
        {"fecha_mes", "Mes Pronóstico"},
        {"tipo", "Tipo"},
        {"ventas_reales", "Ventas Reales"},
        {"pronostico", "Pronóstico"},
        {"limite_inferior", "Límite Inferior"},
        {"limite_superior", "Límite Superior"},
        {"modelo", "Modelo"}})
in
    Renombrado
