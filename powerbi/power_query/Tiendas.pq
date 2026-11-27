// Consulta Power Query de la tabla Tiendas. Requiere el parámetro de texto RutaDatos.
let
    Origen = Csv.Document(File.Contents(RutaDatos & "dim_tienda.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Encabezados = Table.PromoteHeaders(Origen, [PromoteAllScalars = true]),
    // "en-US": los CSV usan punto decimal, sea cual sea la configuración regional del equipo
    Tipos = Table.TransformColumnTypes(Encabezados, {
        {"tienda_id", type text},
        {"nombre", type text},
        {"ciudad", type text},
        {"region", type text},
        {"canal", type text},
        {"fecha_apertura", type date},
        {"metros_cuadrados", Int64.Type}}, "en-US"),
    Renombrado = Table.RenameColumns(Tipos, {
        {"tienda_id", "TiendaID"},
        {"nombre", "Tienda"},
        {"ciudad", "Ciudad"},
        {"region", "Región"},
        {"canal", "Canal"},
        {"fecha_apertura", "Fecha Apertura"},
        {"metros_cuadrados", "Metros Cuadrados"}})
in
    Renombrado
