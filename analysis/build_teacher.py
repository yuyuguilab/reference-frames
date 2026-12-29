# -*- coding: utf-8 -*-
"""Teacher's side: consolidate the coding of twelve benchmark documents and write the appendix table and macros.

  python3 -I build_teacher.py           # writes analysis/teacher_* into the repo

Inputs (read only):
  coding           /tmp/p13/teacher/out/T_coding.tsv
  adjudication     /tmp/p13/teacher/adjudication.json
Outputs (repo):
  analysis/teacher_results.tsv  analysis/teacher_quotes.tsv  analysis/teacher_adjudication.json
  analysis/teacher_macros.tex   analysis/teacher_table_zh.tex  analysis/teacher_table_en.tex
"""
import csv
import json
import os
import re
import sys

# --repo : run from the copy inside the repository (analysis/); see build_coding.py
REPO_MODE = "--repo" in sys.argv
A = (os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/analysis/") if REPO_MODE else "/Users/mark/随笔/github/reference-frames/analysis/"
T = "" if REPO_MODE else "/tmp/p13/teacher/"
CODES = A + "coding/input/T_coding.tsv" if REPO_MODE else T + "out/T_coding.tsv"
ADJ = A + "teacher_adjudication.json" if REPO_MODE else T + "adjudication.json"
ROWS = ("R1", "R2", "R3", "R4", "R5")
NAMES = ("One", "Two", "Three", "Four", "Five")
OK, DASH = "✔", "—"
SEP = re.compile(r"\s*[｜|]\s*")

# short title, first-version date (arXiv abstract page; SWE-bench Verified: page date), coded group, whether the human and model figures are on the same items
META = {
    "t-arcagi2": ("ARC-AGI-2", "ARC-AGI-2", "2025.05", "难度校准测试的志愿者", "Volunteers in difficulty calibration testing", "部分", "Partly"),
    "t-arcprize2024": ("ARC Prize 2024", "ARC Prize 2024", "2024.12", "纽约大学研究里的 Mechanical Turk 工人（转述）", "Mechanical Turk workers in an NYU study (reported second-hand)", "是", "Yes"),
    "t-chatbot-arena": ("Chatbot Arena", "Chatbot Arena", "2024.03", "网站上的投票用户", "Users who vote on the website", "人只投票", "Votes only"),
    "t-chollet2019": ("ARC（2019）", "ARC (2019)", "2019.11", "解题测试的三个人", "Three human test-takers", "无模型成绩", "No model results"),
    "t-frontiermath": ("FrontierMath", "FrontierMath", "2024.11", "供稿的数学家（出题人）", "Contributing mathematicians (question authors)", "无人类成绩", "No human scores"),
    "t-gpqa": ("GPQA", "GPQA", "2023.11", "专家验证者", "Expert validators", "是", "Yes"),
    "t-healthbench": ("HealthBench", "HealthBench", "2025.05", "医师队伍（写题与评分标准）", "Physician cohort (task and rubric writers)", "部分", "Partly"),
    "t-hle": ("Humanity's Last Exam", "Humanity's Last Exam", "2025.01", "供稿专家（出题人）", "Subject-expert contributors (question authors)", "无人类成绩", "No human scores"),
    "t-medxpert": ("MedXpertQA", "MedXpertQA", "2025.01", "备考执照考试的医学生与实习生（成绩取自原始数据源）", "Pre-licensure medical students and trainees (scores from original data sources)", "否", "No"),
    "t-metr-horizons": ("METR 时间视野", "METR time horizons", "2025.03", "作答题目的外部合同人员", "External contractors who attempted the tasks", "部分", "Partly"),
    "t-mmmu": ("MMMU", "MMMU", "2023.11", "作答验证集的高年级大学生（90 人）", "College seniors who took the validation set (90)", "部分", "Partly"),
    "t-swebench-verified": ("SWE-bench Verified", "SWE-bench Verified", "2024.08", "筛查题目的软件开发者（93 人）", "Software developers who screened the tasks (93)", "无人类成绩", "No human scores"),
}
ORDER = ["t-chollet2019", "t-arcprize2024", "t-arcagi2", "t-chatbot-arena", "t-frontiermath", "t-gpqa", "t-healthbench", "t-hle",
         "t-medxpert", "t-metr-horizons", "t-mmmu", "t-swebench-verified"]


def norm(s):
    s = s.replace("\u00ad", "")
    s = re.sub(r"[“”\"']", '"', s)
    s = re.sub(r"[‘’]", "'", s)
    return re.sub(r"\s+", " ", s).strip().lower()


def main():
    rows = list(csv.DictReader(open(CODES, encoding="utf-8"), delimiter="\t"))
    adj = json.load(open(ADJ, encoding="utf-8"))
    assert sorted(r["doc_id"] for r in rows) == sorted(ORDER), "document list differs from META"
    final, probs = {}, 0
    for r in rows:
        d = r["doc_id"]
        if not os.path.exists(r["local_text_file"]):
            continue
        t = norm(open(r["local_text_file"], encoding="utf-8", errors="replace").read())
        codes = {row: r[row].strip() for row in ROWS}
        quotes = {row: (r.get("q%d" % i) or "").strip() for i, row in enumerate(ROWS, 1)}
        for ch in adj["changes"]:
            if ch["doc_id"] != d:
                continue
            assert codes[ch["row"]] == ch["from"], (d, ch["row"])
            codes[ch["row"]] = ch["to"]
            quotes[ch["row"]] = "%s ｜ %s" % (ch["quote"], ch["loc"])
        for i, row in enumerate(ROWS, 1):
            if codes[row] == OK:
                q = SEP.split(quotes[row], 1)[0].strip()
                if not q or norm(q) not in t:
                    probs += 1
                    print("QUOTE PROBLEM", d, row)
        final[d] = {"codes": codes, "quotes": quotes}
    n = len(rows)
    tally = {row: sum(1 for d in ORDER if final[d]["codes"][row] == OK) for row in ROWS}
    allfive = [d for d in ORDER if all(final[d]["codes"][row] == OK for row in ROWS)]
    four_plus = [d for d in ORDER if sum(final[d]["codes"][row] == OK for row in ROWS) >= 4]

    cols = ["doc_id", "title", "pub_date", "url", "n_human_groups", "best_group", "best_group_loc", "same_items_zh", "same_items_en"] + \
           list(ROWS) + ["q%d" % i for i in range(1, 6)] + ["adjudicated", "notes", "local_text_file"]
    with open(A + "teacher_results.tsv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, delimiter="\t", lineterminator="\n")
        w.writeheader()
        for d in ORDER:
            r = next(x for x in rows if x["doc_id"] == d)
            o = {c: r.get(c, "") for c in cols}
            o["same_items_zh"], o["same_items_en"] = META[d][5], META[d][6]
            for rw in ROWS:
                o[rw] = final[d]["codes"][rw]
                o["q%s" % rw[1]] = final[d]["quotes"][rw]
            o["adjudicated"] = ",".join(ch["row"] for ch in adj["changes"] if ch["doc_id"] == d)
            w.writerow(o)
    with open(A + "teacher_quotes.tsv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(["doc_id", "item", "quote", "locator"])
        for d in ORDER:
            for rw in ROWS:
                if final[d]["codes"][rw] == OK:
                    parts = SEP.split(final[d]["quotes"][rw], 1)
                    w.writerow([d, rw, parts[0].strip(), (parts[1].strip() if len(parts) > 1 else "")])
    json.dump(adj, open(A + "teacher_adjudication.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    mac = ["%% generated by build_teacher.py -- do not edit by hand", "\\newcommand{\\TNDocs}{%d}" % n]
    for i, row in enumerate(ROWS):
        mac.append("\\newcommand{\\TR%s}{%d}" % (NAMES[i], tally[row]))
    mac.append("\\newcommand{\\TAllFive}{%d}" % len(allfive))
    mac.append("\\newcommand{\\TFourPlus}{%d}" % len(four_plus))
    same = [d for d in ORDER if META[d][5] == "是"]
    mac.append("\\newcommand{\\TSameItems}{%d}" % len(same))
    ENTRIES = ("是", "部分", "否", "人只投票", "无人类成绩", "无模型成绩")
    assert {META[d][5] for d in ORDER} <= set(ENTRIES), "unexpected entry in the last column"
    for name, label in (("TPartly", "部分"), ("TDifferent", "否"), ("TVotesOnly", "人只投票"),
                        ("TNoHuman", "无人类成绩"), ("TNoModel", "无模型成绩")):
        mac.append("\\newcommand{\\%s}{%d}" % (name, sum(1 for d in ORDER if META[d][5] == label)))
    mac.append("\\newcommand{\\TNoComparable}{%d}" % sum(1 for d in ORDER if META[d][5] not in ENTRIES[:3]))
    mac.append("\\newcommand{\\TCandidates}{15}")  # the candidate list: 12 coded documents and 3 reserves not used
    open(A + "teacher_macros.tex", "w", encoding="utf-8").write("\n".join(mac) + "\n")

    def tex(s):
        return s.replace("&", "\\&").replace("%", "\\%").replace("_", "\\_").replace("#", "\\#")

    def table(lang):
        zh = lang == "zh"
        head = ["文件", "发布", "所选的人类参照", "人群\\newline 名称", "招募\\newline 渠道或\\newline 抽样框", "人数", "加权\\newline 与配额", "局限", "与模型同一批题"] if zh else \
               ["Document", "Date", "Human reference group coded", "Who", "Channel", "Size", "Quotas", "Limits", "Same items as models"]
        out = ["%% generated by build_teacher.py -- do not edit by hand", "\\begin{table}[htbp]", "\\centering", "\\footnotesize",
               "\\setlength{\\tabcolsep}{2pt}", "\\caption{%s}" % ("基准文件的五行核查" if zh else "The five-item checklist applied to benchmark documents"),
               "\\label{tab:teacher}",
               "\\begin{tabularx}{\\textwidth}{@{}>{\\raggedright\\arraybackslash}p{%.1fcm}>{\\raggedright\\arraybackslash}p{%.1fcm}>{\\raggedright\\arraybackslash}p{%.1fcm}*{5}{>{\\centering\\arraybackslash\\hspace{0pt}}p{%.2fcm}}Y@{}}" % (
                   (2.6, 1.0, 3.9, 1.00)),
               "\\toprule",
               " & ".join(head) + " \\\\",
               "\\midrule"]
        for d in ORDER:
            tz, te, date, gz, ge, sz, se = META[d]
            cells_ = ["$\\checkmark$" if final[d]["codes"][row] == OK else "--" for row in ROWS]
            out.append(" & ".join([tex(tz if zh else te), date, tex(gz if zh else ge)] + cells_ + [tex(sz if zh else se)]) + " \\\\")
        out += ["\\bottomrule", "\\end{tabularx}", "\\end{table}"]
        return "\n".join(out) + "\n"

    open(A + "teacher_table_zh.tex", "w", encoding="utf-8").write(table("zh"))
    open(A + "teacher_table_en.tex", "w", encoding="utf-8").write(table("en"))
    print("documents %d | quote problems %d | tally %s | all five %s | four or more %s" % (n, probs, tally, allfive, four_plus))
    for d in ORDER:
        print("  %-20s %s | %s" % (d, " ".join(final[d]["codes"][r] for r in ROWS), META[d][3]))


if __name__ == "__main__":
    main()
