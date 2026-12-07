import sys
from PIL import Image
im=Image.open(sys.argv[1]).convert('RGBA'); bg=Image.new('RGBA',im.size,(31,31,34,255)); bg.alpha_composite(im); bg.convert('RGB').save(sys.argv[2])
