"""Prepare candidate decisions and their display vocabulary for both search interfaces."""
import json
import re
from pathlib import Path

TERMS_FILE = Path(__file__).with_name("rules") / "candidate_filters.json"
FORMAL_MAPPING_TERMS = {
    "M2/add-on module": {"label": "附加模組", "help": "為模型額外配置的模組。"},
    "M2/forward activation": {"label": "前向計算的激活值", "help": "模型前向計算中產生的激活值。"},
    "M2/gradient / freeze mask": {"label": "梯度或凍結遮罩", "help": "遮蔽梯度或限制參數更新的遮罩。"},
    "M2/topology": {"label": "模型拓撲", "help": "模型元件及其連接關係。"},
    "M3/add-on memory": {"label": "附加記憶體", "help": "模型額外讀取或寫入的記憶體。"},
    "V1/correlational / qualitative": {"label": "相關性或定性證據", "help": "論文對讀數本身提供相關性或定性證據。"},
    "U2/set sampling weights": {"label": "取樣比例", "help": "依讀數調整訓練樣本或經驗軌跡的抽樣機率。"},
    "U2/patch environment": {"label": "修補環境", "help": "依讀數修改訓練環境。"},
    "U2/projection removal": {"label": "移除方向投影", "help": "移除向量在指定方向上的投影分量。"},
    "pi1/continuous proportional": {"label": "連續比例控制", "help": "由另外算出的逐單位讀數決定介入強度或目標值。"},
    "pi1/conditional routing": {"label": "條件式路由", "help": "依讀數所滿足的條件選擇處理路徑。"},
    "pi1/closed-form solve": {"label": "閉式求解", "help": "以閉式解計算介入值。"},
    "pi1:selection / ranking": {"label": "選擇或排序", "help": "依讀數選出部分項目，或調整候選項目的排序。"},
    "view.02": {"label": "互動式與人在迴路", "help": "真人或模擬人在迴路執行時逐案例或逐輪決定介入，且迴路層級為 L1 或 L2。"},
    "view.08": {"label": "安全監測回饋", "help": "讀數作為安全監測訊號，並用來決定介入。"},
    "mech.01": {"label": "訓練資料介入", "help": "依讀數選擇、調整或增補訓練資料、軌跡或環境。"},
    "mech.02": {"label": "訓練目標介入", "help": "讀數或其衍生量出現在訓練的 loss 或 reward。"},
    "mech.03": {"label": "訓練更新限制", "help": "依讀數限制訓練時的參數更新方式。"},
    "mech.04": {
        "label": "訓練後編輯",
        "help": "部署前依讀數將一次性的改動存入模型參數或結構。",
    },
    "mech.05": {"label": "推論內部介入", "help": "推論時改動模型內部的前向計算。"},
    "mech.06": {"label": "推論輸出介入", "help": "推論時改動解碼分布或輸出選擇。"},
    "mech.07": {"label": "推論輸入介入", "help": "推論時改動輸入、提示或 context。"},
    "mech.08": {"label": "推論 KV cache 介入", "help": "改動寫回 KV cache 的內容，影響後續讀取。"},
}


def apply_reviews(papers, results_dir):
    reviews = {}
    for name in ("candidates.jsonl", "needs_review.jsonl", "reviewed_other.jsonl"):
        path = results_dir / name
        if path.is_file():
            for line in path.read_text(encoding="utf-8-sig").splitlines():
                if not line.strip():
                    continue
                review = json.loads(line)
                paper_id = review["id"]
                if paper_id in reviews:
                    raise ValueError(f"Duplicate candidate decision for {paper_id} in {path}")
                reviews[paper_id] = review

    for paper in papers:
        review = reviews.get(paper["id"], paper.get("review"))
        category = (paper.get("category") or "").lower()
        if paper["status"] == "withdrawn" or "withdraw" in category or "retract" in category:
            paper["decision"] = "withdrawn"
            if review:
                paper["review"] = review
        elif review:
            paper["decision"] = review["status"]
            paper["review"] = review
        else:
            paper["decision"] = "unreviewed"


def filter_terms(papers):
    terms = json.loads(TERMS_FILE.read_text(encoding="utf-8"))
    registered_mappings = set(terms["mappings"])
    mapped_codes = set()
    for paper in papers:
        if paper["decision"] not in terms["decisions"]:
            raise ValueError(f"{paper['id']}: unknown candidate decision {paper['decision']}")
        review = paper.get("review", {})
        for role in review.get("roles", []):
            if ("π" if role == "pi" else role) not in terms["roles"]:
                raise ValueError(f"{paper['id']}: add a Chinese role label for {role} in {TERMS_FILE.name}")
        for mapping in review.get("mapping", []):
            code = mapping.get("target")
            if not isinstance(code, str) or not code.strip():
                raise ValueError(f"{paper['id']}: mapping.target needs a nonempty code")
            if code in terms["roles"]:
                continue
            mapped_codes.add(code)
            if code in registered_mappings:
                continue
            formal_code = code.removeprefix("MECH/")
            if formal_code in FORMAL_MAPPING_TERMS:
                terms["mappings"].setdefault(code, FORMAL_MAPPING_TERMS[formal_code])
                continue
            label = mapping.get("label_zh")
            if not label:
                continue
            if not re.search(r"[㐀-鿿]", label):
                raise ValueError(f"{paper['id']}: label_zh for {code} needs a Chinese name")
            entry = terms["mappings"].setdefault(code, {"label": label, "help": mapping.get("description_zh", "")})
            if entry["label"] != label:
                raise ValueError(f"{paper['id']}: conflicting Chinese labels for {code}")
    missing = mapped_codes - terms["mappings"].keys()
    if missing:
        raise ValueError(f"Supply label_zh or add these codes to {TERMS_FILE.name}: {sorted(missing)}")
    return terms
