import build
for fn in ['b_ui','b_coin','b_ingredients','b_items','b_cage','b_crate','b_powerups',
           'b_results','b_store','b_particles','b_mapeditor','b_walls','b_loading',
           'b_atlases','b_map','b_icon','b_logo_plate']:
    getattr(build, fn)()
    print('ok', fn)
