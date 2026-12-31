#!/usr/bin/env python3
"""Places every sound on the word it belongs to. Reads words.json, writes cues.json. Run it again after a new voice."""
import json, re
W = json.load(open("words.json"))
def at(w, n=1): return [x[1] for x in W if re.sub(r"[^a-z0-9']", "", x[0].lower()) == w][n - 1]
END = round((W[-1][2] + .75) * 60) / 60
talk, uses, sky, needs, pro, free, hit, name, say, dl, done = at("you"), at("uses"), at("openai"), at("it", 2), at("pro"), at("this", 2), at("free"), at("it's"), at("say"), at("downloads"), at("done")
ask, finds, rev, tells, own, bef, first, win, run, loc, gpt, thing, paid, cta, word, send, link = at("ask"), at("finds"), at("reviews"), at("tells"), at("it", 4), at("before"), at("first"), at("windows"), at("run"), at("own", 2), at("or", 2), at("one", 2), at("paid"), at("comment"), at("sky"), at("send"), at("real")
fx = [[0, "boom", .8], [.02, "slash", .4], [talk - .3, "whoosh", .6], [talk, "pop", .7], [uses - .1, "whoosh", .5], [uses + .4, "key", .9], [sky - .06, "whoosh", .7], [at("skydive"), "sparkle", .4], [needs, "thud", .7], [pro, "thud", .9], [free, "whoosh", .5], [hit - .22, "slash", .6], [hit, "boom", 1], [hit + .16, "sparkle", .7],
  [name - .08, "whoosh", .5], [name, "pop", .8], [at("opensky"), "counter", .4], [say - .05, "whoosh", .5], [dl + .22, "key", .9], [dl + .34, "pop", .8], *[[dl + .42 + i * .06, "pop", .4] for i in range(4)], [done, "ding", .7],
  [ask - .05, "whoosh", .5], *[[ask + .1 + i * .09, "key", .3] for i in range(7)], [finds + .34, "key", .8], *[[rev + i * .08, "pop", .6] for i in range(5)], [tells, "ding", .6],
  [own - .05, "whoosh", .6], [own, "pop", .7], [own + .12, "pop", .7], [bef - .05, "whoosh", .6], [bef + .05, "thud", .7], *[[at(w), "warn", .35] for w in ("sends", "buys", "deletes")], [at("asks"), "pop", .7], [first + .02, "key", 1], [first + .06, "ding", .7],
  *[[at(w) + .14, "thud", .9] for w in ("windows", "mac", "linux")], [run - .05, "whoosh", .6], [run + .08, "thud", .6], [loc + .02, "key", .8], [loc + .06, "sparkle", .5], [gpt - .02, "whoosh", .4], [gpt + .4, "key", .8],
  [thing - .05, "whoosh", .6], [thing, "boom", .6], *[[paid + .13 + i * .075, "tick", .7] for i in range(9)], [cta - .05, "whoosh", .6], *[[word - .08 + i * .1, "key", .7] for i in range(3)], [word + .26, "send", .8], [send, "ding", .8], [link + .27, "key", .8], [link + .32, "sparkle", .5]]
json.dump({"duration": END, "bpm": 126, "drums": [[0, free - .05], [hit, thing - .05], [cta, END]], "stop": [[free - .02, hit - .02], [thing, paid - .05]], "music_db": -17, "sfx_db": -11, "clear": True,
  "sfx": [[round(max(a, 0), 2), b, c] for a, b, c in sorted(fx)]}, open("cues.json", "w"))
print(END)
