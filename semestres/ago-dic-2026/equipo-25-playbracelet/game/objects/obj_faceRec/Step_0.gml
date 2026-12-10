// --- 1. CONSULTA PERIÓDICA AL SERVIDOR IA ---
if (!global.ia_pausada) {
    timer_consulta -= 1;

    if (timer_consulta <= 0 && !esperando_respuesta) {
        req_estado = http_get(ia_url_base + "/estado");
        esperando_respuesta = true;
        timer_consulta = intervalo_consulta;
    }
}

// --- 2. ACCIONES DEL JUGADOR DURANTE LA PAUSA DE LA IA ---
if (global.ia_pausada) {

    // Opción A: Reanudar partida normalmente (Tecla R o Espacio)
    if (keyboard_check_pressed(vk_space)||global.flex1 > 10) {
        global.ia_pausada = false;
		layer_set_visible("UIAlert",false);
		if(room == rm_game2)layer_set_visible("UIBoard",true);
		instance_activate_layer("Instances");
        ia_categoria = "";
        ia_expresion = "";
        esperando_respuesta = false;
        timer_consulta = intervalo_consulta;
        req_reanudar = http_get(ia_url_base + "/reanudar");
    }
}
