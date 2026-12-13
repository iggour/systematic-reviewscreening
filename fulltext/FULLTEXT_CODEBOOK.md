# 全文筛选与数据提取编码手册（ft-v1-2026-12-11）

与 `screening_v2/SCREENING_GUIDE.md` 的 C1–C5 和共识规则 1–5 一致；字段对应 OSF 注册的 Data items。大模型提示词见 `ft_prompt.py`，人工与大模型用同一套定义。

## 一、纳入判定

| 字段 | 取值 | 说明 |
|---|---|---|
| decision | include / exclude / unclear | unclear 仅在全文确实没写所需信息时使用（如通篇无年龄），注明缺什么 |
| exclusion_code | E1–E6（同标题摘要阶段） | 只在 exclude 时填；按 C1→C5 顺序填第一个不满足的 |

全文阶段与摘要阶段的区别：
- **C1**：必须有分类、个体预测、诊断、分割或检测模型。单独的 ICA/PCA、特征选择、聚类后组间比较不算；MVPA 算。
- **C3**：优先按论文报告的年龄判断：(a) 全部 <18 岁；(b) <18 岁亚组单独分析；(c) 平均或中位年龄 <18 岁。论文**完全没报告年龄**、但使用整个公开数据集或其标准版本（未按站点/年龄自选子集）时，按数据集公开文献记载的年龄判断，记为 `dataset`（ABIDE I/II、ADHD-200、ABCD、HBN/WiDS、dHCP、PNC）。自选子集又不报年龄 → unclear。主分析纳入 `dataset` 记录；敏感性分析剔除它们。
- **C2**：SPECT 不在影像列表内（先记录 modality，再按 E2 排除；如决定纳入 SPECT，只需改这一条）。

## 二、数据提取

| 字段 | 取值 |
|---|---|
| category | NDD / NDD_OUTCOME / CBM / IEM |
| condition | 具体疾病，如 ASD、FCD type II、PKU |
| age_criterion | a / b / c / dataset（按数据集推算）/ not_met / not_reported |
| age_summary | 如 “6–17 y, mean 11.2”；胎儿写孕周 |
| age_bands | fetal / neonate (0–28 d) / infant (1–12 mo) / preschool (1–5 y) / school_age (6–12 y) / adolescent (13–17 y) / adult，可多选 |
| modality | sMRI / fMRI / dMRI / MRS / PET / SPECT / CT / cranial_US / fetal_US / fetal_MRI / fNIRS / other，可多选 |
| ai_paradigm | classical_ML / deep_learning / hybrid |
| algorithms | 主要模型名称 |
| task | classification / outcome_prediction / severity_regression / segmentation / detection_localisation / subtyping / feature_extraction，可多选 |
| design_timing | retrospective / prospective |
| design_temporal | cross_sectional / longitudinal |
| validation | 取最强的一级：prospective_validation > external_test > hold_out > cross_validation_only |
| n_total / n_cases / n_controls | 论文报告的人数（不是图像或扫描次数） |
| centres | single / multi |
| datasets | 命名数据集（ABIDE I、ADHD-200、ABCD、dHCP…）或 private；用于计算独立队列数 |
| code_available | yes / no / on_request |
| data_available | yes / no / on_request / public_dataset |
| explainability | yes / no（有显著图、SHAP、特征重要性等可解释性分析即 yes） |
| corresponding_country | 通讯作者单位所在国家；未标通讯作者时用第一作者单位 |

## 三、流程

1. **试点（20 篇）**：大模型与人工各自独立完成，比较后修订本手册和提示词（版本号递增）。
2. **全量**：大模型处理全部有全文的记录（`ft_screen.py`），输出含年龄和模型的原文引用，便于核查。
3. **人工核查（方案 B，2026-12-11 定）**：(1) 大模型判 unclear 的全部由人工判定；(2) 大模型判 include 的**判定**全部由人工核对（依据年龄和模型原文引用）；(3) 随机抽 20% include（种子 20261211）逐字段核对，报告各字段一致率；(4) 大模型判 exclude 的随机抽 20% 复核。代码自动核对引用是否为原文，找不到的优先人工看。工作表由 `verification/build_verification.py` 生成。
4. 分歧讨论解决，最终以人工结果为准。
