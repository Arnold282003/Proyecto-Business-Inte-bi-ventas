// Consulta Power Query de la tabla Clientes. Requiere el parámetro de texto RutaDatos.
let
    Origen = Csv.Document(File.Contents(RutaDatos & "dim_cliente.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Encabezados = Table.PromoteHeaders(Origen, [PromoteAllScalars = true]),
    // "en-US": los CSV usan punto decimal, sea cual sea la configuración regional del equipo
    Tipos = Table.TransformColumnTypes(Encabezados, {
        {"cliente_id", type text},
        {"nombre", type text},
        {"email", type text},
        {"segmento", type text},
        {"ciudad", type text},
        {"region", type text},
        {"fecha_alta", type date},
        {"canal_captacion", type text}}, "en-US"),
    // Resultado del modelo RFM (python/modelo_rfm.py)
    OrigenRFM = Csv.Document(File.Contents(RutaDatos & "cliente_rfm.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    TiposRFM = Table.TransformColumnTypes(Table.PromoteHeaders(OrigenRFM, [PromoteAllScalars = true]), {
        {"cliente_id", type text},
        {"primera_compra", type date},
        {"ultima_compra", type date},
        {"recencia_dias", Int64.Type},
        {"frecuencia", Int64.Type},
        {"monetario", type number},
        {"puntaje_r", Int64.Type},
        {"puntaje_f", Int64.Type},
        {"puntaje_m", Int64.Type},
        {"segmento_rfm", type text}}, "en-US"),
    ClavesRFM = Table.RenameColumns(TiposRFM, {{"cliente_id", "id_rfm"}}),
    Unido = Table.NestedJoin(Tipos, {"cliente_id"}, ClavesRFM, {"id_rfm"}, "rfm", JoinKind.LeftOuter),
    Expandido = Table.ExpandTableColumn(Unido, "rfm", {"primera_compra", "ultima_compra", "recencia_dias", "frecuencia", "monetario", "puntaje_r", "puntaje_f", "puntaje_m", "segmento_rfm"}),
    SinNulos = Table.ReplaceValue(Expandido, null, "Sin compras", Replacer.ReplaceValue, {"segmento_rfm"}),
    Retipado = Table.TransformColumnTypes(SinNulos, {{"primera_compra", type date}, {"ultima_compra", type date}, {"recencia_dias", Int64.Type}, {"frecuencia", Int64.Type}, {"monetario", type number}, {"puntaje_r", Int64.Type}, {"puntaje_f", Int64.Type}, {"puntaje_m", Int64.Type}, {"segmento_rfm", type text}}),
    Orden = Table.AddColumn(Retipado, "Orden Segmento RFM", each List.PositionOf({"Campeones", "Leales", "Recientes", "Necesitan atención", "En riesgo", "Hibernando", "Sin compras"}, [segmento_rfm]) + 1, Int64.Type),
    Cohorte = Table.AddColumn(Orden, "Cohorte", each if [primera_compra] = null then null else Date.ToText([primera_compra], "yyyy-MM"), type text),
    Renombrado = Table.RenameColumns(Cohorte, {
        {"cliente_id", "ClienteID"},
        {"nombre", "Cliente"},
        {"email", "Email"},
        {"segmento", "Segmento"},
        {"ciudad", "Ciudad Cliente"},
        {"region", "Región Cliente"},
        {"fecha_alta", "Fecha Alta"},
        {"canal_captacion", "Canal Captación"},
        {"primera_compra", "Primera Compra"},
        {"ultima_compra", "Última Compra"},
        {"recencia_dias", "Recencia Días"},
        {"frecuencia", "Frecuencia"},
        {"monetario", "Monetario"},
        {"puntaje_r", "Puntaje R"},
        {"puntaje_f", "Puntaje F"},
        {"puntaje_m", "Puntaje M"},
        {"segmento_rfm", "Segmento RFM"}})
in
    Renombrado
