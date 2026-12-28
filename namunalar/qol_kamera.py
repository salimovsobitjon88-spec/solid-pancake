"""Qo'lda ushlangan kamera (dars 53195): kalitlar egri chizig'iga Noise. qol_kamera(c, kuch=1.) kamera kalitlari qo'yilgandan keyin chaqiriladi"""
def qol_kamera(c, kuch=1., sekin=26.):
    n = 0; ad = c.animation_data
    for la in ad.action.layers:
        for st in la.strips:
            for cb in st.channelbags:
                for fc in cb.fcurves:
                    if fc.data_path in ('location', 'rotation_euler'):
                        for k, (t, q) in enumerate(((sekin, 1.), (sekin / 3.4, .25))):          # sekin tebranish + mayda titrash
                            m = fc.modifiers.new('NOISE'); m.scale = t; m.strength = kuch * q * (.16 if fc.data_path == 'location' else .0075); m.phase = 17.3 * n + 5 * k; m.depth = 0; m.blend_type = 'ADD'
                        n += 1
    return n
