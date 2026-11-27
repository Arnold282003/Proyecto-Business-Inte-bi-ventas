// Consulta Power Query de la tabla Calendario. Requiere el parámetro de texto RutaDatos.
let
    Origen = Csv.Document(File.Contents(RutaDatos & "dim_fecha.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Encabezados = Table.PromoteHeaders(Origen, [PromoteAllScalars = true]),
    // "en-US": los CSV usan punto decimal, sea cual sea la configuración regional del equipo
    Tipos = Table.TransformColumnTypes(Encabezados, {
        {"fecha", type date},
        {"fecha_key", Int64.Type},
        {"anio", Int64.Type},
        {"trimestre", Int64.Type},
        {"nombre_trimestre", type text},
        {"mes", Int64.Type},
        {"nombre_mes", type text},
        {"mes_corto", type text},
        {"anio_mes", type text},
        {"semana_iso", Int64.Type},
        {"dia", Int64.Type},
        {"dia_semana", Int64.Type},
        {"nombre_dia", type text},
        {"es_fin_semana", Int64.Type}}, "en-US"),
    Renombrado = Table.RenameColumns(Tipos, {
        {"fecha", "Fecha"},
        {"fecha_key", "FechaKey"},
        {"anio", "Año"},
        {"trimestre", "Num Trimestre"},
        {"nombre_trimestre", "Trimestre"},
        {"mes", "Num Mes"},
        {"nombre_mes", "Mes"},
        {"mes_corto", "Mes Corto"},
        {"anio_mes", "Año Mes"},
        {"semana_iso", "Semana ISO"},
        {"dia", "Día"},
        {"dia_semana", "Num Día Semana"},
        {"nombre_dia", "Día Semana"},
        {"es_fin_semana", "Es Fin de Semana"}})
in
    Renombrado
