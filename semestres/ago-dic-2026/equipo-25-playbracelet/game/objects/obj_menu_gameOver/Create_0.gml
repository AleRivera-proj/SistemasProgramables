options = [
	{label:"Reiniciar",pos:0,onClick: function(){room_restart()}},
	{label:"Volver al menu",pos:2,onClick: function(){room_goto(rm_mainMenu)}}
];


mouse_angle = 0;
direction = 0;

option = -1;

m_width = 24*15;
m_height = 24*12;

var _cenX = display_get_gui_width()/2;
var _cenY = display_get_gui_height()/2;

pos_x = _cenX;
pos_y = _cenY;