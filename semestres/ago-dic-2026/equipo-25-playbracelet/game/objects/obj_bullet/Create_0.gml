direction = 90;
image_angle = 90;
speed = 5;

dmg = 1;
network_manager.enviar_a_esp32({
    led: [0, 255, 0],
    sonido: "connect"
});