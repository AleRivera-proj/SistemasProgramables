function formation_1(fx,fy,fdelay,famount,finverse){
	var _fr = instance_create_layer(fx,fy,"Instances",obj_alienSpawner);
	_fr.formation = FORMATIONS.line;
	_fr.dly = fdelay;
	_fr.num = famount;
	_fr.inverse = finverse;
}

///@param {real} amount
function set_record(amount){
	var _txt = layer_text_get_id("UIBoard","txt_record");
	layer_text_text(_txt,global.g2_record);
}

function board_reset(){
	var _rec = layer_text_get_id("UIBoard","txt_record");
	var _scr = layer_text_get_id("UIBoard","score_text");
	var _ht = layer_sprite_get_id("UIBoard","spr_health");
	
	layer_text_text(_rec,0);
	layer_text_text(_scr,0);
	layer_sprite_yscale(_ht,-15.5);
}

///@param {real} amount
function grant_points(amount){
	global.g2_points += amount;
	var _txt = layer_text_get_id("UIBoard","score_text");
	layer_text_text(_txt,global.g2_points);
}

///@param {real} dmg
function damage_city(dmg){
	var _spr = layer_sprite_get_id("UIBoard","spr_health");
	var _hp = -15.5*(spaceWars_game.city_hp/100);
	if(_hp > 0) _hp = 0;
	layer_sprite_yscale(_spr,_hp);
	instance_create_layer(0,0,"Instances",obj_flashEffect);
}