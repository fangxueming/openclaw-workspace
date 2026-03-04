import base64

subs = [
'MjYwMDMwMuaKleivieS8mOWMluaWueahiDVH5raJ5Y+KMeS4quermeeCue+8jDRH5raJ5Y+KMeS4quermeeCue+8jOivt+adqOW3peWSjOadjuaWh+m5j+WuoeaJue+8jOiwouiwou+8gQ',
'562U5aSNOiAyNjAwMzAy5oqV6K+J5LyY5YyW5pa55qGINUfmtonlj4ox5Liq56uZ54K577yMNEfmtonlj4ox5Liq56uZ54K577yM6K+35p2o5bel5ZKM5p2O5paH6bmP5a6h5om577yM6LCi6LCi77yB',
'ROmikeautea1gemHj+WNoOavlOe7n+iuoeihqC0yNjAzMDI',
'44CQ5oqV6K+J5omp5a6544CR55So5oi35Y2g55So5b635riF5q2m5bq35LiK5p+P6Ieq5p2l5rC05Y6CXzPlj43ppojkuIrnvZHljaHpob/vvIzoh6rlv5nml7bliKnnlKjnjoflnKg3MCXvvIznjrDnlLPor7fmialB77yMIOivt+mihuWvvOWNj+WKqeWkhOeQhu+8jOiwouiwou+8gSA',
'6YeH6Iy25L+d6Zqc5omp5a65SFcyMDI2MDIyOA',
'MjAyNi0wMy0wMiDmuZblt541R+S9juaViOWNoOavlOmAmuaKpQ',
'MjAyNjAyMjMtMjAyNjAzMDHljY7kuLo0NUfoh6rlv5nml7bpq5jotJ/ojbflsI/ljLo',
'44CQ5Y+C5pWw44CR6LSf6I235LiN5Z2H6KGh5bCP5Yy65Y+C5pWw5LyY5YyW5bel5Y2VLUxURS3mma7pgJrlj4LmlbAtMDMwMu+8jOivt+mihuWvvOW4ruW/meWuoeaguO+8geivt+W4ruW/mea0vuWNle+8geiwouiwou+8gQ'
]

with open('subjects_utf8.txt', 'w', encoding='utf-8') as f:
    for i,s in enumerate(subs):
        pad = 4 - len(s)%4
        if pad != 4:
            s += '='*pad
        b = base64.b64decode(s)
        for e in ['utf-8', 'gbk', 'gb18030']:
            try:
                text = b.decode(e)
                f.write(f'{i+1}. {text}\n')
                break
            except:
                continue
