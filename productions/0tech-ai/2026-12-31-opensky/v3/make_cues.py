#!/usr/bin/env python3
"""Sounds for version 2, each on the moment the eye sees it. [time, name, gain, left -1 .. right 1]"""
import json
W = json.load(open("words.json")); at = lambda w, n=1: [q["start"] for q in W if "".join(c for c in q["text"].lower() if c.isalnum()) == w][n - 1]
C = dict(desk=at("you"), dive=at("openai"), till=at("it", 2), logo=at("its"), down=at("say"), shop=at("ask"), ptr=at("it", 4), asks=at("before"), sys=at("windows"), local=at("run"), gpt=at("or", 2), extra=at("one", 2), phone=at("comment")); C = {k: v - .05 for k, v in C.items()}; hit = at("free")
fx = [[0, "zip", .5, 0], [.2, "hit", .9, 0], [at("hundred"), "land", .9, -.4], [at("month") - .02, "land", 1, .4],
  [1.16, "whoosh", .5, 0], [1.33, "land", .6, 0], [1.59, "tick", .9, -.1], [1.65, "tick", .9, .1], [1.71, "land", .7, 0], [C["desk"] + .02, "land", .6, 0], [at("you") + .2, "pop", .6, -.2], [at("uses") - .1, "tick", .6, -.3], [at("uses") + .38, "key", 1, .3],
  [C["dive"] - .25, "suck", .7, 0], [C["dive"], "whoosh", .8, .3], [C["till"] - .25, "zip", .7, 0], [C["till"] + .1, "land", 1, 0], [at("pro") - .25, "tick", .7, .1], [at("pro"), "ding", .6, .1],
  [hit - .42, "suck", .9, 0], [hit, "hit", 1.2, 0], [hit + .03, "glass", .5, .3], [hit + .2, "pop", .8, 0],
  [C["logo"] - .3, "suck", .7, 0], [C["logo"], "whoosh", .8, 0], [at("opensky"), "glass", .5, 0], [C["down"] - .2, "zip", .6, -.3], [C["down"], "pop", .7, -.4],
  *[[at("open") - .05 + i * .09, "key", .4, -.3 + i * .07] for i in range(8)], [at("downloads") - .14, "slash", .5, 0], [at("downloads") + .3, "land", .6, 0], [C["down"] + .1, "land", .5, 0], [at("done"), "ding", .7, .2],
  [C["shop"] - .2, "zip", .7, -.5], [C["shop"], "whoosh", .7, .5], [at("product") - .06, "pop", .7, 0], [at("finds"), "whoosh", .5, 0], [at("reviews") - .06, "pop", .6, .2], [at("tells") + .05, "glass", .4, -.2],
  [C["ptr"] - .22, "suck", .7, 0], [C["ptr"], "pop", .8, 0], [at("blue"), "tick", .6, -.3], [at("keep") - .1, "whoosh", .5, .5], [at("yours"), "pop", .6, .5],
  [C["asks"] - .22, "zip", .7, 0], [C["asks"] + .05, "warn", .45, 0], [at("buys") - .04, "land", .6, .3], [at("deletes") - .04, "land", .7, -.3], [at("asks"), "pop", .6, .2], [at("first") + .1, "key", 1.1, .3],
  [C["sys"] - .04, "whoosh", .6, .3], [C["sys"] + .1, "land", .9, -.3], [at("mac") + .02, "land", .9, .3], [at("linux") + .02, "land", 1, 0], [C["local"] - .26, "suck", .8, 0], [C["local"] + .02, "land", .5, 0], [at("own", 2), "pop", .5, 0],
  [C["gpt"] - .16, "whoosh", .7, -.3], [at("chatgpt") + .32, "key", 1, .3], [C["extra"] - .2, "zip", .7, -.5], [C["extra"] + .04, "land", .9, 0], [at("paid"), "slash", .5, .5], [at("cost"), "land", .7, .3],
  [C["phone"] - .22, "zip", .7, .5], [C["phone"], "whoosh", .6, -.5], *[[at("sky") - .12 + i * .1, "key", .7, .1] for i in range(3)], [at("sky") + .15, "send", .7, .3], [at("send") + .1, "ding", .7, -.1], [at("real"), "glass", .5, .2]]
B = 4 * 60 / 126.1; json.dump({"duration": 26.7, "bpm": 126.1, "offset": round(hit - 4 * B, 4), "music_db": -10, "sfx_db": -9,
  "parts": [[-2, C["till"], "full"], [C["till"], hit, "intro"], [hit, C["asks"], "full"], [C["asks"], C["sys"], "intro"], [C["sys"], C["extra"], "full"], [C["extra"], C["phone"], "break"], [C["phone"], 26.7, "lift"]],
  "drops": [hit, C["sys"], C["phone"]], "stop": [[hit - .34, hit - .005]], "sfx": [[round(max(a, 0), 3), b, g, p] for a, b, g, p in sorted(fx)]}, open("cues.json", "w"))
