# things every indoor scene shares: metals, lamps, garden outside the window, the sky
from villa import slab

def mats(C, stone, floor='Marble019'):
    slab(C, stone); C.pbr('floor', floor, 2.6, polish=.05); C.pbr('dark', 'Marble016', 2.4, polish=.05); C.pbr('wood', 'Wood049', 1.0, tint=(1, .86, .72), normal=.45); C.pbr('woodv', 'Wood049', 1.0, tint=(1, .86, .72), normal=.45, turn=90); C.pbr('lawnbed', 'leafy_grass', 2.0, val=.7, tint=(.50, .85, .32)); C.pbr('towel', 'terry_cloth', .4, sat=.3, val=1.25)
    C.plain('plaster', (.80, .785, .75), .85, bump=.3, bump_scale=90); C.plain('ceil', (.88, .87, .85), .85); C.plain('black', (.018, .017, .016), .3, .9); C.plain('brass', (.80, .56, .25), .18, 1); C.plain('ceramic', (.87, .86, .84), .06, coat=.6); C.plain('mirror', (.93, .93, .93), .0, 1)
    C.plain('led', (1, .66, .34), emit=16); C.plain('lamp', (1, .76, .48), emit=45); C.plain('opal', (1, .80, .56), emit=2.6); C.plain('lac', (.74, .72, .68), .28, coat=.3); C.plain('hob', (.008, .008, .01), .04); C.glass(); C.water(); C.sheer()

def garden(C, x0, y0, y1, H=3.3):
    C.box('WinHead', x0 - .3, x0 + .06, y0 - .3, y1 + .3, H - .12, H + .36, 'plaster', 0)          # closes the wall above the window
    C.box('Earth', -60, x0 - 1.6, -40, 40, -.3, -.08, 'lawnbed', 0); C.slabs('Terr', 'xy', x0 - 1.6, x0 - .05, y0 - 2, y1 + 2, -.05, 'floor', 1.1, 1.2, match='random'); C.lawn([(x0 - 7, x0 - 1.65, y0 - 3, y1 + 4)]); C.lawn([(x0 - 34, x0 - 7, -22, 26), (x0 - 7, x0 - 1.65, -22, y0 - 3), (x0 - 7, x0 - 1.65, y1 + 4, 26)], step=.9, big=2.5)
    for i in range(26): C.place('shrub_02', (x0 - 7.2 - .5 * (i % 3), y0 - 5 + i * .7, 0), i * 50, .75 + .1 * (i % 3), part=i)
    C.place('island_tree_01', (x0 - 7, y1 + 1.5, 0), 30, height=8); C.place('tree_small_02', (x0 - 4.6, (y0 + y1) / 2 + .6, 0), 0, height=4.4); C.place('jacaranda_tree', (x0 - 19, 4, 0), 0, height=15); C.place('island_tree_02', (x0 - 12, y0 - 4, 0), 0, height=8)
    C.horizon(0, 0)
    if C.dusk: C.sky('belfast_sunset_puresky', 200, .5); C.spot((x0 - 4, (y0 + y1) / 2, .05), (-.1, .1, 1), 180, 80)
    else: C.sky('kloofendal_48d_partly_cloudy_puresky', 60, .9); C.sun((.80, .25, -.55), 5)
