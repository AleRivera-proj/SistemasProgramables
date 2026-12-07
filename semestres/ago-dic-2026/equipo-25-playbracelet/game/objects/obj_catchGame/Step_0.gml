var _centerX = room_width/2;

switch(state){
	case 0:
		if(spawn_timer <= 0){
			state = 1;	
		}else spawn_timer--;
		break;
	case 1:
		if(spawn_timer <= 0){
			var _x = irandom_range(_centerX-spawn_width/2,_centerX+spawn_width/2);
			var _app = instance_create_layer(_x,-32,"Instances",obj_apple);
			_app.fall_speed = apple_speed;
	
			spawn_timer = apple_frec;
		}else spawn_timer--;
		if(lifes <= 0) state = 2;
		break;
	case 2:
		if(instance_exists(obj_apple)) instance_destroy(obj_apple);
		if(instance_exists(obj_pBasket)) instance_destroy(obj_pBasket);
		if(instance_exists(obj_firestore)) obj_firestore.guardar_record(1,global.g1_points);
		if(!instance_exists(obj_menu_gameOver)) instance_create_layer(room_width/2,room_height/2,"Instances",obj_menu_gameOver);
		break;
}

apple_frec = apple_frec_ori - int64((global.g1_points/10)*10);
apple_frec = clamp(apple_frec,30,1000);