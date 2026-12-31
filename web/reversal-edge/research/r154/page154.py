"""Round 154: puts the eleven helpers into the page's document "Walk-forward" (lab/walk), next to what round 151's page151.py wrote. Nothing after 2019 is read.
RE_WORK=... RE_SCRATCH=... python3 page154.py <walk.json> <out folder>     -> walk.json with the block "help", and practice154_wins.json here (how often a trade won, what the best tenth brought)"""
import os, sys, json, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
J = lambda n: json.load(open(os.path.join(HERE, n)))


def wins():
    """every trade counted once: the Saudi shares, price only, 2004-19"""
    import help154 as H
    B, W = H.library_(); R = H.results(B, H.helpers(B, W, H.papers(B, False))); g = R[(R.y >= 2004) & R.base.notna()]; b = np.sort(g.base.values)[::-1]; n = len(b) // 10
    return dict(trades=len(g), won={k: [round(100 * float((g[k] > 0).mean()), 1), round(100 * float(g[k].mean()), 2)] for k in ("base", "x1", "x5")}, top=round(100 * float(b[:n].sum() / b.sum())), rest=round(100 * float(b[n:].mean()), 2))


if __name__ == "__main__":
    src, out = sys.argv[1:3]; w, s, l = (J(f"practice154_{k}.json") for k in ("world", "saudi", "live")); z = wins(); json.dump(z, open(os.path.join(HERE, "practice154_wins.json"), "w"), indent=1); D = json.load(open(src))
    D["help"] = dict(world=[sum(w["trades"].values()), sum(v > 0 for v in w["trades"].values())], rows=[[k, round(s["helpers"][k]["diff"], 2), round(v["diff"], 2), v["countries"], round(l["helpers"][k]["diff"], 2)] for k, v in w["helpers"].items()], **z)
    t = json.dumps(D, separators=(",", ":")); open(os.path.join(out, "walk.json"), "w").write(t); print(len(t), "bytes;", json.dumps(D["help"]))
