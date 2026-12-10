// Estado global accesible desde cualquier objeto del juego
global.ia_pausada = false;

// Configuración del servidor local Python
ia_url_base = "http://127.0.0.1:5000";
ia_conectada = false;

// Datos recibidos del endpoint /estado
ia_categoria = "";      // "dolor" o "fatiga"
ia_expresion = "";      // "mueca_dolor", "ojos_cerrados", "bostezo" o "fatiga_visual"
ia_confianza = 0;

// Control de peticiones HTTP asíncronas
req_estado = -1;
req_reanudar = -1;
esperando_respuesta = false;

// Temporizador de consulta (30 frames = 0.5 segundos a 60 FPS)
intervalo_consulta = 30;
timer_consulta = intervalo_consulta;

// Reiniciar el estado del servidor Python al iniciar el juego
req_reanudar = http_get(ia_url_base + "/reanudar");