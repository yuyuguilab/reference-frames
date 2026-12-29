[English](README.md) | **简体中文**

# 人工智能参照系的测量与制度

**余玉桂**（余玉桂战略研究室）

[AGI 人本拟合论](https://github.com/yuyuguilab/practice-fitting-theory)系列论文第十三篇。此前的论文说明了人工智能系统的一条主张相对于某个参照才成立，参照必须声明。本文追问一份参照声明要写到哪一步才算一份声明、谁来核查、没有声明或者声明不实的时候由谁承担说明的责任。本文区分两类参照，并给每一类规定一种声明：

- **两类参照** — 以人群为参照的，参照是抽出来的，须附抽样声明：人群名称、招募渠道或抽样框、人数、加权与配额、局限。不抽人的参照，比如实验室的宪法、行为规范与法律里的构造参照人，不由抽样定下，要经授权而定，须附授权声明：参照是谁写下的、作者之外的哪一方授权了这个作者、经过什么程序、授权的适用范围、有异议时由谁认定。
- **测量** — 得到“相对于谁”的做法初步按四类人群来源分类；表示形式在抽样一侧有五种，授权一侧一种。借用流行病学里率的标准化研究的结果，换参照之后读数的变化可以分成三层：水平会移，名次大体保持，越过某条线的分类会动。
- **编码** — 36 份开发机构文件里 32 份找到人群参照，其中描述最完整的一组写明人群名称的 29 份，写明招募渠道或抽样框的 20 份，五行齐备的 1 份；计数读作上限。12 份基准文件里，5 份没有人类与模型可比的成绩；其余 7 份里，两边成绩在同一批题上的 2 份，只在一部分题上可比的 4 份，作答的不是同一套题的 1 份。
- **制度** — 十二类制度安排（其中一类还是设想）过决定、记录、核查、争议与举证四问，有三个不足。在本文读到的制度安排里，使参照成为核查对象的，是一个独立于声明者、并由声明者之外的一方授权来认定它的核查者；使参照同时成为争议对象的，是异议由独立于核查者的一方认定。英国《2024 年自动驾驶汽车法》把这样的安排写得最完整。
- **提案** — 两种声明的内容、从有限保证起步的核查、取最轻的一组举证责任并把提出异议的资格给受影响者，加两条加重条款。提案的一部分已有承担者：美国民意研究协会的披露标准规定了要披露什么，透明度倡议规定了由谁核查、怎样申诉。
- **证伪条款** — 八条条款与两项现在就能做的检验（一项干预与一项实验），写明本文的主张及其前提在什么条件下不成立。

## 编译

```bash
tectonic paper_zh.tex   # 中文版（首次编译联网拉取字体）
tectonic paper.tex      # 英文版
```

依赖 [tectonic](https://tectonic-typesetting.dev/)；首次编译从网络下载 CTAN 资源包，之后可用 `tectonic --only-cached` 离线编译。

## 版本

- `paper_zh.tex` / `paper_zh.pdf`——中文版
- `paper.tex` / `paper.pdf`——英文版
- `references.bib`——中文版文献表（155 条，按首现序编号）
- `references_en.bib`——英文版文献表（同样 155 条；中文文献作者与题名罗马化，题名附英译）
- `analysis/`——编码材料：
  - `codebook.md`——编码手册（五行）
  - `coding_results.tsv`、`coding_quotes.tsv`——36 份开发机构文件的最终编码，每个记为写明的项目附一句逐字引文与定位
  - `coding_comparison.tsv`、`kappa.json`——第一次编码与重编码的逐格对照及一致性统计
  - `adjudication.json`——写定的裁定规则、每一处改动、初裁后撤回的两处、复核后保留的边界格
  - `coding/input/`——第一次编码、九份抽样文件的盲重编码、四份最长文件的通读重编码的原始交付
  - `teacher_results.tsv`、`teacher_quotes.tsv`、`teacher_adjudication.json`——12 份基准文件的同类材料，另有 15 份候选清单的取舍记录
  - `quotations.tsv`——论文英文版每一处引句及其回对到的来源
  - `build_coding.py`、`build_teacher.py`——由输入文件重新生成表格与宏

## 引用方式

Yugui Yu. *Measurement and Institutions of Reference Frames in Artificial Intelligence*. Zenodo, v1.0.1. doi:[10.5281/zenodo.25743647](https://doi.org/10.5281/zenodo.25743647) (concept DOI; resolves to the latest version)

```bibtex
@article{yu2026referenceframes,
  author  = {Yugui Yu},
  title   = {Measurement and Institutions of Reference Frames in Artificial Intelligence},
  journal = {Zenodo},
  year    = {2026},
  version = {v1.0.1},
  doi     = {10.5281/zenodo.25743647},
  url     = {https://doi.org/10.5281/zenodo.25743647}
}
```

## 许可

CC BY 4.0．作者：余玉桂（余玉桂战略研究室）．
