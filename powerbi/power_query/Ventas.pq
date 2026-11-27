// Consulta Power Query de la tabla Ventas. Requiere el parámetro de texto RutaDatos.
let
    Origen = Csv.Document(File.Contents(RutaDatos & "fact_ventas.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Encabezados = Table.PromoteHeaders(Origen, [PromoteAllScalars = true]),
    // "en-US": los CSV usan punto decimal, sea cual sea la configuración regional del equipo
    Tipos = Table.TransformColumnTypes(Encabezados, {
        {"venta_id", Int64.Type},
        {"pedido_id", type text},
        {"fecha", type date},
        {"cliente_id", type text},
        {"producto_id", type text},
        {"tienda_id", type text},
        {"cantidad", Int64.Type},
        {"precio_unitario", type number},
        {"descuento_pct", type number},
        {"costo_unitario", type number},
        {"venta_bruta", type number},
        {"descuento_monto", type number},
        {"venta_neta", type number},
        {"costo_total", type number},
        {"margen", type number},
        {"costo_imputado", Int64.Type}}, "en-US"),
    Renombrado = Table.RenameColumns(Tipos, {
        {"venta_id", "VentaID"},
        {"pedido_id", "PedidoID"},
        {"fecha", "Fecha"},
        {"cliente_id", "ClienteID"},
        {"producto_id", "ProductoID"},
        {"tienda_id", "TiendaID"},
        {"cantidad", "Cantidad"},
        {"precio_unitario", "Precio Unitario"},
        {"descuento_pct", "Descuento %"},
        {"costo_unitario", "Costo Unitario"},
        {"venta_bruta", "Venta Bruta"},
        {"descuento_monto", "Descuento Monto"},
        {"venta_neta", "Venta Neta"},
        {"costo_total", "Costo Total"},
        {"margen", "Margen"},
        {"costo_imputado", "Costo Imputado"}})
in
    Renombrado
