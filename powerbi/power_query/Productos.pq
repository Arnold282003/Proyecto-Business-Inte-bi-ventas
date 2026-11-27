// Consulta Power Query de la tabla Productos. Requiere el parámetro de texto RutaDatos.
let
    Origen = Csv.Document(File.Contents(RutaDatos & "dim_producto.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Encabezados = Table.PromoteHeaders(Origen, [PromoteAllScalars = true]),
    // "en-US": los CSV usan punto decimal, sea cual sea la configuración regional del equipo
    Tipos = Table.TransformColumnTypes(Encabezados, {
        {"producto_id", type text},
        {"nombre", type text},
        {"categoria", type text},
        {"subcategoria", type text},
        {"marca", type text},
        {"precio_lista", type number},
        {"costo_estandar", type number}}, "en-US"),
    Renombrado = Table.RenameColumns(Tipos, {
        {"producto_id", "ProductoID"},
        {"nombre", "Producto"},
        {"categoria", "Categoría"},
        {"subcategoria", "Subcategoría"},
        {"marca", "Marca"},
        {"precio_lista", "Precio Lista"},
        {"costo_estandar", "Costo Estándar"}})
in
    Renombrado
