var _id = ds_map_find_value(async_load, "id");
var _status = ds_map_find_value(async_load, "status");

// --- RESPUESTA DE /estado ---
if (_id == req_estado) {
    esperando_respuesta = false;

    if (_status == 0) {
        ia_conectada = true;
        var _raw = ds_map_find_value(async_load, "result");

        try {
            var _datos = json_parse(_raw);

            if (variable_struct_exists(_datos, "detectado") && _datos.detectado == 1) {
                global.ia_pausada = true;
				instance_deactivate_layer("Instances");
				layer_set_visible("UIAlert",true);
				layer_set_visible("UIBoard",false);
                ia_categoria = variable_struct_exists(_datos, "categoria") ? _datos.categoria : "fatiga";
                ia_expresion = variable_struct_exists(_datos, "expresion") ? _datos.expresion : "";
                ia_confianza = variable_struct_exists(_datos, "similitud") ? _datos.similitud : 0;
            }
        } catch (_error) {
            // Ignora paquetes malformados sin detener el juego
        }
    } else if (_status < 0) {
        // El servidor Flask no está encendido o no responde
        ia_conectada = false;
    }
}

// --- RESPUESTA DE /reanudar ---
if (_id == req_reanudar) {
    if (_status == 0) {
        ia_conectada = true;
    }
}