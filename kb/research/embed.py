"""Text embeddings for the research knowledge base (multilingual-e5-base, ONNX, CPU).

Needs numpy, onnxruntime and tokenizers, and the model files in kb/research/models/multilingual-e5-base/
(model.onnx and tokenizer.json from https://huggingface.co/intfloat/multilingual-e5-base, folder onnx/).
The model location can be overridden with the XAI_KB_MODEL environment variable.

    python -X utf8 -B kb/research/embed.py build      # write xai_kb_vectors.npz next to xai_kb.sqlite3
    python -X utf8 -B kb/research/embed.py status

`build` reuses the vector of every record whose text is unchanged, so a weekly rebuild only embeds new records.
"""
import argparse
import hashlib
import json
import os
import sqlite3
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
MODEL_NAME = "intfloat/multilingual-e5-base"
MODEL_DIR = Path(os.environ.get("XAI_KB_MODEL") or HERE / "models" / "multilingual-e5-base")
MAX_TOKENS = 512
VECTORS = "xai_kb_vectors.npz"


class Unavailable(Exception):
    """Semantic search cannot run on this machine (package or model file missing)."""


def need():
    try:
        import numpy  # noqa: F401
        import onnxruntime  # noqa: F401
        import tokenizers  # noqa: F401
    except ImportError as e:
        raise Unavailable(f"語意搜尋需要 numpy、onnxruntime、tokenizers（缺 {e.name}）：python -m pip install --user numpy onnxruntime tokenizers")
    for f in ("model.onnx", "tokenizer.json"):
        if not (MODEL_DIR / f).is_file():
            raise Unavailable(f"找不到模型檔 {MODEL_DIR / f}；請執行 python -X utf8 -B \"{HERE / 'bootstrap.py'}\" --model，"
                              f"或從 https://huggingface.co/{MODEL_NAME}（onnx 資料夾）下載 model.onnx 與 tokenizer.json 放到該資料夾。")


class Embedder:
    def __init__(self, threads=0):
        need()
        import onnxruntime as ort
        from tokenizers import Tokenizer
        self.tok = Tokenizer.from_file(str(MODEL_DIR / "tokenizer.json"))
        self.tok.enable_truncation(max_length=MAX_TOKENS)
        self.tok.enable_padding(pad_id=self.tok.token_to_id("<pad>") or 1, pad_token="<pad>")
        opt = ort.SessionOptions()
        if threads:
            opt.intra_op_num_threads = threads
        self.sess = ort.InferenceSession(str(MODEL_DIR / "model.onnx"), opt, providers=["CPUExecutionProvider"])
        self.inputs = {i.name for i in self.sess.get_inputs()}

    def encode(self, texts, kind, batch=16):
        """kind is 'query' or 'passage' (the e5 models are trained with these prefixes). Returns unit vectors (float32)."""
        import numpy as np
        out = np.zeros((len(texts), 768), dtype=np.float32)
        order = sorted(range(len(texts)), key=lambda i: len(texts[i]))        # similar lengths per batch = less padding
        for s in range(0, len(order), batch):
            idx = order[s:s + batch]
            enc = self.tok.encode_batch([f"{kind}: {texts[i]}" for i in idx])
            ids = np.array([e.ids for e in enc], dtype=np.int64)
            mask = np.array([e.attention_mask for e in enc], dtype=np.int64)
            feed = {"input_ids": ids, "attention_mask": mask}
            if "token_type_ids" in self.inputs:
                feed["token_type_ids"] = np.zeros_like(ids)
            hidden = self.sess.run(None, feed)[0]                            # (batch, tokens, 768)
            m = mask[:, :, None].astype(np.float32)
            v = (hidden * m).sum(1) / np.clip(m.sum(1), 1e-9, None)           # mean over real tokens
            out[idx] = v / np.clip(np.linalg.norm(v, axis=1, keepdims=True), 1e-12, None)
        return out


def records(db):
    """(kind, id, text) for everything that gets a vector. The text is what a reader would use to judge relevance."""
    for r in db.execute("SELECT loop_id, name, title, P1, P2, P3 FROM loops ORDER BY loop_id"):
        yield "loop", r[0], " ".join(x for x in (r[1], r[2], r[3], r[4], r[5]) if x)
    for r in db.execute("SELECT cand_id, title, research_purpose, component, gap, abstract FROM candidates ORDER BY cand_id"):
        yield "candidate", r[0], " ".join(x for x in r[1:] if x)


def digest(text):
    return hashlib.sha1((MODEL_NAME + "\0" + text).encode("utf-8")).hexdigest()


