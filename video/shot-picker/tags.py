"""Sort every shot in the shot library by what is in it, so shots can be found without knowing the films.

    uv run --python 3.12 --with torch --with open_clip_torch --with pillow --with numpy python tags.py

Each shot's thumbnail is looked at by CLIP (an image-and-text model, ViT-L-14 trained on LAION-2B; runs on this Mac,
nothing is sent anywhere; the weights download once from Hugging Face). CLIP scores how well a picture matches a line
of text. For each CATEGORY, its descriptions compete with PLAIN ones (an ordinary film still, a title card, a dark
frame...); the category's score, 0..1, is its share of that vote. The picker sorts by it: click "legs" and the most
clearly-legs shots come first. A score is a ranking, not a verdict: the top of each list is reliable, the tail is not.

A shot CLIP reads as text is marked a title card (hidden in the picker), catching intertitles shotlib.py missed.
"in colour" is measured, not CLIP: a fifth of the frame is saturated (hand-coloured, tinted, Technicolor).

The image embeddings are kept so the picker can also search by free text ("a woman with a fan").
Scores and embeddings go into the library in ~/Movies/shot-library/. Re-run after shotlib.py: only new shots are looked at.
"""
import json, os
import numpy as np
import torch, open_clip
from PIL import Image

LIB = os.path.expanduser("~/Movies/shot-library")
MODEL, PRETRAINED, DIM = "ViT-L-14", "laion2b_s32b_b82k", 768
SCALE = 100.0                                         # CLIP's own logit scale
PLAIN = ["a still from an old black and white silent film", "people talking in a room", "an interior of a house",
         "a street scene", "a landscape", "a blurry dark film frame", "a grey blank film frame", "a person standing in a room"]
TEXT = ["a title card with words", "text on a screen", "an intertitle from a silent film", "a film credits screen", "a logo"]
TAG_AT = 0.35                                         # the score above which a shot counts toward a category's total

# The categories, in the order the picker shows them: group -> {category: descriptions}
CATEGORIES = {
    "bodies": {
        "female body": ["a woman's full figure from head to toe", "a dancing girl in a short revealing costume", "a woman posing in a bathing suit", "a showgirl showing her legs"],
        "male body": ["a full-length view of a man's body", "a muscular man posing", "a bare-chested strongman"],
        "bare skin": ["a semi-nude woman", "a woman in lingerie", "a bare-chested man", "bare shoulders and back"],
        "undressing": ["a woman undressing", "a striptease", "a woman taking off her stockings"],
        "legs": ["a close-up of a woman's legs", "legs in stockings", "dancing legs and feet"],
        "hands": ["a close-up of hands", "a hand reaching out"],
        "faces": ["a close-up of a face filling the frame", "a dramatic close-up of an actor's face"],
        "eyes": ["an extreme close-up of an eye", "staring wide eyes"],
    },
    "people": {
        "couples & kisses": ["a man and a woman embracing", "a couple kissing"],
        "chorus lines": ["a line of chorus girls dancing", "a group of showgirls on stage"],
        "crowds": ["a crowd of people", "a large audience", "many people marching"],
    },
    "movement": {
        "dancing": ["a person dancing", "a dancer twirling", "a woman dancing alone"],
        "flowing fabric": ["a serpentine dance with a billowing dress", "flowing fabric swirling", "a woman waving long veils"],
        "fans & feathers": ["a fan dancer", "a woman in a feathered costume", "ostrich feather fans"],
        "fighting": ["two people fighting", "a boxing match", "a sword fight"],
    },
    "sea & swords": {
        "ships & sailing": ["a sailing ship on the sea", "a pirate ship with sails", "sailors on a ship's deck", "a galley with oars"],
        "sword fights": ["two men fighting with swords", "a sword duel", "a swashbuckler fencing"],
        "knights & crusades": ["knights in armour", "crusaders on horseback with banners", "a medieval army", "a castle"],
        "trees & forest": ["a forest of tall trees", "trees in the wind", "a dark wood"],
        "night": ["a scene at night", "moonlight", "torches in the dark"],
    },
    "strange": {
        "devils & monsters": ["a devil with horns", "a monster", "a vampire", "a skeleton", "a ghost"],
        "witches": ["a witch", "witches dancing around a fire", "a witches' sabbath"],
        "fantasy & tricks": ["a magician performing a trick", "a person appearing out of smoke", "a fantastical painted stage set"],
    },
    "things": {
        "machines": ["industrial machinery", "gears and pistons", "a factory machine", "a robot"],
        "animals": ["a photo of a horse", "a photo of a dog", "a photo of a cat", "a photo of a bird", "a photo of a rooster"],
        "fire & smoke": ["fire", "smoke", "an explosion", "flames"],
        "water": ["water", "the sea", "waves", "a swimming pool"],
        "sky & moon": ["the moon", "stars in the night sky", "clouds in the sky"],
        "city": ["city streets with buildings", "a crowded street", "skyscrapers"],
        "vehicles": ["a car", "a train", "an airplane", "a ship"],
        "spirals & shapes": ["an abstract geometric pattern", "a spiral", "circles and shapes", "an optical illusion"],
        "stage": ["a theatre stage with performers", "a stage show with a curtain"],
    },
}


