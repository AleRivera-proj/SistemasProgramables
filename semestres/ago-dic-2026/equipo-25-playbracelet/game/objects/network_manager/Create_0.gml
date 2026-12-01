/// @description Iniciar Servidor UDP

puerto_udp = 6510;
// network_socket_udp indica que es UDP. El "20" es el máximo de conexiones simultáneas.
servidor = network_create_server(network_socket_udp, puerto_udp, 20);

if (servidor < 0) {
    show_debug_message("ERROR: No se pudo abrir el puerto " + string(puerto_udp));
} else {
    show_debug_message("ÉXITO: Servidor UDP escuchando en el puerto " + string(puerto_udp));
}

// Esta variable la usarás en tu juego para saber si el botón está presionado o no
global.giroX = 0;
global.flex1 = 0;
global.badPlace = 0;

esp32_ip = "";
esp32_port = 6511;

enviar_a_esp32 = function(_datos_struct) {
    // No envía nada hasta haber recibido al menos un paquete del brazalete
    if (esp32_ip == "") exit;

    var _json = json_stringify(_datos_struct);
    var _tamano = string_byte_length(_json);
    var _buf = buffer_create(_tamano, buffer_fixed, 1);
    
    buffer_write(_buf, buffer_text, _json);
    network_send_udp(servidor, esp32_ip, esp32_port, _buf, _tamano);
    buffer_delete(_buf); // Importante para evitar fugas de memoria RAM
};