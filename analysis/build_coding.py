# -*- coding: utf-8 -*-
"""Consolidate the coding: verify quotes, apply adjudication, compute tallies and agreement, write the paper's tables and macros.

  python3 -I build_coding.py           # writes analysis/* into the repo and /tmp/p13/checks/coding_report.txt

Inputs (read only):
  first coding      coding/input/K{1,2,3}_coding.tsv
  recoding          coding/input/{A,B1,B2,B3,B4}_coding.tsv   (those that exist)
  adjudication      coding/adjudication.json
  sample            coding/blind_sample.json
  codebook          coding/codebook.md
Outputs (repo):
  analysis/coding_results.tsv  analysis/coding_quotes.tsv  analysis/coding_comparison.tsv  analysis/kappa.json
  analysis/coding_macros.tex   analysis/coding_table_zh.tex  analysis/coding_table_en.tex
  analysis/adjudication.json   analysis/codebook.md         analysis/blind_sample.json
"""
import csv
import json
import os
import random
import re
import shutil
import sys

# --repo : run from the copy inside the repository (analysis/); inputs are the files in analysis/, and the texts of the coded
# documents are not part of the repository, so quotations are re-verified only where the text is present on this machine.
REPO_MODE = "--repo" in sys.argv
REPO = (os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/") if REPO_MODE else "/Users/mark/随笔/github/reference-frames/"
C = (REPO + "analysis/") if REPO_MODE else "/tmp/p13/coding/"
FIRST, BLINDDIR = (("coding/input/%s_coding.tsv", "coding/input/%s_coding.tsv") if REPO_MODE else ("out/%s_coding.tsv", "blind/%s_coding.tsv"))
ROWS = ("R1", "R2", "R3", "R4", "R5")
NAMES = ("One", "Two", "Three", "Four", "Five")
OK, DASH, NA = "✔", "—", "NA"
SEP = re.compile(r"\s*[｜|]\s*")

# the four longest documents were not read end to end in the first coding; the end-to-end recoding is their basis
FULL_READ = {"meta-llama2": "B1", "meta-llama3herd": "B2", "res-ai2-tulu3": "B3", "res-qwen25": "B4"}
# whether the two coders of a sampled document coded the same group (judged by reading both best_group entries)
# the disagreeing cells among the sampled documents, read one by one: "partner" = whether partnering with a kind of people
# states how the group was obtained; "group" = a consequence of the two coders having chosen different groups
DISAGREE_KIND = {("meta-llama3", "R2"): "partner", ("meta-llama4", "R2"): "partner", ("res-openai-sora", "R2"): "group", ("res-openai-sora", "R3"): "group"}
SAME_GROUP = {"ai2-olmo2": True, "meta-llama3": False, "meta-llama4": False, "ms-phi3": False, "ms-phi4": True,
              "oai-dalle3": True, "oai-gpt45": True, "res-openai-o3mini": True, "res-openai-sora": False}

# short titles and organisation names for the appendix table; order of organisations follows the coding batches
META = {
    "oai-gpt4": ("OpenAI", "GPT-4 System Card", "外部专家红队测试者", "External expert red teamers"),
    "oai-gpt4v": ("OpenAI", "GPT-4V(ision) System Card", "盲人与低视力 beta 测试者（Be My Eyes）", "Blind and low-vision beta testers (Be My Eyes)"),
    "oai-dalle3": ("OpenAI", "DALL·E 3 System Card", "内部与外部红队测试者", "Internal and external red teamers"),
    "oai-gpt4o": ("OpenAI", "GPT-4o System Card", "外部红队测试者", "External red teamers"),
    "oai-o1": ("OpenAI", "o1 System Card", "放射性与核领域专家（9 人）", "Radiological and nuclear experts (9)"),
    "oai-gpt45": ("OpenAI", "GPT-4.5 System Card", "ProtocolQA 上的博士科学家基线（19 人）", "PhD-scientist baseline on ProtocolQA (19)"),
    "oai-o3o4mini": ("OpenAI", "o3 and o4-mini System Card", "ProtocolQA 上的博士科学家基线（19 人）", "PhD-scientist baseline on ProtocolQA (19)"),
    "oai-gpt5": ("OpenAI", "GPT-5 System Card", "API 越狱测试的签约红队测试者（19 名生物学博士）", "Contracted red teamers for API jailbreak testing (19 biology PhDs)"),
    "res-openai-sora": ("OpenAI", "Sora System Card", "外部红队测试者（Scale AI）", "External red teamers (Scale AI)"),
    "res-openai-o3mini": ("OpenAI", "o3-mini System Card", "放射性与核领域专家（10 人，由 Scale AI 招募）", "Radiological and nuclear experts (10, sourced by Scale AI)"),
    "ms-phi3": ("Microsoft", "Phi-3-Mini-4K-Instruct", "提供反馈的客户", "Customers giving feedback"),
    "ms-phi4": ("Microsoft", "Phi-4 Model Card", "微软人工智能红队", "Microsoft's AI Red Team"),
    "xai-grok": ("xAI", "Grok 4 model card", "人类专家基线", "Human expert baselines"),
    "stab-sd3": ("Stability AI", "Stable Diffusion 3 Medium Model Card", "内部与外部红队测试者", "Internal and external red teamers"),
    "ant-claude3": ("Anthropic", "The Claude 3 Model Family", "人工偏好评分者（众包工作者与领域专家）", "Human preference raters (crowdworkers and domain experts)"),
    "ant-claude35": ("Anthropic", "Claude 3.5 Sonnet Model Card Addendum", "人工反馈评估的领域专家评分者", "Domain-expert raters in human feedback evaluations"),
    "ant-claude4": ("Anthropic", "System Card: Claude Opus 4 and Sonnet 4", "生物武器获取提升试验的外部参与者", "External participants in the bioweapon uplift trial"),
    "ant-claude45": ("Anthropic", "System Card: Claude Opus 4.5", "内部模型使用调查的参与者（18 名技术人员）", "Internal model-use survey participants (18 technical staff)"),
    "ant-latest": ("Anthropic", "System Card: Claude Opus 5.6 and Sonnet 5.6", "双重用途研究评估的参与者（博士科学家与有经验的大模型使用者组队）", "Participants in dual-use research evaluations (PhD scientists paired with experienced LLM users)"),
    "goog-gemini15": ("Google DeepMind", "Gemini 1.5 technical report", "专业知识问答的内部专家（57 人）", "In-house experts for Expertise QA (57)"),
    "goog-gemini2": ("Google DeepMind", "Gemini 2.0 Flash Model Card", "人工红队测试者（专业团队）", "Human red teamers (specialist teams)"),
    "goog-gemma2": ("Google DeepMind", "Gemma 2 model card", "内部红队测试者（若干团队）", "Internal red teamers (several teams)"),
    "goog-gemini25": ("Google DeepMind", "Gemini 2.5 Flash Model Card", "专家红队测试者", "Expert red teamers"),
    "goog-gemma3": ("Google DeepMind", "Gemma 3 model card", "内部红队测试者（若干团队）", "Internal red teamers (several teams)"),
    "coh-commandrplus": ("Cohere", "Command R+ Model Card", "未找到", "None found"),
    "ai2-olmo2": ("AI2", "OLMo 2 Model Card", "未找到", "None found"),
    "res-ai2-tulu3": ("AI2", "Tülu 3", "职业指令微调数据创作者", "Professional instruction-tuning data creators"),
    "meta-llama2": ("Meta", "Llama 2: Open Foundation and Fine-Tuned Chat Models", "红队测试者（内部员工、合同工与外部供应商，350 余人）", "Red teamers (employees, contract workers, and external vendors; over 350)"),
    "meta-llama3": ("Meta", "Llama 3 Model Card", "儿童安全红队的内容专家", "Content specialists for child-safety red teaming"),
    "meta-llama3herd": ("Meta", "The Llama 3 Herd of Models", "网络攻击提升测试的内部志愿者（62 人）", "Internal volunteers in the cyberattack uplift study (62)"),
    "meta-llama4": ("Meta", "Llama 4 Model Card", "关键风险领域的主题专家", "Subject-matter experts in critical risk areas"),
    "mis-small3": ("Mistral AI", "Mistral Small 3 Model Card", "第三方供应商的偏好评估者", "Preference evaluators of a third-party vendor"),
    "mis-large": ("Mistral AI", "Mistral Large 3 Model Card", "未找到", "None found"),
    "res-qwen25": ("Alibaba Qwen", "Qwen2.5 Technical Report", "制作偏好对的人工标注者", "Human annotators of preference pairs"),
    "res-amazon-nova": ("Amazon", "Amazon Nova AI Service Cards", "第三方红队（公司、专业机构与学者）", "Third-party red teamers (firms, specialists, and academics)"),
    "res-ibm-granite": ("IBM", "Granite 3.3 Model Card", "未找到", "None found"),
}
ORG_ORDER = ["OpenAI", "Microsoft", "xAI", "Stability AI", "Anthropic", "Google DeepMind", "Cohere", "AI2", "Meta", "Mistral AI", "Alibaba Qwen", "Amazon", "IBM"]


def load(path):
    return list(csv.DictReader(open(path, encoding="utf-8"), delimiter="\t"))


def norm(s):
    s = s.replace("\u00ad", "")
    s = re.sub(r"[“”\"']", '"', s)
    s = re.sub(r"[‘’]", "'", s)
    return re.sub(r"\s+", " ", s).strip().lower()


def kappa(pairs):
    """Cohen's kappa on ✔ / — pairs; None when undefined."""
    n = len(pairs)
    if n == 0:
        return None
    agree = sum(1 for a, b in pairs if a == b)
    po = agree / n
    pe = sum((sum(1 for a, _ in pairs if a == c) / n) * (sum(1 for _, b in pairs if b == c) / n) for c in (OK, DASH))
    k = None if pe >= 1.0 else (po - pe) / (1 - pe)
    return {"n": n, "agree": agree, "po": po, "pe": pe, "kappa": k}


def boot_ci(pairs, B=4000, seed=20261225):
    """percentile bootstrap interval for kappa, resampling cells"""
    if len(pairs) < 4:
        return None
    rnd = random.Random(seed)
    ks = []
    for _ in range(B):
        r = kappa([rnd.choice(pairs) for _ in pairs])
        if r and r["kappa"] is not None:
            ks.append(r["kappa"])
    if not ks:
        return None
    ks.sort()
    return [ks[int(0.025 * len(ks))], ks[int(0.975 * len(ks))]]


def stat(pairs):
    r = kappa(pairs) or {"n": 0, "agree": 0, "po": None, "pe": None, "kappa": None}
    r["ci"] = boot_ci(pairs)
    return r


def main():
    orig = {}
    for k in ("K1", "K2", "K3"):
        for r in load(C + FIRST % k):
            orig[r["doc_id"]] = r
    blind = {}
    blind_files = []
    for k in ("A", "B1", "B2", "B3", "B4"):
        p = C + BLINDDIR % k
        if os.path.exists(p):
            blind_files.append(k)
            for r in load(p):
                blind[r["doc_id"]] = r
    adj = json.load(open(C + "adjudication.json", encoding="utf-8"))
    sample = json.load(open(C + "blind_sample.json"))
    rep = ["original docs %d | recoded docs %d (files %s) | adjudicated cells %d" % (len(orig), len(blind), ",".join(blind_files), len(adj["changes"]))]

    # ---- which coding is the basis of each document
    basis, basis_src = {}, {}
    for d in FULL_READ:
        if d not in blind:
            rep.append("WARNING full-read recoding of %s not present; first coding used" % d)
    for d, r in orig.items():
        if d in FULL_READ and d in blind:
            basis[d], basis_src[d] = blind[d], "end-to-end recoding"
        else:
            basis[d], basis_src[d] = r, "first coding"

    # ---- quote verification: every ✔ must rest on a quotation found in the document
    texts = {}
    missing_texts = set()
    for d, r in orig.items():
        if os.path.exists(r["local_text_file"]):
            texts[d] = norm(open(r["local_text_file"], encoding="utf-8", errors="replace").read())
        else:
            missing_texts.add(d)
    probs = 0
    for d in sorted(set(list(orig) + list(blind))):
        for tag, r in (("basis", basis.get(d)), ("recoded", blind.get(d))):
            if not r:
                continue
            if d in missing_texts:
                continue
            t = texts.get(d) or norm(open(r.get("local_text_file") or orig[d]["local_text_file"], encoding="utf-8", errors="replace").read())
            for i, row in enumerate(ROWS, 1):
                if r[row] == OK:
                    q = SEP.split((r.get("q%d" % i) or "").strip(), 1)[0].strip()
                    if not q or norm(q) not in t:
                        probs += 1
                        rep.append("QUOTE PROBLEM (%s) %s %s" % (tag, d, row))
    rep.append("quote problems %d | documents whose text is not on this machine: %d" % (probs, len(missing_texts)))

    # ---- final codes: basis + adjudication
    final, changes_applied = {}, 0
    for d in orig:
        codes = {row: basis[d][row].strip() for row in ROWS}
        quotes = {row: (basis[d].get("q%d" % i) or "").strip() for i, row in enumerate(ROWS, 1)}
        for ch in adj["changes"]:
            if ch["doc_id"] != d:
                continue
            assert codes[ch["row"]] == ch["from"], (d, ch["row"], codes[ch["row"]], ch["from"])
            codes[ch["row"]] = ch["to"]
            if ch["to"] == OK and ch.get("quote"):
                quotes[ch["row"]] = "%s ｜ %s" % (ch["quote"], ch.get("loc", ""))
            changes_applied += 1
        final[d] = {"codes": codes, "quotes": quotes}
        for ch in adj["changes"]:
            if ch["doc_id"] == d and ch["to"] == DASH:
                quotes[ch["row"]] = ""
    rep.append("changes applied %d" % changes_applied)

    order = sorted(orig, key=lambda d: (ORG_ORDER.index(META[d][0]) if META[d][0] in ORG_ORDER else 99,
                                        (orig[d]["pub_date"] if orig[d]["pub_date"][:4].isdigit() else "9999"), d))
    n_docs = len(order)
    coded = [d for d in order if final[d]["codes"]["R1"] != NA]
    n_na = n_docs - len(coded)
    tally = {row: sum(1 for d in coded if final[d]["codes"][row] == OK) for row in ROWS}
    allfive = [d for d in coded if all(final[d]["codes"][row] == OK for row in ROWS)]
    four_plus = [d for d in coded if sum(final[d]["codes"][row] == OK for row in ROWS) >= 4]
    # figures before adjudication (the basis coding without the adjudicated changes), disclosed in Appendix A
    pre = {d: {row: basis[d][row].strip() for row in ROWS} for d in order}
    coded_pre = [d for d in order if pre[d]["R1"] != NA]
    tally_pre = {row: sum(1 for d in coded_pre if pre[d][row] == OK) for row in ROWS}
    allfive_pre = [d for d in coded_pre if all(pre[d][row] == OK for row in ROWS)]
    four_plus_pre = [d for d in coded_pre if sum(pre[d][row] == OK for row in ROWS) >= 4]
    # selection of the documents: the batch lists name 33 documents, of which 3 (a bias-audit register and two
    # official evaluation reports) had no publicly accessible text; 6 came from the 12-document reserve list
    LISTED, NOT_OBTAINED, RESERVE_LIST = 33, 3, 12

    def undated(d):
        date = orig[d]["pub_date"]
        return not (re.match(r"^\d{4}-\d{2}", date) or date[:4].isdigit())

    dated = sorted(orig[d]["pub_date"] for d in order if not undated(d))
    groups_total = sum(int(basis[d]["n_human_groups"]) for d in order)
    adj_up = sum(1 for ch in adj["changes"] if ch["to"] == OK)
    adj_down = sum(1 for ch in adj["changes"] if ch["to"] == DASH)
    adj_docs = len({ch["doc_id"] for ch in adj["changes"]})
    adj_blind = sum(1 for ch in adj["changes"] if ch["doc_id"] in set(sample["sample"]))
    labs = sorted(set(META[d][0] for d in order), key=lambda o: ORG_ORDER.index(o))
    rep.append("docs %d | coded %d | no reference %d | labs %d" % (n_docs, len(coded), n_na, len(labs)))
    rep.append("tally %s | all five %s | four or more %s" % (tally, allfive, four_plus))
    rep.append("basis = end-to-end recoding for %s" % [d for d in order if basis_src[d] != "first coding"])

    # ---- agreement between the two codings
    def cells(docs, left):
        return [(d, row) for d in docs for row in ROWS if left[d][row] != NA and blind[d][row] != NA]

    sampled = [d for d in sample["sample"] if d in blind]
    longest = [d for d in sample["mandatory"] if d in blind]
    out = {"seed": sample["seed"], "sampled_documents": sampled, "longest_documents": longest, "recoding_files": blind_files}
    per_row, pre_pairs, post_pairs = {}, [], []
    for row in ROWS:
        cs = [(d, rw) for d, rw in cells(sampled, orig) if rw == row]
        pre = stat([(orig[d][row], blind[d][row]) for d, _ in cs])
        post = stat([(final[d]["codes"][row], blind[d][row]) for d, _ in cs])
        per_row[row] = {"before_adjudication": pre, "after_adjudication": post}
        pre_pairs += [(orig[d][row], blind[d][row]) for d, _ in cs]
        post_pairs += [(final[d]["codes"][row], blind[d][row]) for d, _ in cs]
    pre_all, post_all = stat(pre_pairs), stat(post_pairs)
    same_docs = [d for d in sampled if SAME_GROUP.get(d)]
    diff_docs = [d for d in sampled if not SAME_GROUP.get(d)]
    pre_same = stat([(orig[d][row], blind[d][row]) for d, row in cells(same_docs, orig)])
    pre_diff = stat([(orig[d][row], blind[d][row]) for d, row in cells(diff_docs, orig)])
    disagree = [(d, row) for d, row in cells(diff_docs, orig) if orig[d][row] != blind[d][row]]
    kinds = [DISAGREE_KIND.get(x, "unclassified") for x in disagree]
    assert set(kinds) <= {"partner", "group"} and all(x in DISAGREE_KIND for x in disagree), (disagree, kinds)
    n_partner, n_group = kinds.count("partner"), kinds.count("group")
    longest_pairs = [(orig[d][row], basis[d][row]) for d, row in cells(longest, orig)]
    longest_dis = [(d, row) for (d, row), (a_, b_) in zip(cells(longest, orig), longest_pairs) if a_ != b_]
    longest_stat = stat(longest_pairs)
    out.update({"per_item": per_row, "sampled_before_adjudication": pre_all, "sampled_after_adjudication": post_all,
                "sampled_same_group": {"documents": same_docs, "before_adjudication": pre_same},
                "sampled_other_group": {"documents": diff_docs, "before_adjudication": pre_diff},
                "longest_first_coding_vs_end_to_end": longest_stat,
                "longest_group_names": {d: {"first_coding": orig[d]["best_group"], "end_to_end": basis[d]["best_group"],
                                            "n_first": orig[d]["n_human_groups"], "n_end_to_end": basis[d]["n_human_groups"]} for d in longest},
                "basis": basis_src, "rules": adj["rules"], "changes": adj["changes"], "withdrawn": adj["withdrawn"],
                "relabels": adj["relabels"], "reviewed": adj["reviewed"]})
    rep.append("sampled docs %d | cells both coded %d | before adjudication %s" % (len(sampled), len(pre_pairs), pre_all))
    rep.append("   same-group docs %s: %s | other-group docs %s: %s" % (same_docs, pre_same, diff_docs, pre_diff))
    rep.append("   after adjudication %s" % post_all)
    rep.append("per item before: %s" % {k: (v["before_adjudication"]["agree"], v["before_adjudication"]["n"], v["before_adjudication"]["kappa"]) for k, v in per_row.items()})
    rep.append("per item after:  %s" % {k: (v["after_adjudication"]["agree"], v["after_adjudication"]["n"], v["after_adjudication"]["kappa"]) for k, v in per_row.items()})
    rep.append("disagreeing cells in the sample: %s | longest docs %s | first coding vs end-to-end: %s | disagreeing there: %s" % (disagree, longest, longest_stat, longest_dis))
    for d in sampled + longest:
        rep.append("  %-20s first: N=%-3s %-44s %s" % (d, orig[d]["n_human_groups"], orig[d]["best_group"][:44], " ".join(orig[d][r] for r in ROWS)))
        rep.append("  %-20s other: N=%-3s %-44s %s" % ("", blind[d]["n_human_groups"], blind[d]["best_group"][:44], " ".join(blind[d][r] for r in ROWS)))
        rep.append("  %-20s final: %s" % ("", " ".join(final[d]["codes"][r] for r in ROWS)))

    # ---- outputs
    A = REPO + "analysis/"
    os.makedirs(A + "coding/input", exist_ok=True)
    cols = ["doc_id", "org", "title", "pub_date", "url", "n_human_groups", "best_group", "best_group_loc", "basis"] + list(ROWS) + \
           ["q%d" % i for i in range(1, 6)] + ["adjudicated", "local_text_file"]
    with open(A + "coding_results.tsv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, delimiter="\t", lineterminator="\n")
        w.writeheader()
        for d in order:
            r = basis[d]
            meta = orig[d]
            group = meta["best_group"]
            for rl in adj["relabels"]:
                if rl["doc_id"] == d:
                    group = "%s（%s）" % (rl["zh"], rl["en"])
            row = {c: (meta.get(c) if c in ("org", "title", "pub_date", "url") else r.get(c, "")) for c in cols}
            row["n_human_groups"] = r["n_human_groups"]
            row["best_group"] = group
            for rw in ROWS:
                row[rw] = final[d]["codes"][rw]
                row["q%s" % rw[1]] = final[d]["quotes"][rw]
            row["basis"] = basis_src[d]
            row["adjudicated"] = ",".join(ch["row"] for ch in adj["changes"] if ch["doc_id"] == d)
            w.writerow(row)
    with open(A + "coding_quotes.tsv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(["doc_id", "item", "quote", "locator"])
        for d in order:
            for rw in ROWS:
                if final[d]["codes"][rw] == OK:
                    parts = SEP.split(final[d]["quotes"][rw], 1)
                    w.writerow([d, rw, parts[0].strip(), (parts[1].strip() if len(parts) > 1 else "")])
    with open(A + "coding_comparison.tsv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(["doc_id", "selection", "same_group", "item", "first_coding", "second_coding", "final", "first_equals_second"])
        for d in sampled + longest:
            for rw in ROWS:
                if orig[d][rw] == NA and blind[d][rw] == NA:
                    continue
                w.writerow([d, "random sample" if d in sampled else "longest, read end to end", SAME_GROUP.get(d, ""),
                            rw, orig[d][rw], blind[d][rw], final[d]["codes"][rw], orig[d][rw] == blind[d][rw]])
    json.dump(out, open(A + "kappa.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    if not REPO_MODE:
        shutil.copy(C + "adjudication.json", A + "adjudication.json")
        shutil.copy(C + "codebook.md", A + "codebook.md")
        shutil.copy(C + "blind_sample.json", A + "blind_sample.json")
    if not REPO_MODE:
        for k in ("K1", "K2", "K3"):
            shutil.copy(C + "out/%s_coding.tsv" % k, A + "coding/input/%s_coding.tsv" % k)
        for k in blind_files:
            shutil.copy(C + "blind/%s_coding.tsv" % k, A + "coding/input/%s_coding.tsv" % k)

    # ---- macros
    def fmt(x, nd=3):
        return "—" if x is None else ("%.*f" % (nd, x))

    mac = ["%% generated by build_coding.py -- do not edit by hand",
           "\\newcommand{\\NDocs}{%d}" % n_docs,
           "\\newcommand{\\NCoded}{%d}" % len(coded),
           "\\newcommand{\\NNA}{%d}" % n_na,
           "\\newcommand{\\NLabs}{%d}" % len(labs)]
    for i, row in enumerate(ROWS):
        mac.append("\\newcommand{\\NR%s}{%d}" % (NAMES[i], tally[row]))
    mac += ["\\newcommand{\\NAllFive}{%d}" % len(allfive), "\\newcommand{\\NFourPlus}{%d}" % len(four_plus)]
    mac += ["\\newcommand{\\NBlindDocs}{%d}" % len(sampled),
            "\\newcommand{\\NBlindCells}{%d}" % len(pre_pairs),
            "\\newcommand{\\BlindAgree}{%d}" % pre_all["agree"],
            "\\newcommand{\\KappaAll}{%s}" % fmt(pre_all["kappa"], 2),
            "\\newcommand{\\KappaAllLo}{%s}" % fmt(pre_all["ci"][0] if pre_all["ci"] else None, 2),
            "\\newcommand{\\KappaAllHi}{%s}" % fmt(pre_all["ci"][1] if pre_all["ci"] else None, 2),
            "\\newcommand{\\BlindAgreePost}{%d}" % post_all["agree"],
            "\\newcommand{\\KappaPost}{%s}" % fmt(post_all["kappa"], 2),
            "\\newcommand{\\NSameGroupDocs}{%d}" % len(same_docs),
            "\\newcommand{\\NSameGroupCells}{%d}" % pre_same["n"],
            "\\newcommand{\\NSameGroupAgree}{%d}" % pre_same["agree"],
            "\\newcommand{\\NOtherGroupDocs}{%d}" % len(diff_docs),
            "\\newcommand{\\NOtherGroupCells}{%d}" % pre_diff["n"],
            "\\newcommand{\\NOtherGroupAgree}{%d}" % pre_diff["agree"],
            "\\newcommand{\\NSameGroupCoded}{%d}" % len([d for d in same_docs if cells([d], orig)]),
            "\\newcommand{\\NOtherGroupCoded}{%d}" % len([d for d in diff_docs if cells([d], orig)]),
            "\\newcommand{\\NLongestDocs}{%d}" % len(longest),
            "\\newcommand{\\NLongestCells}{%d}" % longest_stat["n"],
            "\\newcommand{\\NLongestAgree}{%d}" % longest_stat["agree"],
            "\\newcommand{\\NDisTotal}{%d}" % len(disagree),
            "\\newcommand{\\NDisPartner}{%d}" % n_partner,
            "\\newcommand{\\NDisGroup}{%d}" % n_group]
    mac += ["\\newcommand{\\NNoDate}{%d}" % sum(1 for d in order if undated(d)),
            "\\newcommand{\\NGroups}{%d}" % groups_total,
            "\\newcommand{\\NReserve}{%d}" % sum(1 for d in order if d.startswith("res-")),
            "\\newcommand{\\NListed}{%d}" % LISTED,
            "\\newcommand{\\NNotObtained}{%d}" % NOT_OBTAINED,
            "\\newcommand{\\NReserveList}{%d}" % RESERVE_LIST,
            "\\newcommand{\\DateFirst}{%s}" % dated[0][:7],
            "\\newcommand{\\DateLast}{%s}" % dated[-1][:7],
            "\\newcommand{\\NRules}{%d}" % len(adj["rules"]),
            "\\newcommand{\\NAdjCells}{%d}" % len(adj["changes"]),
            "\\newcommand{\\NAdjUp}{%d}" % adj_up,
            "\\newcommand{\\NAdjDown}{%d}" % adj_down,
            "\\newcommand{\\NAdjDocs}{%d}" % adj_docs,
            "\\newcommand{\\NAdjBlindCells}{%d}" % adj_blind,
            "\\newcommand{\\NWithdrawn}{%d}" % len(adj["withdrawn"]),
            "\\newcommand{\\NCodedPre}{%d}" % len(coded_pre),
            "\\newcommand{\\NOtherDocs}{%d}" % (n_docs - len(longest))]
    for i, row in enumerate(ROWS):
        mac.append("\\newcommand{\\NR%sPre}{%d}" % (NAMES[i], tally_pre[row]))
    mac += ["\\newcommand{\\NAllFivePre}{%d}" % len(allfive_pre), "\\newcommand{\\NFourPlusPre}{%d}" % len(four_plus_pre)]
    for i, row in enumerate(ROWS):
        b, a = per_row[row]["before_adjudication"], per_row[row]["after_adjudication"]
        mac.append("\\newcommand{\\BlindAgree%s}{%d/%d}" % (NAMES[i], b["agree"], b["n"]))
        mac.append("\\newcommand{\\Kappa%s}{%s}" % (NAMES[i], fmt(b["kappa"], 2)))
        mac.append("\\newcommand{\\BlindAgree%sPost}{%d/%d}" % (NAMES[i], a["agree"], a["n"]))
    open(A + "coding_macros.tex", "w", encoding="utf-8").write("\n".join(mac) + "\n")

    # ---- appendix table
    def tex(s):
        return s.replace("&", "\\&").replace("%", "\\%").replace("_", "\\_").replace("#", "\\#")

    def table(lang):
        zh = lang == "zh"
        head = ["文件", "机构", "发布", "所选的人群参照", "N", "人群\\newline 名称", "招募\\newline 渠道或\\newline 抽样框", "人数", "加权\\newline 与配额", "局限"] if zh else \
               ["Document", "Organization", "Date", "Human reference group coded", "N", "Who", "Channel", "Size", "Quotas", "Limits"]
        # both tables are set one size smaller so that the 36 rows fit on two pages; the English one with slightly tighter leading;
        # the count column is flush right so that two-digit counts do not touch the group text; these columns carry no right padding
        out = ["%% generated by build_coding.py -- do not edit by hand", "\\begin{center}", "\\footnotesize", "\\linespread{%.2f}\\selectfont" % (0.95 if not zh else 1.0),
               "\\setlength{\\tabcolsep}{2pt}",
               "\\begin{xltabular}{\\textwidth}{@{}>{\\raggedright\\arraybackslash}p{%.1fcm}>{\\raggedright\\arraybackslash}p{%.1fcm}>{\\raggedright\\arraybackslash}p{%.2fcm}>{\\raggedright\\arraybackslash}p{%.2fcm}>{\\raggedleft\\arraybackslash\\hspace{0pt}}p{%.2fcm}*{5}{>{\\centering\\arraybackslash\\hspace{0pt}}p{%.2fcm}}@{}}" % ((3.2, 1.6, 1.05, 3.20, 0.50, 1.00) if zh else (2.9, 1.5, 1.10, 3.60, 0.45, 1.00)),
               "\\caption{%s}\\label{tab:coding}\\\\" % ("开发机构公开文件的五行核查（全部文件）" if zh else "The five-item checklist applied to the public developer documents (all documents)"),
               "\\toprule",
               " & ".join(tex(h) for h in head) + " \\\\",
               "\\midrule\\endfirsthead",
               "\\multicolumn{10}{@{}l@{}}{%s}\\\\" % ("表~\\ref{tab:coding}（续）" if zh else "Table~\\ref{tab:coding} (continued)"),
               "\\toprule",
               " & ".join(tex(h) for h in head) + " \\\\",
               "\\midrule\\endhead"]
        for d in order:
            org, title, gz, ge = META[d]
            g = gz if zh else ge
            date = orig[d]["pub_date"]
            date = date[:4] + "." + date[5:7] if re.match(r"^\d{4}-\d{2}", date) else (date[:4] if date[:4].isdigit() else ("未标" if zh else "n.d."))
            cells_ = ["$\\checkmark$" if final[d]["codes"][row] == OK else ("--" if final[d]["codes"][row] == DASH else "n/a") for row in ROWS]
            out.append(" & ".join([tex(title), tex(org), date, tex(g), basis[d]["n_human_groups"]] + cells_) + " \\\\")
        out += ["\\bottomrule", "\\end{xltabular}", "\\end{center}"]
        return "\n".join(out) + "\n"

    open(A + "coding_table_zh.tex", "w", encoding="utf-8").write(table("zh"))
    open(A + "coding_table_en.tex", "w", encoding="utf-8").write(table("en"))
    if not REPO_MODE:
        os.makedirs("/tmp/p13/checks", exist_ok=True)
        open("/tmp/p13/checks/coding_report.txt", "w", encoding="utf-8").write("\n".join(rep) + "\n")
    print("\n".join(rep))


if __name__ == "__main__":
    main()