def colourful(path):
    a = np.asarray(Image.open(path).convert("HSV"), np.float32) / 255
    return float(((a[..., 1] > 0.35) & (a[..., 2] > 0.2)).mean()) > 0.2


def load_model():
    dev = "mps" if torch.backends.mps.is_available() else "cpu"
    model, _, pre = open_clip.create_model_and_transforms(MODEL, pretrained=PRETRAINED, device=dev); model.eval()
    tok = open_clip.get_tokenizer(MODEL)

    def text(lines):
        with torch.no_grad():
            t = model.encode_text(tok(lines).to(dev)); return (t / t.norm(dim=-1, keepdim=True)).float().cpu().numpy()
    return model, pre, text, dev


def main():
    ipath = os.path.join(LIB, "index.json"); idx = json.load(open(ipath))
    epath, kpath = os.path.join(LIB, f"embeddings-{MODEL}.npy"), os.path.join(LIB, f"embeddings-{MODEL}_ids.json")
    emb = np.load(epath) if os.path.exists(epath) else np.zeros((0, DIM), np.float32)
    ids = json.load(open(kpath)) if os.path.exists(kpath) else []
    have = set(ids); todo = [s for s in idx["shots"] if s["id"] not in have]
    model, pre, text, dev = load_model()
    print(f"{len(todo)} shots to look at on {dev}", flush=True)
    with torch.no_grad():
        new = []
        for i in range(0, len(todo), 128):
            batch = torch.stack([pre(Image.open(os.path.join(LIB, "thumbs", s["thumb"])).convert("RGB")) for s in todo[i:i + 128]]).to(dev)
            e = model.encode_image(batch); new.append((e / e.norm(dim=-1, keepdim=True)).float().cpu().numpy())
            print(f"  {min(i + 128, len(todo))}/{len(todo)}", flush=True)
    if new:
        emb = np.concatenate([emb] + new); ids += [s["id"] for s in todo]
        np.save(epath, emb.astype(np.float32)); json.dump(ids, open(kpath, "w"))

    plain = text(PLAIN + TEXT); scores = {}
    for group in CATEGORIES.values():
        for cat, lines in group.items():
            lg = SCALE * (emb @ np.concatenate([text(lines), plain]).T); lg -= lg.max(axis=1, keepdims=True)
            p = np.exp(lg); p /= p.sum(axis=1, keepdims=True); scores[cat] = p[:, :len(lines)].sum(axis=1)
    lg = SCALE * (emb @ plain.T); lg -= lg.max(axis=1, keepdims=True); p = np.exp(lg); p /= p.sum(axis=1, keepdims=True)
    textish = p[:, len(PLAIN):].sum(axis=1)

    row = {sid: n for n, sid in enumerate(ids)}; counts = {}
    for s in idx["shots"]:
        n = row.get(s["id"])
        if n is None:
            continue
        if textish[n] > 0.6:
            s["title"] = True
        s["cat"] = {} if s.get("title") else {c: round(float(v[n]), 2) for c, v in scores.items() if v[n] >= 0.05}
        if colourful(os.path.join(LIB, "thumbs", s["thumb"])):
            s["cat"]["in colour"] = 1.0
        s.pop("tags", None); s.pop("tagscore", None)
        for c, v in s["cat"].items():
            if v >= TAG_AT:
                counts[c] = counts.get(c, 0) + 1
    idx["categories"] = dict({g: list(c) for g, c in CATEGORIES.items()}, look=["in colour"])
    idx["counts"] = counts; idx["clip"] = dict(model=MODEL, pretrained=PRETRAINED, tag_at=TAG_AT)
    tmp = ipath + ".tmp"; json.dump(idx, open(tmp, "w")); os.replace(tmp, ipath)
    print("titles:", sum(1 for s in idx["shots"] if s.get("title")))
    for k, v in sorted(counts.items(), key=lambda kv: -kv[1]):
        print(f"  {v:6d}  {k}")


if __name__ == "__main__":
    main()
