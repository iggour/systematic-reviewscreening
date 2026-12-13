# 人工筛选指南 / Human screening guide (v2, 8 Dec 2026)

用于 `validation.py` 抽出的 350 条验证样本（题目+摘要阶段）。两位评审各自独立填写，**不看对方的表，也不看 LLM 结果**。

## 填什么
`decision` 列填 **include / uncertain / exclude** 三选一：
- **include**：所有标准都满足或很可能满足
- **uncertain**：某条标准从题目摘要判断不了（最常见：没写年龄）
- **exclude**：明确不满足至少一条标准 —— 同时在 `exclusion_code` 填第一条适用的代码

原则：漏掉一篇合格研究比多送一篇进全文更糟。拿不准就 uncertain。

## 五条标准
| | 标准 | 不满足 → 代码 |
|---|---|---|
| C1 | 主分析用了 AI/机器学习（经典 ML、深度学习或混合）。只有 t 检验/GLM/相关/普通回归不算 | E1_NOT_AI |
| C2 | 从**脑**影像提取的定量信息作为模型输入或输出；sMRI、fMRI、dMRI/DTI、MRS、PET、CT、颅脑/胎儿超声、fNIRS。单独 EEG/MEG 不算 | E2_NOT_NEUROIMAGING |
| C3 | 成像时 <18 岁（含胎儿）：(a) 全部 <18；(b) 儿童亚组单独分析；(c) 平均/中位年龄 <18。没写年龄 → uncertain | E3_NOT_PAEDIATRIC |
| C4 | 模型针对的疾病属于 NDD / NDD 结局 / CBM / IEM（见下） | E4A–E4F |
| C5 | 原创研究、期刊论文或会议全文、2015–2025、人类 | E5_PUBLICATION_TYPE / E6_ANIMAL |

## 疾病归类速查
- **NDD**：ASD、ADHD、ID、GDD、学习障碍（阅读/计算）、DCD、抽动障碍/TS、DLD、FASD；早产儿等的**神经发育结局预测**也算（NDD 结局亚组）
- **CBM**：FCD 及其他皮质发育畸形、TSC、胼胝体发育不全、脑室扩大、先天性脑积水、Chiari、Dandy-Walker、小脑/脑桥小脑发育不全、前脑无裂、神经管缺陷、小头畸形
- **IEM**：脑白质营养不良、线粒体病、PKU、溶酶体贮积病、有机酸尿症、尿素循环障碍、MSUD、Wilson 病、GLUT1 缺乏、肌酸缺乏、过氧化物酶体病

## 排除代码（C4）
| 代码 | 情形 |
|---|---|
| E4A_ACQUIRED_INJURY | 外伤、感染、肿瘤、卒中（含围产期卒中）、HIE、以早产脑损伤本身为目标 |
| E4B_EPILEPSY_NO_DEV_CAUSE | 癫痫，未写明由 CBM/IEM 引起（FCD 相关癫痫 → 归 CBM，纳入） |
| E4C_CEREBRAL_PALSY | 脑瘫 |
| E4D_PSYCHIATRIC_NON_NDD | 抑郁、焦虑、双相、精神分裂/精神病性、进食障碍、品行障碍、物质使用、OCD |
| E4E_NO_TARGET_DISORDER | 无目标疾病：正常发育、脑龄、常模、正常脑分割/配准/重建、性别预测、健康儿童认知 |
| E4F_OTHER_CONDITION | 其他疾病（神经退行性病、MS、非神经疾病、无 NDD/CBM/IEM 目标的遗传综合征等） |

## 边界情形
- ABIDE/ADHD-200 等公开数据集、摘要没写年龄 → **uncertain**
- 多诊断研究：只要有一个合格疾病是模型目标 → include
- 健康人群里预测日后 NDD 诊断或发育结局 → include（NDD 结局）
- 没有摘要：只凭题目，除非题目明确不合格，否则不要 exclude

## 共识规则（55 条分歧复核后新增）

以下规则优先用于两位评审不一致时的统一判定：

1. **年龄缺失**：摘要或全文片段没有年龄、年龄范围、平均/中位年龄，也没有明确写儿童、青少年或胎儿时，判 **uncertain**，不要填 `E3_NOT_PAEDIATRIC`。只有明确为成人/成年队列，或明确报告年龄不符合 C3，才按 C3 排除。ABIDE、ADHD-200 等公开数据集不能仅凭数据集名称推断为儿童。

2. **AI/机器学习门槛**：单独的 ICA、PCA、特征选择、k-means/其他无监督聚类，以及聚类后的组间比较或相关分析，不算 C1 通过。必须有明确的分类、个体预测或诊断模型（如 SVM、随机森林、KNN、boosted trees、神经网络/深度学习等）作为主分析；无监督表示学习或聚类只有在明确接入后续分类/预测任务时才算 C1 通过。

3. **多个数据集或多个诊断**：只要模型的目标疾病中有一个属于 NDD、NDD 结局、CBM 或 IEM，就不能因为同一研究另有痴呆、精神分裂症或其他不合格疾病而排除。此时继续按年龄、影像和其他 C1–C5 条件判断；不要用不合格疾病覆盖合格目标。

4. **研究方案**：protocol、study protocol、研究设计或尚无结果的方案，即使目标疾病、影像和模型均符合，也统一填 `exclude` + `E5_PUBLICATION_TYPE`。

5. **目标疾病只写得笼统**：只写“神经疾病”“脑疾病”“neurological disorders”等，没有点名具体疾病或结局时，按证据不足处理，统一判 **uncertain**，不要直接填 `E4E_NO_TARGET_DISORDER`。只有明确是正常发育、脑龄、分割、配准、质控等无疾病目标的方法学研究，才填 `E4E_NO_TARGET_DISORDER`。
