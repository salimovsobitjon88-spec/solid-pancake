import sys, soundfile as sf
from chatterbox.vc import ChatterboxVC
m = ChatterboxVC.from_pretrained('cpu'); w = m.generate(sys.argv[1], target_voice_path=sys.argv[2]); sf.write(sys.argv[3], w.squeeze().numpy(), m.sr)