def load(path):
    import numpy as np
    if not Path(path).is_file():
        raise Unavailable(f"找不到向量檔 {path}；請執行 python -X utf8 -B {HERE / 'embed.py'} build")
    try:
        z = np.load(path, allow_pickle=False)
        return {"kinds": z["kinds"], "ids": z["ids"], "hashes": z["hashes"], "vectors": z["vectors"], "meta": json.loads(str(z["meta"]))}
    except Exception as e:                       # corrupt, empty or foreign file
        raise Unavailable(f"向量檔 {path} 無法讀取（{type(e).__name__}: {e}）；請重新執行 python -X utf8 -B {HERE / 'embed.py'} build")


def build(db_path, out_path, quiet=False):
    import numpy as np
    db = sqlite3.connect(Path(db_path).resolve().as_uri() + "?mode=ro", uri=True)
    site = dict(db.execute("SELECT key, value FROM meta").fetchall()).get("site_build")
    recs = list(records(db))
    db.close()
    hashes = [digest(t) for _, _, t in recs]
    old = {}
    partial = Path(str(out_path) + ".partial.npz")          # checkpoints of an interrupted build; the real file is always complete
    for src in (out_path, partial):
        if Path(src).is_file():
            try:
                z = load(src)
                if z["meta"].get("model") == MODEL_NAME:
                    old.update({h: v for h, v in zip(z["hashes"].tolist(), z["vectors"])})
            except Unavailable:
                pass
    todo = [i for i, h in enumerate(hashes) if h not in old]
    vec = np.zeros((len(recs), 768), dtype=np.float16)
    for i, h in enumerate(hashes):
        if h in old:
            vec[i] = old[h]
    meta = {"model": MODEL_NAME, "max_tokens": MAX_TOKENS, "site_build": site, "n": len(recs), "dim": 768,
            "text": {"loop": "name title P1 P2 P3", "candidate": "title research_purpose component gap abstract"}}
    tmp = Path(str(out_path) + ".tmp.npz")

    def save(done, final=False):
        keep = [i for i in range(len(recs)) if hashes[i] in old or i in done]
        assert not final or len(keep) == len(recs)
        np.savez(tmp, kinds=np.array([recs[i][0] for i in keep]), ids=np.array([recs[i][1] for i in keep]),
                 hashes=np.array([hashes[i] for i in keep]), vectors=vec[keep],
                 meta=np.array(json.dumps({**meta, "n": len(keep), "complete": final}, ensure_ascii=False)))
        os.replace(tmp, out_path if final else partial)
        if final and partial.exists():
            partial.unlink()
    if todo:
        emb = Embedder()
        t0 = time.time()
        step, done_set = 320, set()
        for s in range(0, len(todo), step):
            part = todo[s:s + step]
            vec[part] = emb.encode([recs[i][2] for i in part], "passage").astype(np.float16)
            done_set.update(part)
            if (s // step) % 5 == 4:
                save(done_set)                   # checkpoint: an interrupted build resumes from here
            if not quiet:
                done = s + len(part)
                rate = done / max(time.time() - t0, 1e-9)
                print(f"embedded {done}/{len(todo)}  {rate:.1f}/s  about {(len(todo) - done) / rate / 60:.0f} min left", flush=True)
    save(set(todo), final=True)
    return f"{len(recs)} vectors ({len(todo)} newly embedded, {len(recs) - len(todo)} reused), site build {site}"


def main():
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8")
        except Exception:
            pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["build", "status"])
    ap.add_argument("--db", default=str(HERE / "xai_kb.sqlite3"))
    ap.add_argument("--out", default=str(HERE / VECTORS))
    a = ap.parse_args()
    try:
        if a.cmd == "build":
            print(build(a.db, a.out))
        else:
            try:
                import numpy  # noqa: F401
            except ImportError:
                raise Unavailable("需要 numpy：python -m pip install --user numpy")
            z = load(a.out)
            db = sqlite3.connect(Path(a.db).resolve().as_uri() + "?mode=ro", uri=True)
            now = dict(db.execute("SELECT key, value FROM meta").fetchall()).get("site_build")
            cur = {digest(t) for _, _, t in records(db)}
            have = set(z["hashes"].tolist())
            print(json.dumps({**z["meta"], "knowledge_base_build": now, "records_without_vector": len(cur - have),
                              "up_to_date": cur <= have and z["meta"].get("site_build") == now}, ensure_ascii=False, indent=1))
    except Unavailable as e:
        print(str(e))
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
