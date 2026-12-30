#!/usr/bin/env python3
"""Places every sound on the word it belongs to. Reads words.json, writes cues.json. Run it again after a new voice."""
import json, re
W = json.load(open("words.json"))
def at(w, n=1): return [x[1] for x in W if re.sub(r"[^a-z0-9']", "", x[0].lower()) == w][n - 1]
END = round((W[-1][2] + .75) * 60) / 60
t1, t2, t3, al = (at("tap", i) for i in (1, 2, 3, 4)); price, zero, box, stars = at("a", 2), at("zero"), at("it's"), at("stars")
wid, claude, no, care, fake, so, deck = at("you"), at("it", 4), at("no"), at("but"), at("fake"), at("so"), at("deck", 2)
fx = [[0, "boom", .8], [.02, "slash", .4], [.72, "whoosh", .6], [at("put"), "whoosh", .6], [at("put") + .42, "thud", .9], *[[at("runs") + i * .05, "pop", .35] for i in range(6)], [at("one") - .05, "whoosh", .5],
  [t1, "key", .9], *[[t1 + .1 + i * .07, "pop", .7] for i in range(4)], [t2 - .2, "whoosh", .45], [t2, "key", .9], [t2 + .06, "thud", .8],
  [t3, "key", .9], *[[t3 + .06 + i * .16, "key", .75] for i in range(3)], [t3 + .45, "tick", .6], [t3 + .75, "tick", .6], [t3 + 1.0, "ding", .55],
  [price - .05, "whoosh", .6], [price + .12, "counter", .5], [at("rupees"), "thud", .6], [at("this", 2) - .1, "riser", .5], [zero - .02, "boom", 1], [zero + .05, "sparkle", .6],
  [box - .1, "whoosh", .6], [at("phonebox") - .05, "pop", .8], [at("open", 2), "pop", .6], [stars - .7, "counter", .5], [stars, "sparkle", .7],
  [wid - .05, "whoosh", .6], [at("hundred"), "counter", .4], [at("windows"), "pop", .7], [at("mac"), "pop", .7], [at("linux"), "pop", .7],
  [claude - .05, "whoosh", .6], *[[claude + i * .09, "key", .3] for i in range(6)], [at("asks"), "ding", .7], [al, "key", .9], [al + .1, "sparkle", .5],
  [no - .03, "thud", .9], [at("no", 2) - .03, "thud", .9], [care, "warn", .6], [fake - .15, "whoosh", .6], [fake + .42, "slash", .8], [fake + .52, "slash", .8], [fake + .45, "boom", .7],
  [so - .05, "whoosh", .6], *[[deck - .1 + i * .085, "key", .7] for i in range(4)], [deck + .28, "send", .8], [at("send"), "ding", .8], [at("real") + .1, "sparkle", .5]]
json.dump({"duration": END, "bpm": 124, "drums": [[0, at("this", 2) - .05], [zero, care - .02], [so, END]], "stop": [[at("this", 2) - .05, zero - .02], [care, fake - .1]], "music_db": -14, "sfx_db": -9,
  "sfx": [[round(max(a, 0), 2), b, c] for a, b, c in sorted(fx)]}, open("cues.json", "w"))
print(END)
