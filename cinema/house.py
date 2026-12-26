# The inside of the house as one building: entrance, living hall, kitchen, bathroom, joined by real doorways. Dusk.
from mathutils import Matrix
from cine import Cine
from common import mats, entrance, turn, DOOR
from villa import slab
import lounge, kitchen, spa, math

ROOMS = dict(hall='goldonyx', kitchen='white', bath='travertine')

def build(light, stone=None):
    C = Cine(light); C.plain('ceramic', (.87, .86, .84), .06, coat=.6); mats(C, stone or ROOMS['hall']); C.rooms = {}
    def room(k):
        C.M.pop('stone', None); slab(C, stone or ROOMS[k]); C.rooms[k] = C.M['stone']
    room('hall'); lounge.build(light, C=C)
    C.leaf = entrance(C, 5.45, -9.9, -.45); turn(C, C.leaf, DOOR[0] + 5.45, DOOR[1] - 9.9, 88)
    C.box('EnLw', 4.8, 5.05, -7.5, -4.0, 0, 3.4, 'plaster', 0)
    room('kitchen'); C.moved(Matrix.Translation((-1.0, -7.41, 0)) @ Matrix.Diagonal((1, -1, 1, 1)), lambda: kitchen.build(light, C=C))
    room('bath'); C.moved(Matrix.Translation((7.82, 1.55, 0)) @ Matrix.Rotation(-math.pi / 2, 4, 'Z'), lambda: spa.build(light, 'bath', C=C))
    for n, a, b, c, d in (('a', -1.6, 1.0, 0, 3.4), ('b', 2.1, 4.7, 0, 3.4), ('c', .99, 2.11, 2.4, 3.4)): C.box('SpF' + n, 5.045, 5.125, a, b, c, d, 'plaster', 0)
    C.views = {}; return C
