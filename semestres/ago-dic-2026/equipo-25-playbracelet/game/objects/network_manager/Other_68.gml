/// @description Procesar datos enviados por Micropython

var socket_id = async_load[? "id"];
var tipo_evento = async_load[? "type"];

if (socket_id == servidor && tipo_evento == network_type_data) {
	
	esp32_ip = async_load[? "ip"];
	
    var buffer = async_load[? "buffer"];
    buffer_seek(buffer, buffer_seek_start, 0);
    
    // buffer_text es obligatorio porque MicroPython envía UTF-8 sin carácter nulo (\0) al final
    var json_texto = buffer_read(buffer, buffer_text);
    
    try {
        var datos = json_parse(json_texto);
        
        if (variable_struct_exists(datos, "inclinacion")) {
            global.giroX = datos.inclinacion;
        }
        if (variable_struct_exists(datos, "flex1")) {
            global.flex1 = datos.flex1;
        }
		if(variable_struct_exists(datos,"ir")){
			global.badPlace = datos.ir;	
		}
    } catch (error) {
        show_debug_message("Paquete perdido: " + json_texto);
    }
}